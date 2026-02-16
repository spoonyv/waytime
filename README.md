# waytime

A simple screen blanking timeout slider for labwc on Raspberry Pi.

## Why this exists

Raspberry Pi OS with labwc manages screen blanking through swayidle, configured in `~/.config/labwc/autostart`. The default setup has two problems:

1. **There's no GUI to change it.** The only way to adjust the screen blanking timeout is to manually edit `~/.config/labwc/autostart` and restart swayidle — not something most users want to do.
2. **The default autostart ships with or somehow accumulated three identical swayidle lines**, spawning three competing instances of the same process for no reason.

waytime fixes both: it gives you a slider to pick a timeout (or disable blanking entirely), writes a single clean swayidle line back to autostart, and restarts the process so the change takes effect immediately.

## Install

```bash
sudo cp waytime.py /opt/waytime/waytime.py
sudo cp waytime.desktop /usr/share/applications/waytime.desktop
```

Or just run it directly from wherever you cloned it:

```
python3 waytime.py
```

Move the slider, click Apply. That's it.

## What it does on Apply

1. Removes all existing swayidle lines from `~/.config/labwc/autostart`
2. Writes a single swayidle line with the new timeout (or a commented-out line if "Never" is selected)
3. Kills any running swayidle processes and starts a fresh one with the new timeout
