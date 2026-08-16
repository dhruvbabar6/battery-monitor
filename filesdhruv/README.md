# 🔋 Battery Monitor

A tiny always-on-top floating widget for Windows laptops that shows:
- Your current battery percentage & estimated time remaining
- The apps currently using the most CPU (the best available signal for
  "what's likely draining your battery", since Windows doesn't expose
  true per-app battery-mWh usage to regular apps)

## How to Run

1. Install Python from [python.org](https://www.python.org/downloads/) if you don't have it.
2. Open this folder in **VS Code**.
3. Open a terminal in VS Code (`` Ctrl+` ``) and run:
   ```
   pip install -r requirements.txt
   python battery_monitor.py
   ```
4. A small floating box will appear in the top-right corner of your screen showing your battery status and top CPU-consuming apps. It stays on top of other windows and refreshes every 2 seconds.
5. Click and drag the box to move it anywhere. Click the ✕ to close it.

## Notes
- Laptop only — a desktop PC without a battery will show "No battery detected".
- CPU usage is used as a proxy for power draw since Windows restricts true per-app battery consumption data to system-level tools.

## Made By
- Dhruv Babar — [GitHub](https://github.com/dhruvbabar6)
