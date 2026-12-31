# Logging Setup - Complete Reference

## Overview
A comprehensive logging system has been implemented that outputs to **both terminal and file**.

## Log Files
- **File location**: `render_YYYYMMDD_HHMMSS.log` (timestamped for each run)
- **Terminal**: All logs also print to console in real-time

## What Gets Logged

### main_pegasi_song_1.py
- ✓ Render pipeline start/end
- ✓ Phase progress (MIDI parsing → chunk rendering → stitching)
- ✓ Each chunk's time range and event count
- ✓ Scene initialization details
- ✓ Render success/failure with full error traces
- ✓ ffmpeg output status

### renderer.py
- ✓ Scene construction start
- ✓ Total orbits to generate
- ✓ Individual orbit generation (every 10th logged)
- ✓ Animation progress
- ✓ Camera setup and complexity layers
- ✓ Scene completion

### data_parser.py
- ✓ MIDI file loading
- ✓ Audio file loading with duration
- ✓ Total events extracted
- ✓ Timeline and note/velocity ranges
- ✓ Audio envelope extraction details

## How to Read Logs

### Example Terminal Output
```
2025-12-29 14:23:45,123 - __main__ - INFO - ================================================================================
2025-12-29 14:23:45,124 - __main__ - INFO - Starting 51 Pegasi B Renderer
2025-12-29 14:23:45,124 - __main__ - INFO - ================================================================================
2025-12-29 14:23:45,456 - __main__ - INFO - 
================================================================================
2025-12-29 14:23:45,457 - __main__ - INFO - Phase 1: Parsing MIDI data
```

### Log Level Breakdown
- **INFO**: Major milestones and progress
- **DEBUG**: Detailed progression (every 10 events, individual settings)
- **ERROR**: Problems that occurred
- **CRITICAL**: Fatal errors that stop execution

## Finding Stuck Points
If the render hangs:
1. Check the log file for the last logged message
2. That indicates where the process stopped
3. Look for ERROR or CRITICAL entries above that point
4. Common stuckpoints:
   - MIDI loading (large files)
   - Audio envelope extraction (memory/processing)
   - Spirograph point calculation (many events)
   - Animation playback (Manim rendering)
   - FFmpeg stitching (file I/O)

## Log Location
When you run the script, a log file is created:
```bash
cat render_*.log    # View the most recent log
tail -f render_*.log # Follow log in real-time (if running in new terminal)
```

## Debugging Tips
- **Fast-forward**: Edit `main_pegasi_song_1.py` to render only chunk 0:
  ```python
  for i in range(1):  # Changed from range(60)
  ```
- **Check chunk safety**: Look for "Skipping event" logs (boundary issues)
- **Monitor memory**: Watch for slowdown in spiral point calculation
- **Validate MIDI**: Logs show timeline and note ranges
