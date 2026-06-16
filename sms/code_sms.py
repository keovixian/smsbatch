# sms/code_sms.py (or a common config module)
LOGICAL_FAILURE_CODES = {
    "01", "02", "03", "04", "05",
    "10", "11", "12", "13", "14", "15",
    "16", "17", "18",
    "22", "21","23", 
    "30", "97", "98", "99", "100"
}

# Optional: Human-readable meanings
CODE_MEANINGS = {
    "01": "Please try again",
    "02": "Incorrect {Parameter}",
    "03": "Incorrect msisdn",
    "04": "Cannot use this Service",
    "05": "Header Message Incorrect",
    "10": "User or Key incorrect",
    "11": "Cannot generate transaction ID",
    "12": "Cannot insert transaction ID",
    "13": "Subscriber not found",
    "14": "Not a prepaid number",
    "15": "Sim Master incorrect",
    "16": "Sim Master balance insufficient",
    "17": "Cannot use this Service",
    "18": "Cannot adjust Sim Master balance",
    "20": "Operation successful",
    "21": "Cannot recharge money to OCS",
    "22": "Cannot pay BSS",
    "23": "Cannot pay Billing",
    "30": "Incorrect network type",
    "97": "Network Error (HTTP 500/Timeout)",
    "98": "Service Unreachable (Socket/Ping Error)",
    "99": "Internal Script Exception",
    "100": "Unknown or unexpected return code"
}
