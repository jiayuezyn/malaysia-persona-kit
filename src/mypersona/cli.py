"""mypersona check data.jsonl — validate Malaysian synthetic personas, print verdicts
and a distribution report. Stdlib only."""
import argparse, json, sys
from collections import Counter
from .checks import check_persona

def load(path):
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            try:
                yield i, json.loads(line)
            except json.JSONDecodeError as e:
                yield i, {"__parse_error__": str(e)}

def main(argv=None):
    ap = argparse.ArgumentParser(prog="mypersona")
    ap.add_argument("command", choices=["check"], help="validate a .jsonl of personas")
    ap.add_argument("file")
    ap.add_argument("--strict", action="store_true", help="exit 1 on warnings too (default: errors only)")
    ap.add_argument("--distribution", help="expected distribution JSON: {\"state\": {state: prop}, \"gender\": {g: prop}} — exit 1 if drift > tolerance")
    ap.add_argument("--tolerance", type=float, default=0.1)
    args = ap.parse_args(argv)

    total = errors = warnings = 0
    exit_code_flag = False
    states = Counter(); genders = Counter(); age_buckets = Counter()
    bad = 0
    for lineno, p in load(args.file):
        if "__parse_error__" in p:
            print(f"L{lineno} ERROR  json parse: {p['__parse_error__']}"); bad += 1; continue
        total += 1
        verdicts = check_persona(p)
        errs = [v for v in verdicts if v["level"] == "error"]
        warns = [v for v in verdicts if v["level"] == "warning"]
        errors += len(errs); warnings += len(warns)
        flag = "FAIL" if errs else ("warn" if warns else "ok")
        if errs: bad += 1
        detail = " · ".join(f"{v['check']}: {v['message']}" for v in errs + warns) or "all checks pass"
        print(f"L{lineno:<4} {flag:<5} {detail}")
        states[p.get("state", "?")] += 1
        genders[p.get("gender", "?")] += 1

    print(f"\n── distribution report ──")
    print(f"records: {total} · with errors: {bad} · error count: {errors} · warnings: {warnings}")
    print(f"states:    {dict(states.most_common())}")
    print(f"genders:   {dict(genders.most_common())}")
    drift = False
    if args.distribution:
        from .distribution import chi_square_ok
        expected = json.load(open(args.distribution))
        for field in ("state", "gender"):
            observed = (states if field == "state" else genders)
            ok, msg = chi_square_ok(observed, expected.get(field, {}), total, args.tolerance)
            print(f"distribution[{field}]: {'PASS' if ok else 'DRIFT'} — {msg}")
            if not ok:
                drift = True
    verdict = "PASS" if (bad == 0 and not drift) else "FAIL"
    print(f"verdict: {verdict}" + (" (distribution drift)" if drift and bad == 0 else ""))
    sys.exit(1 if (bad or (args.strict and warnings) or drift) else 0)

if __name__ == "__main__":
    main()
