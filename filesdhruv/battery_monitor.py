"""
Battery & App Usage Monitor
----------------------------
A small always-on-top floating box that shows:
  - Current battery percentage & time remaining
  - The top apps currently using the most CPU (best available proxy
    for "which app is draining your battery", since Windows does not
    expose true per-app battery-mWh usage to normal applications
    without admin-level power-meter access).

Run:
    pip install psutil
    python battery_monitor.py

Tested on Windows 10/11 laptops.
"""

import tkinter as tk
import psutil
import time

REFRESH_MS = 2000          # how often to refresh (milliseconds)
TOP_N = 5                  # how many top apps to show


class BatteryMonitor:
    def __init__(self, root):
        self.root = root
        self.root.title("Battery Monitor")
        self.root.overrideredirect(True)          # remove title bar -> tiny clean box
        self.root.attributes("-topmost", True)     # always on top
        self.root.attributes("-alpha", 0.92)        # slight transparency
        self.root.configure(bg="#1e1e1e")

        # Position window in the top-right corner of the screen
        w, h = 260, 230
        screen_w = self.root.winfo_screenwidth()
        self.root.geometry(f"{w}x{h}+{screen_w - w - 20}+20")

        # Allow dragging the borderless window around
        self.root.bind("<ButtonPress-1>", self.start_move)
        self.root.bind("<B1-Motion>", self.do_move)

        # Header
        header = tk.Frame(self.root, bg="#2d2d2d")
        header.pack(fill="x")
        tk.Label(
            header, text="🔋 Battery Monitor", fg="white", bg="#2d2d2d",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=8, pady=6)
        close_btn = tk.Label(
            header, text="✕", fg="white", bg="#2d2d2d",
            font=("Segoe UI", 10, "bold"), cursor="hand2"
        )
        close_btn.pack(side="right", padx=8)
        close_btn.bind("<Button-1>", lambda e: self.root.destroy())

        # Battery info labels
        self.battery_label = tk.Label(
            self.root, text="Loading...", fg="#4ade80", bg="#1e1e1e",
            font=("Segoe UI", 12, "bold"), justify="left", anchor="w"
        )
        self.battery_label.pack(fill="x", padx=10, pady=(10, 4))

        self.time_label = tk.Label(
            self.root, text="", fg="#a1a1aa", bg="#1e1e1e",
            font=("Segoe UI", 9), justify="left", anchor="w"
        )
        self.time_label.pack(fill="x", padx=10, pady=(0, 8))

        tk.Frame(self.root, bg="#3f3f3f", height=1).pack(fill="x", padx=10)

        tk.Label(
            self.root, text="Top apps by CPU usage", fg="white", bg="#1e1e1e",
            font=("Segoe UI", 9, "bold"), anchor="w"
        ).pack(fill="x", padx=10, pady=(8, 2))

        self.apps_frame = tk.Frame(self.root, bg="#1e1e1e")
        self.apps_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.app_labels = []
        for _ in range(TOP_N):
            lbl = tk.Label(
                self.apps_frame, text="", fg="#e4e4e7", bg="#1e1e1e",
                font=("Consolas", 9), anchor="w", justify="left"
            )
            lbl.pack(fill="x")
            self.app_labels.append(lbl)

        # Prime psutil's CPU percent calculation (first call is always 0)
        for p in psutil.process_iter():
            try:
                p.cpu_percent(None)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        self.update_loop()

    # --- window dragging ---
    def start_move(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def do_move(self, event):
        x = self.root.winfo_x() + (event.x - self._drag_x)
        y = self.root.winfo_y() + (event.y - self._drag_y)
        self.root.geometry(f"+{x}+{y}")

    # --- data refresh ---
    def update_loop(self):
        self.update_battery()
        self.update_top_apps()
        self.root.after(REFRESH_MS, self.update_loop)

    def update_battery(self):
        battery = psutil.sensors_battery()
        if battery is None:
            self.battery_label.config(text="No battery detected")
            self.time_label.config(text="(desktop PC?)")
            return

        pct = round(battery.percent)
        plugged = battery.power_plugged

        color = "#4ade80" if pct > 40 else ("#facc15" if pct > 15 else "#f87171")
        status = "⚡ Charging" if plugged else "🔌 On battery"
        self.battery_label.config(text=f"{pct}%  —  {status}", fg=color)

        if not plugged and battery.secsleft not in (psutil.POWER_TIME_UNLIMITED, psutil.POWER_TIME_UNKNOWN):
            mins = battery.secsleft // 60
            h, m = divmod(mins, 60)
            self.time_label.config(text=f"~{h}h {m}m remaining")
        else:
            self.time_label.config(text="")

    def update_top_apps(self):
        procs = []
        for p in psutil.process_iter(["pid", "name"]):
            try:
                cpu = p.cpu_percent(None)
                if cpu > 0:
                    procs.append((p.info["name"], cpu))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        # Merge duplicate process names (e.g. multiple chrome.exe windows)
        merged = {}
        for name, cpu in procs:
            merged[name] = merged.get(name, 0) + cpu

        top = sorted(merged.items(), key=lambda x: x[1], reverse=True)[:TOP_N]

        for i, lbl in enumerate(self.app_labels):
            if i < len(top):
                name, cpu = top[i]
                short_name = (name[:18] + "…") if len(name) > 19 else name
                lbl.config(text=f"{short_name:<19} {cpu:5.1f}%")
            else:
                lbl.config(text="")


if __name__ == "__main__":
    root = tk.Tk()
    app = BatteryMonitor(root)
    root.mainloop()
