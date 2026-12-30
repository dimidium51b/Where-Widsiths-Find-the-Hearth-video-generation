#!/usr/bin/env bash
# Hourly monitor for PegasiB render
# Writes concise summaries to render_monitor_*.log every hour
BASE_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
LOG="$BASE_DIR/render_20251230_4k.log"
MON="$BASE_DIR/render_monitor_20251230.log"
PID_FILE="$BASE_DIR/render_monitor.pid"

# Function to write one summary
write_summary() {
  TS=$(date -u +"%Y-%m-%d %H:%M:%S UTC")
  echo "=== $TS ===" >> "$MON"
  RENDER_PID=$(pgrep -f "python .*main.py" | head -n1 || true)
  if [[ -n "$RENDER_PID" ]]; then
    if ps -p "$RENDER_PID" > /dev/null; then
      echo "Render PID $RENDER_PID: RUNNING" >> "$MON"
    else
      echo "Render PID $RENDER_PID: NOT RUNNING" >> "$MON"
    fi
  else
    echo "Render PID: not found (pgrep returned empty)" >> "$MON"
  fi

  echo "" >> "$MON"
  echo "Latest PERF lines:" >> "$MON"
  grep "PERF t=" "$LOG" 2>/dev/null | tail -n 5 >> "$MON" || true
  echo "" >> "$MON"
  echo "Latest HUD lines:" >> "$MON"
  grep "HUD update sec=" "$LOG" 2>/dev/null | tail -n 5 >> "$MON" || true
  echo "" >> "$MON"
  echo "Combine messages (recent):" >> "$MON"
  grep -i "combine" "$LOG" 2>/dev/null | tail -n 20 >> "$MON" || true
  echo "" >> "$MON"
  echo "Disk usage:" >> "$MON"
  df -h . >> "$MON"
  echo "" >> "$MON"
  echo "Partial files (count and sample):" >> "$MON"
  find "$BASE_DIR/media" -type f -name 'uncached_*.mp4' 2>/dev/null | wc -l >> "$MON" || true
  find "$BASE_DIR/media" -type f -name 'uncached_*.mp4' 2>/dev/null | tail -n 10 >> "$MON" || true
  echo "" >> "$MON"
}

# write an initial summary right away
write_summary

# run loop
echo $$ > "$PID_FILE"
while true; do
  sleep 3600
  write_summary
done
