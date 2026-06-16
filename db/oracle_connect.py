import os
import oracledb
from dotenv import load_dotenv
from helper.logger_config import setup_logger

logger = setup_logger()
load_dotenv()

ORACLE_USER = os.getenv("ORACLE_USER")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD")
ORACLE_DSN = os.getenv("ORACLE_DSN")

if not all([ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN]):
    logger.critical("Missing required Oracle env variables (USER, PASSWORD, DSN)")
    raise ValueError("Oracle configuration incomplete")

pool = None

def create_pool():
    global pool

    try:
        pool = oracledb.create_pool(
            user=ORACLE_USER,
            password=ORACLE_PASSWORD,
            dsn=ORACLE_DSN,
            min=2,
            max=10,
            increment=1,
            timeout=60,
            wait_timeout=30,
            ping_interval=60
        )

        logger.info("Oracle connection pool initialized")

    except Exception as ex:
        logger.exception(f"Oracle pool creation failed: {ex}")
        pool = None

create_pool()

class OracleConnect:
    @staticmethod
    def get_connection():
        if pool is None:
            logger.error("Oracle pool is not available")
            return None

        try:
            return pool.acquire()

        except Exception as ex:
            logger.exception(f"Acquire connection failed: {ex}")
            return None
    @staticmethod
    def fetchall(query, params=None):
        try:
            with OracleConnect.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(query, params or {})
                    return cursor.fetchall()

        except Exception as ex:
            logger.exception(
                f"fetchall failed: {ex} | SQL={query}"
            )
            return []
    @staticmethod
    def fetchone(query, params=None):
        try:
            with OracleConnect.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(query, params or {})
                    return cursor.fetchone()

        except Exception as ex:
            logger.exception(
                f"fetchone failed: {ex} | SQL={query}"
            )
            return None
    @staticmethod
    def execute(query, params=None):
        try:
            with OracleConnect.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(query, params or {})
                conn.commit()
                return True

        except Exception as ex:
            logger.exception(
                f"execute failed: {ex} | SQL={query}"
            )
            return False