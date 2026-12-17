"""The checks. Every verdict is {level: error|warning|ok|info, check, message}."""
import re
from datetime import date
from .reference import BIRTHPLACE_CODES, FOREIGN_CODE_RANGE, POSTCODE_RANGES, BANKS, MOBILE_PREFIXES, LANDLINE_PREFIXES

NRIC_RE = re.compile(r"^(\d{6})-(\d{2})-(\d{4})$")

def check_nric(nric: str, persona: dict):
    out = []
    m = NRIC_RE.match(str(nric or ""))
    if not m:
        return [{"level": "error", "check": "nric.format", "message": "expected YYMMDD-PS-####G"}]
    ymd, code, tail = m.groups()
    yy, mm, dd = int(ymd[:2]), int(ymd[2:4]), int(ymd[4:6])

    # birth date
    full_year = 2000 + yy if yy <= (date.today().year % 100) else 1900 + yy
    try:
        birth = date(full_year, mm, dd)
    except ValueError:
        return out + [{"level": "error", "check": "nric.date", "message": f"{ymd} is not a valid birth date"}]
    age = (date.today() - birth).days / 365.25
    if age < 0 or age > 120:
        out.append({"level": "error", "check": "nric.age", "message": f"implausible age {age:.0f}"})
    elif age < 18:
        out.append({"level": "warning", "check": "nric.age", "message": f"minor (age {age:.0f}) — allowed for a persona, unusual for a customer"})

    # birthplace code
    state = BIRTHPLACE_CODES.get(code)
    if state:
        out.append({"level": "ok", "check": "nric.birthplace", "message": state})
    elif FOREIGN_CODE_RANGE[0] <= int(code) <= FOREIGN_CODE_RANGE[1]:
        out.append({"level": "info", "check": "nric.birthplace", "message": f"born abroad (code {code})"})
    else:
        out.append({"level": "error", "check": "nric.birthplace", "message": f"unknown birthplace code {code}"})

    # gender parity: last digit odd = male, even = female
    gender_digit = int(tail[-1])
    derived = "male" if gender_digit % 2 else "female"
    claimed = str(persona.get("gender", "")).lower()
    if claimed and claimed != derived:
        out.append({"level": "error", "check": "nric.gender", "message": f"gender digit says {derived}, persona says {claimed}"})
    else:
        out.append({"level": "ok", "check": "nric.gender", "message": derived})
    return out

def check_postcode_state(postcode, state):
    try:
        pc = int(str(postcode))
    except (TypeError, ValueError):
        return [{"level": "error", "check": "postcode.format", "message": "expected 5 digits"}]
    for st, (lo, hi) in POSTCODE_RANGES.items():
        if lo <= pc <= hi:
            if st == state:
                return [{"level": "ok", "check": "postcode.state", "message": f"{pc} fits {st}"}]
            return [{"level": "error", "check": "postcode.state", "message": f"{pc} fits {st}, persona says {state}"}]
    return [{"level": "error", "check": "postcode.state", "message": f"{pc} falls in no state range"}]

def check_phone(phone):
    raw = str(phone or "")
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("60"):  # country code +60
        digits = "0" + digits[2:]
    if not digits.startswith("0"):
        return [{"level": "error", "check": "phone", "message": f"MY numbers start with 0 (got {raw[:14]})"}]
    if digits.startswith("011"):
        rest = digits[3:]
        if len(rest) in (7, 8):
            return [{"level": "ok", "check": "phone", "message": "mobile 011"}]
        return [{"level": "error", "check": "phone", "message": "011 numbers carry 7–8 digits after the prefix"}]
    if digits[:3] in MOBILE_PREFIXES:
        rest = digits[3:]
        if len(rest) == 7:
            return [{"level": "ok", "check": "phone", "message": "mobile"}]
        return [{"level": "error", "check": "phone", "message": f"mobile 01x carries 7 digits after the prefix (got {len(rest)})"}]
    if digits[:2] in LANDLINE_PREFIXES and 7 <= len(digits[2:]) <= 8:
        return [{"level": "ok", "check": "phone", "message": f"landline {digits[:2]}"}]
    return [{"level": "error", "check": "phone", "message": f"not a plausible MY number: {raw[:16]}"}]

def check_bank(bank):
    if str(bank or "").strip() in BANKS:
        return [{"level": "ok", "check": "bank", "message": "BNM licensed (consumer subset)"}]
    return [{"level": "warning", "check": "bank", "message": f"not in the embedded consumer-bank list — verify against bnm.gov.my"}]

def check_name(name):
    """WARNING-only. Malaysian naming is too diverse for hard rules."""
    name = str(name or "").strip()
    if not name:
        return [{"level": "error", "check": "name", "message": "empty"}]
    if name.lower() in ("test", "john doe", "abc", "asdf"):
        return [{"level": "warning", "check": "name.pattern", "message": "placeholder-looking name"}]
    if any(ch.isdigit() for ch in name):
        return [{"level": "warning", "check": "name.pattern", "message": "digits in a person name"}]
    return [{"level": "ok", "check": "name", "message": "plausible"}]

def check_persona(p: dict):
    """Run every check against one persona dict. Missing fields = error (the schema is the contract)."""
    out = []
    required = {
        "nric": lambda v: check_nric(v, p),
        "state": None,
        "postcode": None,
        "phone": None,
        "bank": None,
        "name": None,
        "gender": None,
    }
    for field in required:
        if p.get(field) in (None, ""):
            return [{"level": "error", "check": f"{field}.missing", "message": f"required field '{field}' is empty"}]

    out += check_nric(p["nric"], p)
    out += check_postcode_state(p["postcode"], p["state"])
    out += check_phone(p["phone"])
    out += check_bank(p["bank"])
    out += check_name(p["name"])
    # cross: nric birthplace state vs address state — warning only (people move)
    m = NRIC_RE.match(str(p["nric"]))
    if m:
        bp = BIRTHPLACE_CODES.get(m.group(2))
        if bp and bp != p["state"]:
            out.append({"level": "warning", "check": "cross.birthplace-vs-state", "message": f"born in {bp}, lives in {p['state']} — fine, but keep distributions honest"})
    return out
