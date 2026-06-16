from db import oracle_connect as oracleDb
from helper.logger_config import setup_logger

logger = setup_logger()

def fetch_oracle_transactions(last_value):
    try:
        oracle_sql = f"""
            SELECT * FROM (
                SELECT *
                FROM stbvw_smsbank_notif a
                WHERE a.notif_seq > '{last_value}'
            ) WHERE ROWNUM BETWEEN 1 AND 15
        """
        rows = oracleDb.OracleConnect.fetchall(oracle_sql)
        return rows or []
    except Exception as e:
        logger.error(f"Error fetching from Oracle: {e}")
        return []

def fetch_oracle_resending_transactions():
    try:
        oracle_sql = f"""
            SELECT * FROM stbvw_smsbank_notif WHERE trn_ref_no IN ('107CHWL260500001', '107LOCH260480002');
        """
        rows = oracleDb.OracleConnect.fetchall(oracle_sql)
        return rows or []
    except Exception as e:
        logger.error(f"Error fetching from Oracle: {e}")
        return []
