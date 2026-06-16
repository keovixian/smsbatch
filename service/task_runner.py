from concurrent.futures import ThreadPoolExecutor, TimeoutError, Future
from helper.logger_config import setup_logger 

logger = setup_logger() 

def run_task(executor: ThreadPoolExecutor, task_func, task_name: str, timeout: int = 60):

    future: Future = executor.submit(task_func)
    
    try:
        logger.info(f"⏳ Starting task: {task_name}...")
        result = future.result(timeout=timeout)
        logger.info(f"🟢 Task completed successfully: {task_name}.")
        return result
    
    except TimeoutError:
        logger.warning(f"⏰ Task timed out after {timeout} seconds: {task_name}. Cancelling future.")
        future.cancel()
        return None
    
    except Exception as e:
        logger.error(f"❌ Error in task {task_name}: {type(e).__name__}: {e}")
        return None