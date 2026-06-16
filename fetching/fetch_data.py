import time
from datetime import datetime as dt
from helper.oracle_helpers import fetch_oracle_transactions
from helper.sql_helpers import insert_trxn_flexcube, update_last_max_txn, get_last_value
from helper.logger_config import setup_logger

logger = setup_logger()

class FetchingData:
    @staticmethod
    def GetData():
        last_value = get_last_value()
        logger.info(f"Last processed notif_seq = {last_value}")

        # Fetch from Oracle
        rows = fetch_oracle_transactions(last_value)
    
        if not rows:
            logger.info("No new transactions found in Oracle.")
            time.sleep(60)
            return 

        logger.info(f"Fetched {len(rows)} rows from Oracle.")

        inserted_count = 0

        for rs in rows:
            try:
                dt_str = str(rs[7]).strip()
                date_trn = dt.strptime(dt_str, '%Y-%m-%d %H:%M:%S')
                date_cov = date_trn.strftime("%Y-%m-%d %H:%M:%S %p")

                fcy = "" if str(rs[8]).strip().lower() == "none" else str(rs[8])

                params = (
                    rs[0], rs[1], rs[2], rs[3], rs[4], rs[5],
                    rs[6], date_cov, fcy,
                    rs[9], rs[10], rs[11], rs[12], rs[13]
                )

                if insert_trxn_flexcube(params):
                    inserted_count += 1

            except Exception as e:
                logger.error(f"Error inserting row {rs}: {e}")

        logger.info(f"Total inserted trxn_all_flexcub rows: {inserted_count}")

        # Update last_max_txn with error handling
        try:
            update_last_max_txn()
        except Exception as e:
            logger.error(f"Error updating last_max_txn: {e}")
            
        
