#!/usr/bin/env python3
"""
diskly - Modern, Cross-Platform Disk Monitoring, Visualization & Analysis Tool.
Repository: https://github.com/onurertin/diskly
Author: Onur Ertin
"""

import sys
import os

# Ensure local package path is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from diskly.cli import main
from diskly.collector import get_disks, DiskCollector, DiskInfo
from diskly.terminal import render_terminal, watch_terminal
from diskly.plotter import render_gui_or_plot, plot_matplotlib


def get_detailed_drive_info_and_plot_subplots():
    """
    Compatibility wrapper.
    Collects disk drives and launches the visualizer.
    """
    disks = get_disks()
    print(render_terminal(disks))
    render_gui_or_plot(disks)


if __name__ == "__main__":
    sys.exit(main())
