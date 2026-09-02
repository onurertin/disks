"""
diskly - Modern, Cross-Platform Disk Monitoring, Visualization & Analysis Tool.
"""

__version__ = "2.0.0"
__author__ = "Onur Ertin"
__license__ = "MIT"

from .collector import DiskInfo, DiskCollector, get_disks
from .terminal import render_terminal, watch_terminal
from .cli import main

__all__ = [
    "DiskInfo",
    "DiskCollector",
    "get_disks",
    "render_terminal",
    "watch_terminal",
    "main",
]
