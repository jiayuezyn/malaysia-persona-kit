"""mypersona — validate Malaysian synthetic personas before any LLM or pipeline sees them."""
from .checks import check_persona, check_nric, check_postcode_state, check_phone, check_bank, check_name
__all__ = ["check_persona", "check_nric", "check_postcode_state", "check_phone", "check_bank", "check_name"]
__version__ = "0.1.0"
