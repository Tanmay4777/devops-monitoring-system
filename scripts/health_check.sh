#!/usr/bin/env bash
set -euo pipefail

CPU_LIMIT="${1:-80}"
MEM_LIMIT="${2:-80}"
DISK_LIMIT="${3:-85}"
LOG_FILE="health_check.log"

TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | awk '{print 100 - $8}' | cut -d'.' -f1 2>/dev/null || echo "0")
MEM_USAGE=$(free | awk '/Mem:/ {printf("%.0f", $3/$2 * 100)}' 2>/dev/null || echo "0")
DISK_USAGE=$(df -h / | awk 'NR==2 {gsub("%",""); print $5}' 2>/dev/null || echo "0")

echo "[$TIMESTAMP] CPU=${CPU_USAGE}% MEM=${MEM_USAGE}% DISK=${DISK_USAGE}%" | tee -a "$LOG_FILE"

if [ "$CPU_USAGE" -ge "$CPU_LIMIT" ]; then
  echo "[$TIMESTAMP] ALERT: High CPU usage (${CPU_USAGE}% >= ${CPU_LIMIT}%)" | tee -a "$LOG_FILE"
fi
if [ "$MEM_USAGE" -ge "$MEM_LIMIT" ]; then
  echo "[$TIMESTAMP] ALERT: High Memory usage (${MEM_USAGE}% >= ${MEM_LIMIT}%)" | tee -a "$LOG_FILE"
fi
if [ "$DISK_USAGE" -ge "$DISK_LIMIT" ]; then
  echo "[$TIMESTAMP] ALERT: High Disk usage (${DISK_USAGE}% >= ${DISK_LIMIT}%)" | tee -a "$LOG_FILE"
fi
