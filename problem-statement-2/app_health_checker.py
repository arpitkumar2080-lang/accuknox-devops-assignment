import logging
import os
import requests

URLS_TO_CHECK = [
    "https://www.google.com",
    "https://github.com",
    "https://hub.docker.com",
    "https://www.google.com/nonexistent-health-check"  # Test URL to simulate DOWN (HTTP 404)
]

TIMEOUT_SECONDS = 5
LOG_FILE = os.path.join(os.path.dirname(__file__), "app_health.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)


def check_application_health(url):
    try:
        response = requests.get(url, timeout=TIMEOUT_SECONDS)
        status_code = response.status_code

        if 200 <= status_code < 400:
            logging.info(f"[UP] {url} is functioning properly (HTTP {status_code})")
        else:
            logging.warning(f"[DOWN] {url} returned an error status (HTTP {status_code})")
    except requests.exceptions.RequestException as e:
        logging.error(f"[DOWN] {url} is unreachable. Error: {e}")


if __name__ == "__main__":
    logging.info("=== Starting Application Health Checks ===")
    for url in URLS_TO_CHECK:
        check_application_health(url)
    logging.info("=== Application Health Checks Completed ===\n")