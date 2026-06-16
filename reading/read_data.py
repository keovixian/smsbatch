from model.models import TransactionSMS
from sms.send_sms import send_sms
from helper.safe_convert import safe_float, safe_int, safe_str
from helper.sql_helpers import (insert_sms_failed, delete_failed_sms, fetch_read_sms)
from helper.logger_config import setup_logger

logger = setup_logger()

class ReadingData:
    @staticmethod
    def Readdata(max_consecutive_failures=2):
        
        rows = fetch_read_sms()
        if not rows:
            logger.info("No SMS to send in this batch.")
            return

        consecutive_failures = 0
        sent_refs = set()  # prevent duplicate sending

        for rs in rows:
            try:
                mob = safe_str(rs.get("mobile_no"))
                if not mob:
                    continue

                split_numbers = [num.strip() for num in mob.split(",") if num.strip()]

                acct_no = safe_str(rs.get("cust_ac_no")).strip()
                trn_desc = safe_str(rs.get("trn_desc"))
                bal_before = safe_float(rs.get("bal_before_txn"))
                bal_after = safe_float(rs.get("bal_after_txn"))
                dr_cr = safe_str(rs.get("dr_cr"))
                currency = safe_str(rs.get("ac_ccy"))
                fcy_amt = safe_float(rs.get("fcy_amt"))
                lcy_amt = safe_float(rs.get("lcy_amt"))
                ac_entry_no = safe_int(rs.get("ac_entry_no"))
                notif_seq = safe_int(rs.get("notif_seq"))
                trn_date = safe_str(rs.get("txn_date"))
                trn_ref_no = safe_str(rs.get("trn_ref_no"))

                amt = lcy_amt if currency == "LAK" else fcy_amt
                sign = "-" if dr_cr == "D" else "+"

                msg = (
                    f"ACCT: {acct_no}\n"
                    f"DATE: {trn_date}\n"
                    f"BBAL: {bal_before:,.2f}{currency}\n"
                    f"AMT: {sign}{amt:,.2f}{currency}\n"
                    f"ABAL: {bal_after:,.2f}{currency}\n"
                    f"DESC: {trn_desc}"
                )

                for msisdn in split_numbers:
                    if (msisdn, trn_ref_no) in sent_refs:
                        continue
                    sent_refs.add((msisdn, trn_ref_no))

                    txn = TransactionSMS(
                        msisdn=msisdn,
                        message=msg,
                        acct_no=acct_no,
                        trn_desc=trn_desc,
                        trn_ref_no=trn_ref_no,
                        bal_before_txn=bal_before,
                        bal_after_txn=bal_after,
                        dr_cr=dr_cr,
                        ac_ccy=currency,
                        txn_date=trn_date,
                        fcy_amt=fcy_amt,
                        lcy_amt=lcy_amt,
                        ac_entry_no=ac_entry_no,
                        notif_seq=notif_seq
                    )

                    success, code = send_sms(txn)

                    # ✅ SUCCESS
                    if success and code == "20":
                        logger.info(f"SMS sent successfully → {msisdn} | acct {acct_no}") 
                        consecutive_failures = 0
                        continue

                    # 🌐 RETRYABLE NETWORK
                    elif code in ("97", "98"):
                        consecutive_failures += 1
                        logger.warning(f"Retryable failure → {msisdn} | code {code}")
                        if code == "98" and consecutive_failures >= max_consecutive_failures:
                            logger.error("Service unreachable repeatedly. Stopping batch.")
                            return
                        continue

                    elif code == '99':
                        logger.warning(f"Skipped internal error (99) and Restrart Service Now → {msisdn} | acct {acct_no}")
                        consecutive_failures = 0
                        continue

                    # ❌ PERMANENT FAILURE
                    else:
                        logger.info(f"Permanent failure ({code}) → {msisdn} | {acct_no}")
                        try:
                            # 1️⃣ Log failed SMS
                            insert_sms_failed(txn, code)
                            logger.info(f"Inserted failed SMS → {msisdn} | acct {acct_no} | code {code}")

                            # 2️⃣ Delete from main table
                            delete_failed_sms(acct_no, notif_seq)
                            logger.info(f"Deleted from main table → acct {acct_no} | notif {notif_seq}")
                        except Exception as e:
                            logger.error(f"Failed to insert failed SMS: {e}")

                        consecutive_failures = 0
                        continue

            except Exception as e:
                logger.error(f"Error processing account {acct_no}: {e}")
                continue