from logging.handlers import TimedRotatingFileHandler
import os, logging, sys

def setup_logger(name="sms_banking", log_file_name="sms_batch.log"):

    exe_path = os.path.abspath(sys.executable)

    exe_dir = os.path.dirname(exe_path)
    
    log_folder = os.path.normpath(os.path.join(exe_dir, "..", "logs")) 
    
    os.makedirs(log_folder, exist_ok=True) # Ensure the folder exists

    log_file = os.path.join(log_folder, log_file_name)
    # --- END OF MODIFIED LOGIC ---

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:

        file_handler = TimedRotatingFileHandler(
            log_file,
            when="midnight",      # rotate every day
            interval=1,
            backupCount=30,       # keep last 30 days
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