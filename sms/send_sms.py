import time
import os
import requests
from datetime import datetime as dt
from requests.exceptions import RequestException, ConnectionError, Timeout
from dotenv import load_dotenv

from helper import safe_convert as sh
from helper.sql_helpers import update_sms_success
from helper.logger_config import setup_logger
from helper.network_helpers import is_service_available
from model.models import TransactionSMS

logger = setup_logger()
load_dotenv()

USER_ID = os.getenv("USER_ID")
HEADER_ID = os.getenv("HEADER_ID")
PROVIDER_CODE = os.getenv("PROVIDER_CODE")
SOAP_URL = os.getenv("SOAP_URL")

def send_sms(txn: TransactionSMS, max_attempts=3, initial_delay=2):
    """
    Returns:
        (True, "20") -> Success
        (False, "97") -> Network error
        (False, "98") -> Service unreachable
        (False, "XX") -> Logical/Business failure
    """
    if not txn or not txn.msisdn or not txn.message:
        logger.error("Invalid TransactionSMS: missing msisdn or message")
        return False, "99"
    
    attempt = 0
    delay = initial_delay
    last_error_code = "99"

    while attempt < max_attempts:
        attempt += 1

        # 1️⃣ Check service availability
        if not is_service_available(SOAP_URL):
            logger.warning(f"[Attempt {attempt}] SMS service unreachable.")
            last_error_code = "98"

            if attempt < max_attempts:
                logger.info(f"Retrying in {delay}s...")
                time.sleep(delay)
                delay *= 2
                continue

            return False, "98"

        try:
            payload = {
                "mobile_no": txn.msisdn,
                "title": HEADER_ID,
                "msg": txn.message,
                "provider_code": PROVIDER_CODE
            }

            response = requests.post(
                SOAP_URL, 
                json=payload, 
                timeout=(5, 30), 
                headers={"Content-Type": "application/json"})

            # ✅ SUCCESS (HTTP 200)
            if response.status_code == 200:
                try:
                    data = response.json()
                    result = data.get("SendSMSResult", {})
                    result_code = sh.safe_str(result.get("ResultCode", ""))

                    if result_code == "20":
                        timestamp = dt.now().strftime("%Y-%m-%d %H:%M:%S")
                        sms_stat = f"20,{timestamp}"

                        update_sms_success(txn.acct_no, sms_stat, txn.notif_seq)

                        logger.info(f"SMS SUCCESS → {txn.msisdn} | Trans_id={result.get('Trans_id','')}")
                        return True, "20"

                    # Provider returned non-20 inside 200
                    logger.warning(f"Unexpected result code inside 200: {result_code} | Code: {result_code}")
                    return False, result_code or "99"

                except Exception as e:
                    logger.error(f"99,Internal Script Exception. Please Restart SMS Service: {e}")
                    return False, "99"

            # ❌ BUSINESS FAILURE (HTTP 500 etc.)
            else:
                try:
                    err_data = response.json()
                    err_code_raw = sh.safe_str(err_data.get("code", "UNKNOWN"))

                    # LTC-13 → 13
                    if "-" in err_code_raw:
                        err_code = err_code_raw.split("-")[1]
                    else:
                        err_code = err_code_raw

                    logger.warning(f"Business failure → {txn.msisdn} | " f"HTTP {response.status_code} | Code {err_code}")

                    # All other 500 errors = permanent failure
                    return False, err_code

                except Exception as e:
                    logger.error(f"99,Internal Script Exception. Please Restart SMS Service: {e}")
                    return False, "99"

        # 🌐 NETWORK ERRORS (Retryable)
        except (RequestException, ConnectionError, Timeout) as e:
            logger.warning(f"[Attempt {attempt}] Network error for {txn.msisdn}: {e}")
            last_error_code = "97"

            if attempt < max_attempts:
                logger.info(f"Retrying in {delay}s...")
                time.sleep(delay)
                delay *= 2
                continue

            return False, "97"

        # 💥 UNEXPECTED ERROR
        except Exception as e:
            logger.error(f"[Attempt {attempt}] General exception for {txn.msisdn}: {e}")
            return False, "99"

    logger.error(f"All attempts failed for {txn.msisdn}. Last Code: {last_error_code}")
    return False, last_error_code