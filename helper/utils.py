import os
import sys
from dotenv import load_dotenv
def load_env_config(logger=None):
   
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(sys.argv[0]))
    
    env_path = os.path.join(base_path, ".env")
    
    if os.path.exists(env_path):
        load_dotenv(env_path)
        if logger:
            logger.debug(f".env file loaded from {env_path}")
    else:
        warning_msg = f"⚠️ Warning: .env file not found at {env_path}. Proceeding without environment variables."
        if logger:
            logger.warning(warning_msg)
        else:
            print(warning_msg)