import socket
from helper.logger_config import setup_logger

logger = setup_logger("network_helpers")

def is_service_available(url: str, timeout: int = 5) -> bool:
    try:
        host = url.split("//")[-1].split("/")[0].split(":")[0]
        port = int(url.split(":")[-1].split("/")[0]) if ":" in url.split("//")[-1] else 80
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception as e:
        logger.warning(f"Service {url} is not reachable: {e}")
        return False
