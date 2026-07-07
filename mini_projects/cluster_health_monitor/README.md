# Linux Cluster Health Monitor (Python)

A lightweight CLI tool that checks CPU load, memory usage, and disk usage
on a Linux machine or HPC compute node, flags anything over a configurable
threshold, and exits with a non-zero status code on warning -- making it
easy to wire into cron jobs, CI pipelines, or alerting tools (Slack, email, CloudWatch).

## Run
```bash
python3 health_monitor.py
python3 health_monitor.py --cpu-threshold 80 --mem-threshold 85 --disk-threshold 90
```

## What it demonstrates
- Reading live system metrics directly from `/proc/loadavg` and `/proc/meminfo`
- Using `shutil.disk_usage` for disk utilization
- Clean CLI design with `argparse`
- Non-zero exit codes for automation / cron integration
- Type-hinted, dataclass-based Python design

## Example cron usage
```bash
# Run every 15 minutes, log warnings
*/15 * * * * python3 /path/to/health_monitor.py >> /var/log/health_report.log 2>&1
```
