#!/usr/bin/env python3
"""audit_local.py -- audit local "a vide" : zero appel reseau, zero token.

Scanne les journaux d'usage LLM deja presents sur la machine et agrege par
source / modele / provider : appels, tokens (in, out, cache), cout observe.
But : savoir qui consomme du DeepSeek (ou autre) sur la machine locale, sans
depenser un centime et sans cle API.

Sources (toutes optionnelles, ignorees si absentes) :
  - opencode  : ~/.local/share/opencode/opencode.db  (table session_message)
  - kuro      : ~/.kuro/llm_usage.jsonl
  - openquant : ~/Documents/OpenQuant/data/token_usage.jsonl
  - openclaw  : ~/.openclaw/agents/*/sessions/*.trajectory.jsonl (model.completed)

Usage:
    python scripts/audit_local.py [--days 30] [--json]
"""

from __future__ import annotations

import argparse
import glob
import json
import sqlite3
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FREE_PROVIDERS = {"opencode", "ollama", "ollama-local", "cache", "deterministe"}
FREE_MODELS = {"ollama-local", "cache", "deterministe"}


def _is_free(model: str, provider: str) -> bool:
    m = (model or "").lower()
    p = (provider or "").lower()
    if m.endswith(":free") or ":free/" in m:
        return True
    if p in FREE_PROVIDERS or m in FREE_MODELS:
        return True
    if "free" in m:
        return True
    return False


def _row(source: str, day: str, model: str, provider: str, **kw) -> dict:
    r = {
        "source": source,
        "day": str(day or "?"),
        "model": model or "?",
        "provider": provider or "?",
        "calls": 0,
        "input": 0,
        "output": 0,
        "cache_read": 0,
        "tokens_total": 0,
        "cost": None,
    }
    r.update(kw)
    return r


def scan_opencode(days: int) -> list[dict]:
    p = Path.home() / ".local" / "share" / "opencode" / "opencode.db"
    if not p.exists():
        return []
    out: list[dict] = []
    cut = int((time.time() - days * 86400) * 1000)
    try:
        con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        cur = con.cursor()
        cur.execute(
            """SELECT date(time_created/1000,'unixepoch') d,
                      json_extract(data,'$.model.id'),
                      json_extract(data,'$.model.providerID'),
                      count(*),
                      coalesce(sum(cast(json_extract(data,'$.cost') as real)),0),
                      coalesce(sum(cast(json_extract(data,'$.tokens.input') as int)),0),
                      coalesce(sum(cast(json_extract(data,'$.tokens.output') as int)),0),
                      coalesce(sum(cast(json_extract(data,'$.tokens.cache.read') as int)),0)
               FROM session_message
               WHERE time_created > ? AND json_extract(data,'$.model') IS NOT NULL
               GROUP BY 1,2,3""",
            (cut,),
        )
        for day, model, prov, calls, cost, tin, tout, cread in cur.fetchall():
            out.append(
                _row(
                    "opencode",
                    day,
                    model,
                    prov,
                    calls=calls,
                    cost=cost,
                    input=tin,
                    output=tout,
                    cache_read=cread,
                )
            )
        con.close()
    except Exception as exc:  # jamais d'exception: source ignoree
        print(f"[warn] opencode: {exc}", file=sys.stderr)
    return out


def scan_kuro(days: int) -> list[dict]:
    p = Path.home() / ".kuro" / "llm_usage.jsonl"
    if not p.exists():
        return []
    min_day = time.strftime("%Y-%m-%d", time.gmtime(time.time() - days * 86400))
    agg: dict[tuple, dict] = {}
    rows: list[dict] = []
    try:
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            day = str(r.get("day") or str(r.get("at", ""))[:10])
            if day < min_day:
                continue
            model = str(r.get("model") or r.get("engine") or "?")
            engine = str(r.get("engine") or "?")
            key = (day, model, engine)
            a = agg.setdefault(key, {"calls": 0, "tokens": 0, "cost": None})
            a["calls"] += 1
            a["tokens"] += int(r.get("tokens") or 0)
            c = r.get("est_cost_usd")
            if isinstance(c, (int, float)):
                a["cost"] = (a["cost"] or 0) + float(c)
        for (day, model, engine), a in agg.items():
            out = _row("kuro", day, model, engine, calls=a["calls"], tokens_total=a["tokens"])
            out["cost"] = a["cost"]
            rows.append(out)
    except Exception as exc:
        print(f"[warn] kuro: {exc}", file=sys.stderr)
    return rows


