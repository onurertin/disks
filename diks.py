#!/usr/bin/env python3
"""
diks - Alias for diskly.
"""

import sys
import os

# Ensure local package path is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from diskly.cli import main
from diskly.collector import get_disks
from diskly.terminal import render_terminal
from diskly.plotter import render_gui_or_plot


def get_detailed_drive_info_and_plot_subplots():
    disks = get_disks()
    print(render_terminal(disks))
    render_gui_or_plot(disks)


if __name__ == "__main__":
    sys.exit(main())
