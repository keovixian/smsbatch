import os
import pymssql
from dotenv import load_dotenv
from helper.logger_config import setup_logger

logger = setup_logger()
load_dotenv()

SQL_SERVER = os.getenv("SQL_SERVER")
SQL_USER = os.getenv("SQL_USER")
SQL_PASSWORD = os.getenv("SQL_PASSWORD")
SQL_DATABASE = os.getenv("SQL_DATABASE")
SQL_TIMEOUT = int(os.getenv("SQL_TIMEOUT", 5))
SQL_LOGIN_TIMEOUT = int(os.getenv("SQL_LOGIN_TIMEOUT", 5))

if not all([SQL_SERVER, SQL_USER, SQL_PASSWORD, SQL_DATABASE]):
    logger.critical("Missing required SQL env variables (SERVER, USER, PASSWORD, DB)")
    raise ValueError("SQL configuration incomplete")

class SqlConnect:

    @staticmethod
    def get_connection():
        try:
            conn = pymssql.connect(
                server=SQL_SERVER,
                user=SQL_USER,
                password=SQL_PASSWORD,
                database=SQL_DATABASE,
                timeout=SQL_TIMEOUT,
                login_timeout=SQL_LOGIN_TIMEOUT,
                autocommit=False
            )
            logger.info("✅ SQL Server connection created.")
            return conn
        except Exception as e:
            logger.error(f"❌ SQL Server connection failed: {e}")
            return None
    @staticmethod
    def fetchall(sql, params=None):
        conn = SqlConnect.get_connection()
        if not conn:
            return []

        try:
            with conn.cursor(as_dict=True) as cursor:
                cursor.execute(sql, params or [])
                return cursor.fetchall() or []
        except Exception as e:
            logger.error(f"❌ fetchall() failed: {e} | SQL: {sql}")
            return []
        finally:
            conn.close()

    @staticmethod
    def fetchone(sql, params=None):
        conn = SqlConnect.get_connection()
        if not conn:
            return None

        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params or [])
                row = cursor.fetchone()
                if row is None:
                    return None
                return row[0] if len(row) == 1 else row
        except Exception as e:
            logger.error(f"❌ fetchone() failed: {e} | SQL: {sql}")
            return None
        finally:
            conn.close()

    @staticmethod
    def fetchmany(sql, params=None, limit=15):
        conn = SqlConnect.get_connection()
        if not conn:
            return []

        try:
            with conn.cursor(as_dict=True) as cursor:
                cursor.execute(sql, params or [])
                return cursor.fetchmany(limit) or []
        except Exception as e:
            logger.error(f"❌ fetchmany() failed: {e} | SQL: {sql}")
            return []
        finally:
            conn.close()

    @staticmethod
    def execute(sql, params=None):
        conn = SqlConnect.get_connection()
        if not conn:
            return False

        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params or [])
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"❌ execute() failed: {e} | SQL: {sql}")
            try:
                conn.rollback()
            except:
                pass
            return False
        finally:
            conn.close()