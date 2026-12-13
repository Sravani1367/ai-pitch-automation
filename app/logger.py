
import logging
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent.parent / "logs" / "workflow.log"

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

logger = logging.getLogger("pitch_automation")


def log_event(message):
    logger.info(message)


def log_error(message):
    logger.error(message)
