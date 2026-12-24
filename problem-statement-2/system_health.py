import logging
import os
import psutil

# Threshold limits (in percentage)
CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 80
DISK_THRESHOLD = 80

LOG_FILE = os.path.join(os.path.dirname(__file__), "system_health.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)


def check_system_health():
    logging.info("=== Starting System Health Check ===")
    alerts = []

    # 1. CPU Usage
    cpu_usage = psutil.cpu_percent(interval=1)
    logging.info(f"CPU Usage: {cpu_usage}%")
    if cpu_usage > CPU_THRESHOLD:
        alerts.append(f"ALERT: High CPU usage detected ({cpu_usage}% > {CPU_THRESHOLD}%)")

    # 2. Memory Usage
    memory_usage = psutil.virtual_memory().percent
    logging.info(f"Memory Usage: {memory_usage}%")
    if memory_usage > MEMORY_THRESHOLD:
        alerts.append(f"ALERT: High Memory usage detected ({memory_usage}% > {MEMORY_THRESHOLD}%)")

    # 3. Disk Usage
    disk_usage = psutil.disk_usage("/").percent
    logging.info(f"Disk Usage: {disk_usage}%")
    if disk_usage > DISK_THRESHOLD:
        alerts.append(f"ALERT: High Disk usage detected ({disk_usage}% > {DISK_THRESHOLD}%)")

    # 4. Running Processes
    process_count = len(psutil.pids())
    logging.info(f"Total Running Processes: {process_count}")

    if alerts:
        for alert in alerts:
            logging.warning(alert)
    else:
        logging.info("All system metrics are within healthy thresholds.")

    logging.info("=== System Health Check Completed ===\n")


if __name__ == "__main__":
    check_system_health()