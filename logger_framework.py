import os
import queue
import threading
import time
import json
from datetime import datetime

LOGS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "logs"))
REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "reports"))

os.makedirs(LOGS_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

CHANNELS = {
    "command": "command.txt",
    "execution": "execution.txt",
    "error": "error.txt",
    "mqtt": "mqtt.txt",
    "automation": "automation.txt",
    "integration": "integration.txt",
    "outlook": "outlook.txt",
    "ai": "ai.txt"
}

log_queue = queue.Queue()
_worker_thread = None
_stop_event = threading.Event()

def _log_worker():
    while not _stop_event.is_set() or not log_queue.empty():
        try:
            record = log_queue.get(timeout=0.1)
        except queue.Empty:
            continue

        if record is None:
            log_queue.task_done()
            break

        timestamp, channel, level, message = record
        filename = CHANNELS.get(channel.lower(), "general.txt")
        filepath = os.path.join(LOGS_DIR, filename)

        log_line = f"[{timestamp}] [{level.upper()}] {message}\n"
        try:
            with open(filepath, "a", encoding="utf-8") as f:
                f.write(log_line)
        except Exception as e:
            # Fallback to stdout if file write fails
            print(f"Failed to write to log file {filepath}: {e}")

        # Also log to error.txt if it's an error
        if level.upper() == "ERROR" and channel.lower() != "error":
            err_filepath = os.path.join(LOGS_DIR, "error.txt")
            err_line = f"[{timestamp}] [{channel.upper()}] {message}\n"
            try:
                with open(err_filepath, "a", encoding="utf-8") as f:
                    f.write(err_line)
            except Exception:
                pass

        log_queue.task_done()

def start_logger():
    global _worker_thread
    if _worker_thread is None or not _worker_thread.is_alive():
        _stop_event.clear()
        _worker_thread = threading.Thread(target=_log_worker, daemon=True)
        _worker_thread.start()

def stop_logger():
    global _worker_thread
    if _worker_thread is not None and _worker_thread.is_alive():
        log_queue.put(None)
        _stop_event.set()
        _worker_thread.join(timeout=1.0)
        _worker_thread = None

def log(channel, message, level="INFO"):
    timestamp = datetime.now().isoformat()
    log_queue.put((timestamp, channel, level, message))

# Start the logger automatically on import
start_logger()
