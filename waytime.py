#!/usr/bin/env python3
"""waytime - Screen blanking timeout slider."""

import os
import re
import subprocess
import tkinter as tk
from tkinter import ttk

AUTOSTART = os.path.expanduser("~/.config/labwc/autostart")
SWAYIDLE_RE = re.compile(r"^(#?\s*)?swayidle\b.*timeout\s+(\d+).*$")
SWAYIDLE_TEMPLATE = "swayidle -w timeout {sec} 'wlopm --off \\*' resume 'wlopm --on \\*' &\n"


def read_timeout():
    """Read current timeout (seconds) from autostart. Returns seconds or None if disabled."""
    try:
        with open(AUTOSTART) as f:
            for line in f:
                m = SWAYIDLE_RE.match(line.strip())
                if m:
                    commented = m.group(1) and "#" in m.group(1)
                    if not commented:
                        return int(m.group(2))
    except FileNotFoundError:
        pass
    return None


def save_and_restart(seconds):
    """Rewrite autostart with new timeout and restart swayidle."""
    # Read existing lines, dropping all swayidle lines
    lines = []
    try:
        with open(AUTOSTART) as f:
            for line in f:
                if not SWAYIDLE_RE.match(line.strip()):
                    lines.append(line)
    except FileNotFoundError:
        pass

    # Add single swayidle line (commented if disabled)
    if seconds is None:
        lines.append("# " + SWAYIDLE_TEMPLATE.format(sec=600))
    else:
        lines.append(SWAYIDLE_TEMPLATE.format(sec=seconds))

    with open(AUTOSTART, "w") as f:
        f.writelines(lines)

    # Restart swayidle
    subprocess.run(["pkill", "-x", "swayidle"], stderr=subprocess.DEVNULL)
    if seconds is not None:
        subprocess.Popen(
            ["swayidle", "-w", "timeout", str(seconds),
             "wlopm --off \\*", "resume", "wlopm --on \\*"],
            start_new_session=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )


def main():
    current = read_timeout()

    root = tk.Tk()
    root.title("Screen Blanking Timeout")
    root.resizable(False, False)

    frame = ttk.Frame(root, padding=20)
    frame.grid()

    minutes_var = tk.IntVar(value=current // 60 if current else 10)
    never_var = tk.BooleanVar(value=current is None)

    label = ttk.Label(frame, text="", font=("sans-serif", 14))
    label.grid(row=0, column=0, columnspan=2, pady=(0, 10))

    def update_label(*_):
        if never_var.get():
            label.config(text="Screen blanking: Never")
            slider.state(["disabled"])
        else:
            label.config(text=f"Screen blanking: {minutes_var.get()} min")
            slider.state(["!disabled"])

    slider = ttk.Scale(frame, from_=1, to=60, variable=minutes_var,
                       orient="horizontal", length=300, command=update_label)
    slider.grid(row=1, column=0, columnspan=2, pady=(0, 10))

    never_cb = ttk.Checkbutton(frame, text="Never blank", variable=never_var,
                               command=update_label)
    never_cb.grid(row=2, column=0, columnspan=2, pady=(0, 15))

    def on_apply():
        if never_var.get():
            save_and_restart(None)
        else:
            save_and_restart(minutes_var.get() * 60)
        root.destroy()

    ttk.Button(frame, text="Apply", command=on_apply).grid(row=3, column=0, sticky="e", padx=5)
    ttk.Button(frame, text="Cancel", command=root.destroy).grid(row=3, column=1, sticky="w", padx=5)

    update_label()
    root.mainloop()


if __name__ == "__main__":
    main()
