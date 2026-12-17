import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from mypersona.checks import check_persona, check_phone
from mypersona.reference import BIRTHPLACE_CODES

GOOD = [json.loads(l) for l in (Path(__file__).parent.parent / "fixtures" / "personas-good.jsonl").read_text().splitlines()]
BAD = [json.loads(l) for l in (Path(__file__).parent.parent / "fixtures" / "personas-bad.jsonl").read_text().splitlines()]

def levels(v): return [x["level"] for x in v]

def test_all_good_personas_pass():
    for p in GOOD:
        assert "error" not in levels(check_persona(p)), (p["name"], check_persona(p))

def test_all_bad_personas_fail():
    for p in BAD:
        assert "error" in levels(check_persona(p)), p["name"]

def test_nric_gender_parity():
    assert any(x["check"] == "nric.gender" and x["level"] == "error" for x in check_persona(BAD[2]))

def test_unknown_birthplace_code():
    assert any("unknown birthplace code 99" in x["message"] for x in check_persona(BAD[0]))

def test_invalid_nric_date():
    assert any("not a valid birth date" in x["message"] for x in check_persona(BAD[1]))

def test_postcode_state_mismatch():
    v = check_persona(BAD[3])
    assert any(x["check"] == "postcode.state" and x["level"] == "error" for x in v)

def test_phone_shapes():
    assert levels(check_phone("012-3456789")) == ["ok"]
    assert levels(check_phone("+6012-3456789")) == ["ok"]
    assert levels(check_phone("011-12345678")) == ["ok"]
    assert levels(check_phone("03-79801234")) == ["ok"]
    assert "error" in levels(check_phone("123-45"))

def test_all_states_covered():
    assert len(BIRTHPLACE_CODES) == 16
