"""
Unit tests for the diskly package.
"""

import json
import os
import tempfile
import unittest

from diskly.collector import DiskInfo, DiskCollector, format_bytes, get_disks
from diskly.terminal import render_terminal, make_bar
from diskly.html_report import generate_html_report
from diskly.cli import parse_args
from diskly.web_gui import find_free_port, get_web_dashboard_html


class TestDiskCollector(unittest.TestCase):
    def test_format_bytes(self):
        self.assertEqual(format_bytes(0), "0 B")
        self.assertEqual(format_bytes(1024), "1.00 KB")
        self.assertEqual(format_bytes(1024 ** 2), "1.00 MB")
        self.assertEqual(format_bytes(1024 ** 3 * 2.5), "2.50 GB")
        self.assertEqual(format_bytes(1024 ** 4 * 1.2), "1.20 TB")

    def test_disk_info_properties(self):
        disk = DiskInfo(
            device="/dev/disk1s1",
            mountpoint="/",
            fstype="APFS",
            total_bytes=100 * (1024 ** 3),
            used_bytes=40 * (1024 ** 3),
            free_bytes=60 * (1024 ** 3),
            percent=40.0,
            model="Apple SSD",
            media_type="NVMe"
        )
        self.assertAlmostEqual(disk.total_gb, 100.0)
        self.assertAlmostEqual(disk.used_gb, 40.0)
        self.assertAlmostEqual(disk.free_gb, 60.0)
        self.assertEqual(disk.status_level, "ok")

        d_dict = disk.to_dict()
        self.assertEqual(d_dict["device"], "/dev/disk1s1")
        self.assertEqual(d_dict["percent"], 40.0)

    def test_disk_status_levels(self):
        d_ok = DiskInfo("dev", "/", percent=50.0)
        d_warn = DiskInfo("dev", "/", percent=82.0)
        d_crit = DiskInfo("dev", "/", percent=95.0)

        self.assertEqual(d_ok.status_level, "ok")
        self.assertEqual(d_warn.status_level, "warning")
        self.assertEqual(d_crit.status_level, "critical")

    def test_live_collect(self):
        disks = get_disks()
        self.assertIsInstance(disks, list)
        self.assertGreater(len(disks), 0)
        for d in disks:
            self.assertIsInstance(d, DiskInfo)
            self.assertGreater(d.total_bytes, 0)
            self.assertTrue(d.mountpoint)


class TestTerminalRendering(unittest.TestCase):
    def test_make_bar(self):
        bar_low = make_bar(25.0)
        bar_mid = make_bar(80.0)
        bar_high = make_bar(95.0)
        self.assertIn("25.0%", bar_low)
        self.assertIn("80.0%", bar_mid)
        self.assertIn("95.0%", bar_high)

    def test_render_terminal(self):
        sample_disks = [
            DiskInfo(
                device="C:",
                mountpoint="C:\\",
                fstype="NTFS",
                total_bytes=500 * (1024 ** 3),
                used_bytes=250 * (1024 ** 3),
                free_bytes=250 * (1024 ** 3),
                percent=50.0,
                model="Samsung 980 PRO",
                media_type="NVMe"
            )
        ]
        out = render_terminal(sample_disks)
        self.assertIn("DISKLY v2.0", out)
        self.assertIn("GENEL DEPOLAMA ÖZETİ", out)
        self.assertIn("Samsung 980 PRO", out)
        self.assertIn("NTFS", out)


class TestHTMLReport(unittest.TestCase):
    def test_generate_html_report(self):
        sample_disks = [
            DiskInfo(
                device="/dev/sda1",
                mountpoint="/",
                fstype="ext4",
                total_bytes=1000 * (1024 ** 3),
                used_bytes=300 * (1024 ** 3),
                free_bytes=700 * (1024 ** 3),
                percent=30.0,
                model="Kingston NV2",
                media_type="NVMe"
            )
        ]
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            generate_html_report(sample_disks, tmp_path)
            self.assertTrue(os.path.exists(tmp_path))
            with open(tmp_path, "r", encoding="utf-8") as f:
                content = f.read()
            self.assertIn("DISKLY Depolama Monitörü", content)
            self.assertIn("Kingston NV2", content)
            self.assertIn("30.0%", content)
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)


class TestWebGUI(unittest.TestCase):
    def test_find_free_port(self):
        port = find_free_port(55000)
        self.assertIsInstance(port, int)
        self.assertGreaterEqual(port, 55000)

    def test_get_web_dashboard_html(self):
        html_content = get_web_dashboard_html()
        self.assertIn("DISKLY Canlı Depolama Monitörü", html_content)
        self.assertIn("/api/disks", html_content)


class TestCLIArgs(unittest.TestCase):
    def test_parse_args(self):
        args = parse_args(["--json"])
        self.assertTrue(args.json)

        args = parse_args(["--gui", "--port", "54322"])
        self.assertTrue(args.gui)
        self.assertEqual(args.port, 54322)

        args = parse_args(["--watch", "-i", "3.5"])
        self.assertTrue(args.watch)
        self.assertEqual(args.interval, 3.5)

        args = parse_args(["--export", "my_report.html"])
        self.assertEqual(args.export_html, "my_report.html")


if __name__ == "__main__":
    unittest.main()
