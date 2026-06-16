from logging.handlers import TimedRotatingFileHandler
import os, logging, sys

if getattr(sys, 'frozen', False):
    # Only needed for EXE
    os.system("chcp 65001")  # change Windows console to UTF-8
    
def setup_logger(name="sms_banking", log_file_name="sms_batch.log"):

    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    log_folder = os.path.join(base_path, "..", "logs")
    os.makedirs(log_folder, exist_ok=True)

    log_file = os.path.join(log_folder, log_file_name)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:

        file_handler = TimedRotatingFileHandler(
            log_file,
            when="midnight",     # rotate every day
            interval=1,
            backupCount=30,      # keep last 30 days
            encoding="utf-8",
            delay=True
        )

        file_handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(message)s"
        ))

        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(message)s"
        ))

        logger.addHandler(file_handler)
        logger.addHandler(console)

    return logger
