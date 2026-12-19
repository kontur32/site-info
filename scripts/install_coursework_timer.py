#!/usr/bin/env python3
"""Install the per-user systemd timer for coursework publication."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
UNIT_DIR = Path.home() / '.config/systemd/user'


def quote(value):
    return '"' + str(value).replace('\\', '\\\\').replace('"', '\\"').replace('%', '%%') + '"'


def main():
    python = ROOT / '.venv/bin/python'
    if not python.exists():
        raise SystemExit('Create .venv and install requirements first.')
    service = UNIT_DIR / 'coursework-publish.service'
    timer = UNIT_DIR / 'coursework-publish.timer'
    if service.exists() or timer.exists():
        raise SystemExit('Unit files already exist. Review them before reinstalling.')
    UNIT_DIR.mkdir(parents=True, exist_ok=True)
    service.write_text(f'''[Unit]
Description=Publish coursework title form links

[Service]
Type=oneshot
WorkingDirectory={quote(ROOT)}
ExecStart={quote(python)} {quote(ROOT / 'scripts/publish_coursework.py')} --publish
''', encoding='utf-8')
    timer.write_text('''[Unit]
Description=Check coursework publication every 15 minutes

[Timer]
OnBootSec=5min
OnUnitActiveSec=15min
Persistent=true

[Install]
WantedBy=timers.target
''', encoding='utf-8')
    subprocess.run(['systemctl', '--user', 'daemon-reload'], check=True)
    subprocess.run(['systemctl', '--user', 'enable', '--now', timer.name], check=True)


if __name__ == '__main__':
    main()
