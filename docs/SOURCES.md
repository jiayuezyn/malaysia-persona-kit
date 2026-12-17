# SOURCES — where the reference data comes from

Clean-room rule: **this package embeds no bulk datasets.** It embeds only small
reference mappings that are widely published public knowledge, each listed below with
its origin. If you need the full postcode→city→state dataset, fetch it from the
official source at build time and check its licence yourself — do not paste it into
this repo without reading the licence.

| Data | Source | Licence | Notes |
|---|---|---|---|
| NRIC birthplace/state codes (01–59) | Widely published; JPN (Jabatan Pendaftaran Negara) is the authoritative source — see jpn.gov.my FAQ pages and the MyKad article ecosystem | Malaysian government public information; the codes themselves are facts | Verify against an official JPN page before relying on edge cases (21–59 foreign codes shift over the years) |
| Postcode → state ranges | Post Malaysia / widely published ranges | Facts | Range table (`postcode.py`) is approximate by design — it validates state *plausibility*, not the exact town. Full town-level data: fetch from data.gov.my's postcode dataset at your own licence check |
| Licensed banks under BNM | Bank Negara Malaysia's published "Licensed Institutions" list (bnm.gov.my) | Public list of regulated entities; facts | `banks.py` holds the well-known consumer banks only; re-check the BNM list when a new bank matters |
| Phone numbering (mobile 01x, landline 02x–09x) | MCMC (Malaysian Communications and Multimedia Commission) numbering plan | Facts | `phone.py` validates shape and prefix plausibility only — portability means prefixes no longer prove operator |
| Name-pattern heuristics | None — WARNING-only output, never a verdict | n/a | Malaysian naming conventions are too diverse for hard rules; the checker emits `warning`, never `error`, on name fields |

**Licence of this package:** MIT. The reference mappings above are facts, not
creative works; the code expressing them is MIT.

**If you embed a real dataset** (e.g. the full postcode table from data.gov.my —
Malaysian Open Data licence 1.1, generally reuse-with-attribution): keep it in a
separate data package, record the download date + licence + sha256 here, and do not
modify the rows. Verify the licence text at the source link on the day you download —
this file is a map, not legal advice.
