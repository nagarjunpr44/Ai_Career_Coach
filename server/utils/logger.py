# server/utils/logger.py
import datetime as _dt

def log(message: str):
    """
    Print a timestamped log message to stdout.
    """
    ts = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {message}")
