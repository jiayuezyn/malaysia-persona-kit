"""Reference mappings. Facts only — see docs/SOURCES.md for provenance."""

# MyKad birthplace code → state (widely published; verify edge cases vs JPN)
BIRTHPLACE_CODES = {
    "01": "Johor", "02": "Kedah", "03": "Kelantan", "04": "Melaka",
    "05": "Negeri Sembilan", "06": "Pahang", "07": "Pulau Pinang",
    "08": "Perak", "09": "Perlis", "10": "Selangor", "11": "Terengganu",
    "12": "Sabah", "13": "Sarawak",
    "14": "Kuala Lumpur", "15": "Labuan", "16": "Putrajaya",
}
FOREIGN_CODE_RANGE = (21, 59)  # born abroad; exact country mapping has shifted over years

# postcode → state plausible ranges (approximate by design — state-level check only)
POSTCODE_RANGES = {
    "Selangor": (40000, 48999),
    "Kuala Lumpur": (50000, 62999),
    "Johor": (79000, 86999),
    "Kedah": (5000, 9810),
    "Kelantan": (15000, 18500),
    "Melaka": (75000, 78300),
    "Negeri Sembilan": (70000, 73509),
    "Pahang": (25000, 28800),
    "Pulau Pinang": (10000, 14800),
    "Perak": (30000, 36999),
    "Perlis": (1000, 2700),
    "Terengganu": (20000, 24300),
    "Sabah": (87000, 91999),
    "Sarawak": (93000, 98799),
    "Putrajaya": (62000, 62999),
    "Labuan": (87000, 87999),
}

# BNM licensed consumer banks (well-known subset — re-check bnm.gov.my when it matters)
BANKS = {
    "Maybank", "CIMB Bank", "Public Bank", "RHB Bank", "Hong Leong Bank",
    "AmBank", "Bank Islam", "Bank Rakyat", "Alliance Bank", "Affin Bank",
    "OCBC Bank", "UOB", "HSBC", "Standard Chartered", "Citibank",
    "MUFG Bank", "Bank of China", "Al Rajhi Bank", "MBSB Bank",
}

# MY phone numbering: mobile 01x-xxxxxxx (7 or 8 digits after the prefix)
MOBILE_PREFIXES = ("011", "012", "013", "014", "016", "017", "018", "019", "010", "015")
LANDLINE_PREFIXES = ("02", "03", "04", "05", "06", "07", "08", "09")
