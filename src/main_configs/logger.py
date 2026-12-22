import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(filename)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)