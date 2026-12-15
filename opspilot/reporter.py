"""Write per-cycle text and JSON reports and an append-only CSV history."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from datetime import datetime


def render_text_report(report: dict) -> str:
    system = report["system"]
    summary = report["summary"]
    lines = [
        "OpsPilot Health Report",
        f"Checked at: {system['timestamp']}",
        f"Host: {system['hostname']}",
        f"CPU usage: {system['cpu_percent']:.1f}%",
        f"RAM usage: {system['ram_percent']:.1f}%",
        "",
        f"Websites online: {summary['websites_online']}/{summary['websites_checked']}",
    ]
    for result in report.get("websites", []):
        details = [result["status"].replace("_", " ").upper()]
        if result["http_status"] is not None:
            details.append(f"HTTP {result['http_status']}")
        details.append(f"{result['response_time_ms']:.2f} ms")
        if result["error"]:
            details.append(result["error"])
        lines.append(f"- {result['url']} | " + " | ".join(details))

    lines.extend(("", f"Alerts: {summary['alert_count']}"))
    for alert in report.get("alerts", []):
        lines.append(f"- [{alert['severity'].upper()}] {alert['message']}")
    return "\n".join(lines) + "\n"


def save_report(report: dict, report_directory: str | Path) -> Path:
    directory = Path(report_directory)
    directory.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    report_path = directory / f"report_{timestamp}.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report_path.with_suffix(".txt").write_text(render_text_report(report), encoding="utf-8")

    history_path = directory / "history.csv"
    fields = [
        "timestamp", "hostname", "cpu_percent", "ram_percent",
        "websites_checked", "websites_online", "websites_with_issues", "alert_count",
    ]
    summary = report["summary"]
    row = {
        "timestamp": report["system"]["timestamp"],
        "hostname": report["system"]["hostname"],
        "cpu_percent": report["system"]["cpu_percent"],
        "ram_percent": report["system"]["ram_percent"],
        "websites_checked": summary["websites_checked"],
        "websites_online": summary["websites_online"],
        "websites_with_issues": summary["websites_with_issues"],
        "alert_count": summary["alert_count"],
    }
    is_new = not history_path.exists() or history_path.stat().st_size == 0
    with history_path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        if is_new:
            writer.writeheader()
        writer.writerow(row)
    return report_path
