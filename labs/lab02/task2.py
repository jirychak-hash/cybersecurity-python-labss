import argparse
import csv
import json
import logging
from pathlib import Path
from datetime import datetime
from collections import defaultdict

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")


def parse_arguments():
    parser = argparse.ArgumentParser(description="User Activity Audit Tool")
    parser.add_argument(
        "--activity-log", required=True, type=Path, help="Path to activity CSV log"
    )
    parser.add_argument(
        "--after-hours", action="store_true", help="Flag to check off-hours activity"
    )
    parser.add_argument(
        "--out-report", required=True, type=Path, help="Path to output JSON report"
    )
    parser.add_argument("--log-file", type=Path, help="Path to save audit log")
    return parser.parse_args()


def is_off_hours(dt: datetime) -> bool:
    if dt.weekday() in (5, 6):
        return True
    if dt.hour >= 22 or dt.hour < 6:
        return True
    return False


def analyze_activity(args):
    if not args.activity_log.exists():
        logging.error(f"File not found: {args.activity_log}")
        return

    logging.info(f"Reading user activity log {args.activity_log}...")

    off_hours_alerts = []
    mass_download_alerts = []

    user_requests_per_minute = defaultdict(lambda: defaultdict(int))
    total_records = 0

    with open(args.activity_log, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_records += 1
            try:
                dt = datetime.strptime(row["Timestamp"], "%Y-%m-%dT%H:%M:%S")
                user = row["UserID"]
                action = row["Action"]
                resource = row["Resource"]
                ip = row["IP"]

                if args.after_hours and is_off_hours(dt):
                    alert = f"User '{user}' performed {action} at {dt.time()} (Resource: {resource}) from IP {ip}"
                    off_hours_alerts.append(alert)
                    logging.warning(f"Off-Hours Activity: {alert}")

                minute_key = dt.replace(second=0, microsecond=0)
                user_requests_per_minute[user][minute_key] += 1

            except Exception as e:
                logging.error(f"Error parsing row: {row}. Error: {e}")

    for user, minutes in user_requests_per_minute.items():
        for minute, count in minutes.items():
            if count > 50:
                alert = f"User '{user}' executed {count} requests within 60 seconds at {minute}"
                mass_download_alerts.append(alert)
                logging.warning(f"Mass Download Anomaly: {alert}")

    logging.info(f"Total records processed: {total_records}.")

    report = {
        "off_hours_alerts": off_hours_alerts,
        "mass_download_alerts": mass_download_alerts,
        "total_records_processed": total_records,
    }

    with open(args.out_report, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)

    logging.info(f"Anomalous activity report written to {args.out_report}")


if __name__ == "__main__":
    args = parse_arguments()

    if args.log_file:
        file_handler = logging.FileHandler(args.log_file)
        file_handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        logging.getLogger().addHandler(file_handler)

    analyze_activity(args)
