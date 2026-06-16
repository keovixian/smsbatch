import os
from requests import Session
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from zeep import Client, Settings
from zeep.transports import Transport
from dotenv import load_dotenv
from helper.logger_config import setup_logger

logger = setup_logger()
load_dotenv()

SOAP_URL = os.getenv("SOAP_URL")

def _create_soap_client():
    if not SOAP_URL:
        raise ValueError("SOAP_URL is not set in environment variables")

    session = Session()
    # Retries for network glitches during WSDL fetching or calls
    retries = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    session.mount("http://", HTTPAdapter(max_retries=retries))
    session.mount("https://", HTTPAdapter(max_retries=retries))
    
    transport = Transport(session=session, timeout=60)
    # strict=False helps with some loose WSDL definitions
    settings = Settings(strict=False, xml_huge_tree=True)
    
    logger.info(f"✅ Start URL: {SOAP_URL}")
    return Client(SOAP_URL, transport=transport, settings=settings)

soap_client = None

try:
    soap_client = _create_soap_client()
    logger.info("✅ SOAP started successfully.")
except Exception as e:
    logger.error(f"CRITICAL: Failed to initialize SOAP client on startup: {e}")