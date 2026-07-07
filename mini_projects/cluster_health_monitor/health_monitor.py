#!/usr/bin/env python3
"""
Linux Cluster Health Monitor
-----------------------------
A lightweight system health-check tool for Linux servers / HPC compute nodes.

It parses live output from standard Linux utilities (uptime, free, df, ps)
and produces a clean health report, flagging any metric that crosses a
configurable warning threshold -- useful for quick manual checks or as a
cron job feeding into a monitoring pipeline (e.g. CloudWatch, Slack, email).

Usage:
    python3 health_monitor.py
    python3 health_monitor.py --cpu-threshold 80 --mem-threshold 85 --disk-threshold 90
"""

import argparse
import shutil
import subprocess
import sys
from dataclasses import dataclass


@dataclass
class HealthMetric:
    name: str
    value: float
    unit: str
    threshold: float

    @property
    def status(self) -> str:
        return "WARNING" if self.value >= self.threshold else "OK"


def run_cmd(cmd: list[str]) -> str:
    """Run a shell command safely and return its stdout."""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        return ""


def get_load_average() -> float:
    """Return 1-minute load average as a percentage of CPU capacity."""
    try:
        with open("/proc/loadavg") as f:
            load_1min = float(f.read().split()[0])
        cpu_count = shutil.os.cpu_count() or 1
        return round((load_1min / cpu_count) * 100, 2)
    except Exception:
        return 0.0


def get_memory_usage() -> float:
    """Return memory usage percentage using /proc/meminfo."""
    try:
        meminfo = {}
        with open("/proc/meminfo") as f:
            for line in f:
                parts = line.split(":")
                if len(parts) == 2:
                    meminfo[parts[0].strip()] = int(parts[1].strip().split()[0])
        total = meminfo.get("MemTotal", 1)
        available = meminfo.get("MemAvailable", total)
        used_pct = round(((total - available) / total) * 100, 2)
        return used_pct
    except Exception:
        return 0.0


def get_disk_usage(path: str = "/") -> float:
    """Return disk usage percentage for the given path."""
    total, used, free = shutil.disk_usage(path)
    return round((used / total) * 100, 2)


def build_report(cpu_threshold: float, mem_threshold: float, disk_threshold: float) -> list[HealthMetric]:
    return [
        HealthMetric("CPU Load (1-min avg)", get_load_average(), "%", cpu_threshold),
        HealthMetric("Memory Usage", get_memory_usage(), "%", mem_threshold),
        HealthMetric("Disk Usage (/)", get_disk_usage("/"), "%", disk_threshold),
    ]


def print_report(metrics: list[HealthMetric]) -> int:
    print("=" * 50)
    print(" LINUX / CLUSTER NODE HEALTH REPORT")
    print("=" * 50)
    exit_code = 0
    for m in metrics:
        flag = "⚠️ " if m.status == "WARNING" else "✅"
        print(f"{flag} {m.name:<25} {m.value:>6}{m.unit:<3} [{m.status}] (threshold: {m.threshold}{m.unit})")
        if m.status == "WARNING":
            exit_code = 1
    print("=" * 50)
    return exit_code


def main():
    parser = argparse.ArgumentParser(description="Linux Cluster Health Monitor")
    parser.add_argument("--cpu-threshold", type=float, default=80.0, help="CPU load warning threshold (%%)")
    parser.add_argument("--mem-threshold", type=float, default=85.0, help="Memory usage warning threshold (%%)")
    parser.add_argument("--disk-threshold", type=float, default=90.0, help="Disk usage warning threshold (%%)")
    args = parser.parse_args()

    metrics = build_report(args.cpu_threshold, args.mem_threshold, args.disk_threshold)
    exit_code = print_report(metrics)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
