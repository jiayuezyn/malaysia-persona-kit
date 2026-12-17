# malaysia-persona-kit

**Validate Malaysian synthetic personas before any LLM or pipeline sees them.** Stdlib-only Python: `mypersona check data.jsonl` runs NRIC, postcode/state, phone, bank and name checks over a `.jsonl` of personas, prints targeted verdicts and a distribution report, exits non-zero on errors.

For the "no real data" rule: generated personas should be *plausible AND internally consistent* — an NRIC whose gender digit contradicts the gender field, or a Selangor postcode on a Johor customer, is the kind of drift that quietly poisons demo data. This kit makes that a test failure.

## Checks

| Check | Verdict | Logic |
|---|---|---|
| NRIC format | error | `YYMMDD-PS-####G` |
| NRIC birth date | error | real date; age < 0 or > 120 → error; < 18 → warning |
| NRIC birthplace | error/info | 01–13 states, 14–16 federal territories, 21–59 born abroad |
| NRIC gender parity | error | last digit odd = male, even = female — must match the persona |
| Postcode ↔ state | error | state-level ranges (approximate by design) |
| Phone | error | MY mobile 01x / 011, landline 02x–09x; `+60` handled |
| Bank | warning | BNM licensed consumer-bank subset |
| Name | warning | placeholder-looking / digits; **never** a demographic verdict |
| Cross-checks | warning | born in X, lives in Y — fine, but keep distributions honest |

## Quick start

```sh
pipx install .            # or: PYTHONPATH=src python3 -m mypersona.cli
mypersona check personas.jsonl --strict
```

`--strict` exits non-zero on warnings too. Exit code is CI-ready.

## Files

- `schema/persona.schema.json` — the persona contract (JSON Schema draft 2020-12)
- `fixtures/personas-good.jsonl` / `-bad.jsonl` — generated, fictional; the bad file documents every failure mode
- `docs/SOURCES.md` — provenance + licence notes for every embedded mapping. **No bulk datasets embedded** — public-knowledge reference mappings only; fetch real datasets at build time and check their licences yourself.

## Tests

```sh
python3 -m pytest tests/ -q    # 8 tests: good passes, bad fails per failure mode
```

## License

MIT
