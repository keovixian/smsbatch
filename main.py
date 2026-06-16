import time
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError
from helper.logger_config import setup_logger
from fetching.fetch_data import FetchingData
from reading.read_data import ReadingData
from service.task_runner import run_task

logger = setup_logger()

# ==========================================================
# Configuration
# ==========================================================
BATCH_INTERVAL = 20     # total batch cycle time (seconds)
FETCH_TIMEOUT = 25      # max time for fetch task
SEND_TIMEOUT = 40       # max time for sending loop
MAX_WORKERS = 2         # number of parallel SMS threads


# ==========================================================
# Send Pending SMS
# ==========================================================
def send_pending_sms(executor):
    start_time = time.time()
    total_sent = 0

    while True:
        # Stop if batch send timeout reached
        if time.time() - start_time > SEND_TIMEOUT:
            logger.warning("⚠ Send timeout reached. Remaining SMS will retry next batch.")
            break

        try:
            pending_sms = ReadingData.Readdata()

            if not pending_sms:
                logger.info("✅ No pending SMS left.")
                break

            logger.info(f"📨 Sending {len(pending_sms)} SMS...")

            futures = {executor.submit(sms.send): sms for sms in pending_sms}

            for future in as_completed(futures):
                try:
                    success, code = future.result(timeout=10)

                    if success:
                        total_sent += 1
                    else:
                        logger.warning(f"❌ SMS failed with code: {code}")

                except TimeoutError:
                    logger.error("⏱ SMS send timeout.")
                except Exception as e:
                    logger.error(f"❌ SMS sending error: {e}")

            time.sleep(0.2)

        except Exception as e:
            logger.error(f"❌ Error in send loop: {e}", exc_info=True)
            break

    logger.info(f"📊 Total SMS sent this batch: {total_sent}")


# ==========================================================
# Main Scheduler
# ==========================================================
def run_scheduler():
    executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)

    try:
        while True:
            cycle_start = time.time()

            logger.info("=" * 60)
            logger.info("🚀 Starting new batch cycle...")

            # --------------------------------------------------
            # 1. Fetch new transactions
            # --------------------------------------------------
            try:
                fetch_success = run_task(
                    executor,
                    FetchingData.GetData,
                    "Fetch new transactions",
                    timeout=FETCH_TIMEOUT
                )

                if not fetch_success:
                    logger.warning("⚠ Fetch returned no data or failed.")

            except Exception as fetch_error:
                logger.error(f"❌ Fetch task error: {fetch_error}", exc_info=True)

            # --------------------------------------------------
            # 2. Send pending SMS
            # --------------------------------------------------
            logger.info("📤 Sending pending SMS...")
            send_pending_sms(executor)

            # --------------------------------------------------
            # 3. Sleep until next cycle
            # --------------------------------------------------
            elapsed = time.time() - cycle_start
            sleep_time = max(0, BATCH_INTERVAL - elapsed)

            logger.info(f"😴 Batch complete. Sleeping {sleep_time:.1f}s...")
            time.sleep(sleep_time)

    except KeyboardInterrupt:
        logger.info("👋 Scheduler stopped by user.")

    except Exception as critical_error:
        logger.critical(f"🛑 Critical crash: {critical_error}", exc_info=True)

    finally:
        executor.shutdown(wait=True)
        logger.info("✅ Scheduler exited cleanly")


# ==========================================================
# Entry Point
# ==========================================================
if __name__ == "__main__":
    run_scheduler()