def scan_openquant(days: int) -> list[dict]:
    p = Path.home() / "Documents" / "OpenQuant" / "data" / "token_usage.jsonl"
    if not p.exists():
        return []
    min_day = time.strftime("%Y-%m-%d", time.gmtime(time.time() - days * 86400))
    agg: dict[tuple, dict] = {}
    rows: list[dict] = []
    try:
        with p.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                day = str(r.get("date") or str(r.get("ts", ""))[:10])
                if day < min_day:
                    continue
                model = str(r.get("model") or "?")
                key = (day, model)
                a = agg.setdefault(key, {"calls": 0, "in": 0, "out": 0})
                a["calls"] += 1
                a["in"] += int(r.get("in") or 0)
                a["out"] += int(r.get("out") or 0)
        for (day, model), a in agg.items():
            rows.append(
                _row("openquant", day, model, "?", calls=a["calls"], input=a["in"], output=a["out"])
            )
    except Exception as exc:
        print(f"[warn] openquant: {exc}", file=sys.stderr)
    return rows


def scan_openclaw(days: int) -> list[dict]:
    base = Path.home() / ".openclaw" / "agents"
    if not base.exists():
        return []
    min_ts = time.time() - days * 86400
    rows: list[dict] = []
    try:
        for f in glob.glob(str(base / "*" / "sessions" / "*.trajectory.jsonl")):
            try:
                with open(f, encoding="utf-8", errors="replace") as fh:
                    for line in fh:
                        try:
                            o = json.loads(line)
                        except Exception:
                            continue
                        if o.get("type") != "model.completed":
                            continue
                        ts = o.get("ts") or ""
                        try:
                            import datetime as _dt

                            t = _dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
                        except Exception:
                            t = 0
                        if t and t < min_ts:
                            continue
                        d = o.get("data") or {}
                        u = d.get("usage") or {}
                        rows.append(
                            _row(
                                "openclaw",
                                ts[:10],
                                o.get("modelId") or "?",
                                o.get("provider") or "?",
                                calls=1,
                                input=int(u.get("input") or 0),
                                output=int(u.get("output") or 0),
                                cache_read=int(u.get("cacheRead") or 0),
                            )
                        )
            except Exception as exc:
                print(f"[warn] openclaw {f}: {exc}", file=sys.stderr)
    except Exception as exc:
        print(f"[warn] openclaw: {exc}", file=sys.stderr)
    return rows


def aggregate(rows: list[dict]) -> list[dict]:
    agg: dict[tuple, dict] = {}
    for r in rows:
        key = (r["source"], r["model"], r["provider"])
        a = agg.get(key)
        if a is None:
            a = {
                "source": r["source"],
                "model": r["model"],
                "provider": r["provider"],
                "calls": 0,
                "input": 0,
                "output": 0,
                "cache_read": 0,
                "tokens_total": 0,
                "cost": None,
                "days": set(),
            }
            agg[key] = a
        a["calls"] += r["calls"]
        a["input"] += r["input"]
        a["output"] += r["output"]
        a["cache_read"] += r["cache_read"]
        a["tokens_total"] += r["tokens_total"]
        if r["cost"] is not None:
            a["cost"] = (a["cost"] or 0.0) + float(r["cost"])
        a["days"].add(r["day"])
    return sorted(agg.values(), key=lambda a: (-a["calls"], a["source"], a["model"]))


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit local a vide (aucun appel reseau)")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    rows = (
        scan_opencode(args.days)
        + scan_kuro(args.days)
        + scan_openquant(args.days)
        + scan_openclaw(args.days)
    )
    groups = aggregate(rows)

    if args.json:
        for g in groups:
            g["days"] = sorted(g["days"])
        print(json.dumps(groups, indent=2, ensure_ascii=False))
        return 0

    print(f"Audit local a vide - {args.days} derniers jours - {len(groups)} groupes\n")
    hdr = f"{'source':9s} {'modele':42s} {'prov':10s} {'appels':>6s} {'in':>10s} {'out':>9s} {'cache':>10s} {'tot':>9s} {'cout$':>8s}"
    print(hdr)
    print("-" * len(hdr))
    paid = []
    for g in groups:
        free = _is_free(g["model"], g["provider"])
        cost = "-" if g["cost"] is None else f"{g['cost']:.4f}"
        model = g["model"][:42]
        print(
            f"{g['source']:9s} {model:42s} {g['provider'][:10]:10s} {g['calls']:6d} "
            f"{g['input']:10,d} {g['output']:9,d} {g['cache_read']:10,d} "
            f"{g['tokens_total']:9,d} {cost:>8s}" + ("  [free]" if free else "")
        )
        if not free and (g["cost"] or 0) > 0:
            paid.append(g)
    total_paid = sum(float(g["cost"] or 0) for g in paid)
    print(f"\nCout payant observe (champ cout fourni par la source) : ${total_paid:.4f}")
    unpriced = [g for g in groups if not _is_free(g["model"], g["provider"]) and g["cost"] is None]
    if unpriced:
        print("Groupes non gratuits sans cout observe (a qualifier provider) :")
        for g in unpriced:
            print(
                f"  - {g['source']} / {g['model']} : {g['calls']} appels, "
                f"{g['input'] + g['output'] + g['tokens_total']:,} tokens"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
