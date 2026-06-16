from db import sql_connect as sqlDb
from helper import safe_convert as sh  
from helper.logger_config import setup_logger
from sms import code_sms

logger = setup_logger()

def insert_trxn_flexcube(params):
    try:
        sql_insert = """
            INSERT INTO [dbo].[trxn_all_flexcub]
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        success = sqlDb.SqlConnect.execute(sql_insert, params)
        if success:
            return True
        else:
            return False
    except Exception as e:
        logger.error(f"Error inserting trxn_all_flexcub: {e}")
        return False


def insert_sms_failed(txn, sms_stat):
    try:
        code_message = code_sms.CODE_MEANINGS.get(sms_stat, 'Unknown error')
        sms_stat_combined = f"{sms_stat},{code_message}"
        
        # 1️⃣ Check if this failed SMS already exists
        check_sql = """
            SELECT 1 
            FROM [dbo].[trxn_sms_failed]
            WHERE cust_ac_no = %s AND mobile_no = %s AND sms_stat = %s
        """
        exists = sqlDb.SqlConnect.fetchone(check_sql, (txn.acct_no, txn.msisdn, sms_stat))

        if exists:
            logger.warning(f"Failed SMS already exists for {txn.msisdn}, skipping insert.")
            return

        # 2️⃣ Insert failed SMS
        sqlDb.SqlConnect.execute(
            """
            INSERT INTO [dbo].[trxn_sms_failed]
            (cust_ac_no, trn_desc, trn_ref_no, bal_before_txn, bal_after_txn, dr_cr, ac_ccy,
             txn_date, fcy_amt, lcy_amt, ac_entry_no, mobile_no, sms_stat, created_at, notif_seq)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,GETDATE(),%s)
            """,
            (
                txn.acct_no,
                txn.trn_desc,
                txn.trn_ref_no,
                sh.safe_float(txn.bal_before_txn),
                sh.safe_float(txn.bal_after_txn),
                txn.dr_cr,
                txn.ac_ccy,
                txn.txn_date,
                sh.safe_float(txn.fcy_amt),
                sh.safe_float(txn.lcy_amt),
                sh.safe_int(txn.ac_entry_no),
                txn.msisdn,
                sms_stat_combined,
                sh.safe_int(txn.notif_seq)
            )
        )
        logger.info(f"Inserted failed SMS for {txn.acct_no} ({txn.msisdn}).")

    except Exception as e:
        logger.error(f"Error inserting failed SMS for {txn.acct_no} ({txn.msisdn}): {e}")

def update_last_max_txn():
    try:
        sqlDb.SqlConnect.execute("""
            UPDATE [dbo].[last_max_txn]
            SET [last] = (
              SELECT ISNULL(MAX(notif_seq), 0) FROM [dbo].[trxn_all_flexcub]
            )
        """)
        logger.info(f"Updated last_max_txn successfully.")
    except Exception as e:
        logger.error(f"Error updating last_max_txn: {e}")

def update_sms_success(acct_no: str, sms_stat: str, notif_seq: int = None):
    try:
        if notif_seq is not None:
            sql = """
                UPDATE [dbo].[trxn_all_flexcub]
                SET sms_stat=%s
                WHERE cust_ac_no=%s AND notif_seq=%s
            """
            params = (sms_stat, acct_no, notif_seq)
        else:
            sql = """
                UPDATE [dbo].[trxn_all_flexcub]
                SET sms_stat=%s
                WHERE cust_ac_no=%s
            """
            params = (sms_stat, acct_no)

        sqlDb.SqlConnect.execute(sql, params)
        logger.info(f"[UPDATE SUCCESS] Updated sms_stat for acct_no={acct_no}, notif_seq={notif_seq}")
    except Exception as e:
        logger.error(f"[UPDATE FAILED] Could not update sms_stat for acct_no={acct_no}, notif_seq={notif_seq}: {e}")

def delete_failed_sms(cust_ac_no: str, notif_seq: int):
    try:
        sql = """
        DELETE FROM [dbo].[trxn_all_flexcub]
        WHERE cust_ac_no = %s AND notif_seq = %s
        """
        params = (cust_ac_no, notif_seq)
        success = sqlDb.SqlConnect.execute(sql, params)
        if success:
            logger.info(f"Deleted failed SMS for cust_ac_no={cust_ac_no}, notif_seq={notif_seq}.")
        else:
            logger.error(f"Failed to delete failed SMS for cust_ac_no={cust_ac_no}, notif_seq={notif_seq}.")
        return success
    except Exception as e:
        logger.error(f"Error deleting failed SMS for cust_ac_no={cust_ac_no}, notif_seq={notif_seq}: {e}")
        return False

def get_last_value():
    try:
        query = "SELECT [last] FROM [dbo].[last_max_txn]"
        last_row = sqlDb.SqlConnect.fetchone(query)

        if last_row is None:
            last_value = 0
        else:
            last_value = int(last_row)
            
        # logger.info(f"Last processed notif_seq = {last_value}")
        return last_value

    except Exception as e:
        logger.error(f"Error fetching last_value: {e}")
        return 0

def fetch_read_sms(limit: int = 15) -> list:
    try:
        sql_query = """
            SELECT * 
            FROM [dbo].[trxn_all_flexcub] 
            WHERE SUBSTRING(sms_stat, 1, 1) = '1'
        """
        rows = sqlDb.SqlConnect.fetchmany(sql_query, limit=limit)
        logger.info(f"Fetched {len(rows)} read SMS rows (limit={limit}).")
        return rows

    except Exception as e:
        logger.error(f"Error fetching read SMS rows: {e}")
        return []

def fetch_one_read_sms() -> list:
    try:
        sql_query = """
            SELECT *
            FROM trxn_all_flexcub taf
            WHERE taf.notif_seq = '109534665'
        """
        rows = sqlDb.SqlConnect.fetchone(sql_query)

        logger.info(f"Fetched {len(rows)} read SMS rows.")
        return rows

    except Exception as e:
        logger.error(f"Error fetching read SMS rows: {e}")
        return []