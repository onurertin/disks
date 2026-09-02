"""
Cross-platform Disk and I/O Information Collector for diskly.
Supports macOS, Windows, and Linux with standard library fallbacks and optional psutil/WMI enrichment.
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import time
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple


def format_bytes(num_bytes: float, precision: int = 2) -> str:
    """Format bytes into human-readable string (B, KB, MB, GB, TB, PB)."""
    if num_bytes < 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    val = float(num_bytes)
    unit_idx = 0
    while val >= 1024.0 and unit_idx < len(units) - 1:
        val /= 1024.0
        unit_idx += 1
    if unit_idx == 0:
        return f"{int(val)} {units[unit_idx]}"
    return f"{val:.{precision}f} {units[unit_idx]}"


@dataclass
class DiskInfo:
    """Data representation for a single disk or volume."""
    device: str
    mountpoint: str
    fstype: str = "Unknown"
    total_bytes: int = 0
    used_bytes: int = 0
    free_bytes: int = 0
    percent: float = 0.0
    model: str = "Generic Storage"
    media_type: str = "Unknown"  # SSD, NVMe, HDD, USB, Network, Virtual
    is_removable: bool = False
    is_system: bool = False
    read_bytes: int = 0
    write_bytes: int = 0
    read_count: int = 0
    write_count: int = 0
    read_rate_bps: float = 0.0
    write_rate_bps: float = 0.0

    @property
    def total_gb(self) -> float:
        return self.total_bytes / (1024 ** 3)

    @property
    def used_gb(self) -> float:
        return self.used_bytes / (1024 ** 3)

    @property
    def free_gb(self) -> float:
        return self.free_bytes / (1024 ** 3)

    @property
    def total_formatted(self) -> str:
        return format_bytes(self.total_bytes)

    @property
    def used_formatted(self) -> str:
        return format_bytes(self.used_bytes)

    @property
    def free_formatted(self) -> str:
        return format_bytes(self.free_bytes)

    @property
    def status_level(self) -> str:
        """Returns 'ok', 'warning', or 'critical'."""
        if self.percent >= 92.0:
            return "critical"
        elif self.percent >= 80.0:
            return "warning"
        return "ok"

    def to_dict(self) -> dict:
        d = asdict(self)
        d["total_gb"] = round(self.total_gb, 2)
        d["used_gb"] = round(self.used_gb, 2)
        d["free_gb"] = round(self.free_gb, 2)
        d["total_formatted"] = self.total_formatted
        d["used_formatted"] = self.used_formatted
        d["free_formatted"] = self.free_formatted
        d["status_level"] = self.status_level
        return d


class DiskCollector:
    """Collects disk information cross-platform."""

    def __init__(self, include_all: bool = False):
        self.include_all = include_all
        self.system = platform.system()
        self._prev_io_time: float = 0.0
        self._prev_io_data: Dict[str, Tuple[int, int]] = {}

    def collect(self) -> List[DiskInfo]:
        """Collect and return all active disk partitions."""
        disks: List[DiskInfo] = []
        try:
            if self.system == "Windows":
                disks = self._collect_windows()
            elif self.system == "Darwin":
                disks = self._collect_macos()
            else:
                disks = self._collect_linux()
        except Exception:
            # General fallback using psutil or os.statvfs
            disks = self._collect_generic()

        if not disks:
            disks = self._collect_generic()

        # Deduplicate and sort by mountpoint
        seen = set()
        deduped: List[DiskInfo] = []
        for d in disks:
            key = (d.device, d.mountpoint)
            if key not in seen:
                seen.add(key)
                deduped.append(d)

        # Update IO Rates if possible
        self._update_io_rates(deduped)

        return sorted(deduped, key=lambda x: (not x.is_system, x.mountpoint))

    def _collect_macos(self) -> List[DiskInfo]:
        disks: List[DiskInfo] = []
        storage_map = self._get_macos_storage_hardware_info()

        # Use df -k or psutil to find mountpoints
        mountpoints = []
        try:
            out = subprocess.check_output(["df", "-k"], text=True, stderr=subprocess.DEVNULL)
            for line in out.strip().split("\n")[1:]:
                parts = line.split()
                if len(parts) >= 9:
                    device = parts[0]
                    # Mountpoint is from part 8 onwards
                    mount = " ".join(parts[8:])
                    if device.startswith("/dev/"):
                        mountpoints.append((device, mount))
        except Exception:
            pass

        if not mountpoints and os.path.exists("/"):
            mountpoints = [("/dev/disk1s1", "/")]

        ignored_fs = {"devfs", "autofs", "nullfs", "synthfs", "procfs"}
        for device, mount in mountpoints:
            if not self.include_all:
                if mount.startswith("/System/Volumes/Preboot") or \
                   mount.startswith("/System/Volumes/Update") or \
                   mount.startswith("/System/Volumes/xarts") or \
                   mount.startswith("/System/Volumes/iSCPreboot") or \
                   mount.startswith("/System/Volumes/Hardware") or \
                   mount.startswith("/System/Volumes/VM"):
                    continue

            try:
                st = os.statvfs(mount)
                total = st.f_blocks * st.f_frsize
                free = st.f_bavail * st.f_frsize
                used = total - (st.f_bfree * st.f_frsize)
                if total <= 0 or (total < 100 * 1024 * 1024 and not self.include_all):
                    continue

                pct = (used / total * 100.0) if total > 0 else 0.0
                model, media_type, fstype = storage_map.get(
                    device,
                    ("Apple Internal Storage", "NVMe/SSD", "APFS")
                )

                is_system = (mount == "/" or mount == "/System/Volumes/Data")
                is_removable = mount.startswith("/Volumes/") and not is_system

                disks.append(DiskInfo(
                    device=device,
                    mountpoint=mount,
                    fstype=fstype,
                    total_bytes=total,
                    used_bytes=used,
                    free_bytes=free,
                    percent=round(pct, 1),
                    model=model,
                    media_type=media_type,
                    is_removable=is_removable,
                    is_system=is_system,
                ))
            except Exception:
                continue

        return disks

    def _get_macos_storage_hardware_info(self) -> Dict[str, Tuple[str, str, str]]:
        mapping: Dict[str, Tuple[str, str, str]] = {}
        try:
            # Fast query for APFS and Storage details via diskutil
            out = subprocess.check_output(
                ["diskutil", "list", "-plist"],
                text=False,
                stderr=subprocess.DEVNULL,
                timeout=3
            )
            import plistlib
            plist_data = plistlib.loads(out)
            for disk in plist_data.get("AllDisksAndPartitions", []):
                bsd_name = "/dev/" + disk.get("DeviceIdentifier", "")
                vol_name = disk.get("VolumeName", "macOS Volume")
                mapping[bsd_name] = (vol_name or "Apple Storage", "SSD", disk.get("Content", "APFS"))
                for part in disk.get("Partitions", []):
                    part_dev = "/dev/" + part.get("DeviceIdentifier", "")
                    part_name = part.get("VolumeName") or part.get("VolumeUUID", "Disk Volume")
                    mapping[part_dev] = (part_name, "SSD", part.get("Content", "APFS"))
        except Exception:
            pass

        # Try system_profiler for NVMe / SATA model names if available
        try:
            out = subprocess.check_output(
                ["system_profiler", "SPStorageDataType", "-json"],
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=3
            )
            data = json.loads(out)
            for item in data.get("SPStorageDataType", []):
                bsd = item.get("bsd_name", "")
                if bsd:
                    dev_path = "/dev/" + bsd if not bsd.startswith("/dev/") else bsd
                    model = item.get("physical_drive", {}).get("device_name") or item.get("_name", "Apple SSD")
                    media = item.get("physical_drive", {}).get("medium_type") or "SSD"
                    fstype = item.get("file_system", "APFS")
                    mapping[dev_path] = (model, media, fstype)
        except Exception:
            pass

        return mapping

    def _collect_windows(self) -> List[DiskInfo]:
        disks: List[DiskInfo] = []
        wmi_disks = self._get_windows_wmi_info()

        import ctypes
        from ctypes import wintypes

        # Get logical drive strings
        bitmask = ctypes.windll.kernel32.GetLogicalDrives()
        for i in range(26):
            if bitmask & (1 << i):
                drive_letter = f"{chr(65 + i)}:\\"
                device_id = f"{chr(65 + i)}:"
                drive_type = ctypes.windll.kernel32.GetDriveTypeW(drive_letter)
                # DRIVE_FIXED = 3, DRIVE_REMOVABLE = 2, DRIVE_REMOTE = 4, DRIVE_CDROM = 5, DRIVE_RAMDISK = 6
                if drive_type in (2, 3, 4):
                    free_bytes_available = ctypes.c_ulonglong(0)
                    total_number_of_bytes = ctypes.c_ulonglong(0)
                    total_number_of_free_bytes = ctypes.c_ulonglong(0)

                    success = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                        ctypes.c_wchar_p(drive_letter),
                        ctypes.byref(free_bytes_available),
                        ctypes.byref(total_number_of_bytes),
                        ctypes.byref(total_number_of_free_bytes)
                    )

                    if success and total_number_of_bytes.value > 0:
                        total = total_number_of_bytes.value
                        free = total_number_of_free_bytes.value
                        used = total - free
                        pct = (used / total * 100.0) if total > 0 else 0.0

                        # Volume Name and Filesystem
                        vol_name_buf = ctypes.create_unicode_buffer(261)
                        fs_name_buf = ctypes.create_unicode_buffer(261)
                        ctypes.windll.kernel32.GetVolumeInformationW(
                            ctypes.c_wchar_p(drive_letter),
                            vol_name_buf, 260,
                            None, None, None,
                            fs_name_buf, 260
                        )
                        fstype = fs_name_buf.value or "NTFS"
                        model, media_type = wmi_disks.get(device_id, (f"Local Disk ({drive_letter})", "Fixed Drive"))

                        disks.append(DiskInfo(
                            device=device_id,
                            mountpoint=drive_letter,
                            fstype=fstype,
                            total_bytes=total,
                            used_bytes=used,
                            free_bytes=free,
                            percent=round(pct, 1),
                            model=model,
                            media_type=media_type,
                            is_removable=(drive_type == 2),
                            is_system=(drive_letter.upper().startswith("C:")),
                        ))
        return disks

    def _get_windows_wmi_info(self) -> Dict[str, Tuple[str, str]]:
        mapping: Dict[str, Tuple[str, str]] = {}
        try:
            import wmi
            c = wmi.WMI()
            logical_to_partition = {}
            for map_item in c.Win32_LogicalDiskToPartition():
                logical = map_item.Dependent.DeviceID
                partition = map_item.Antecedent.DeviceID
                logical_to_partition[logical] = partition

            partition_to_physical = {}
            for map_item in c.Win32_DiskDriveToDiskPartition():
                partition = map_item.Dependent.DeviceID
                physical = map_item.Antecedent.DeviceID
                partition_to_physical[partition] = physical

            physical_disks = {d.DeviceID: d for d in c.Win32_DiskDrive()}
            for logical, partition in logical_to_partition.items():
                physical = partition_to_physical.get(partition)
                if physical and physical in physical_disks:
                    disk_obj = physical_disks[physical]
                    model = disk_obj.Model.strip() if disk_obj.Model else "Standard Disk"
                    media = disk_obj.MediaType or "SSD/HDD"
                    mapping[logical] = (model, media)
        except Exception:
            # Fallback to PowerShell query
            try:
                cmd = "Get-CimInstance Win32_DiskDrive | Select-Object DeviceID,Model,MediaType | ConvertTo-Json"
                out = subprocess.check_output(["powershell", "-NoProfile", "-Command", cmd], text=True, stderr=subprocess.DEVNULL, timeout=4)
                data = json.loads(out)
                if isinstance(data, dict):
                    data = [data]
                for item in data:
                    model = item.get("Model", "Physical Disk")
                    media = item.get("MediaType", "Fixed Storage")
                    mapping["C:"] = (model, media)
            except Exception:
                pass
        return mapping

    def _collect_linux(self) -> List[DiskInfo]:
        disks: List[DiskInfo] = []
        lsblk_map = self._get_linux_lsblk_info()

        mountpoints = []
        try:
            with open("/proc/mounts", "r") as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 3:
                        dev, mount, fstype = parts[0], parts[1], parts[2]
                        if dev.startswith("/dev/"):
                            mountpoints.append((dev, mount, fstype))
        except Exception:
            pass

        if not mountpoints:
            mountpoints = [("/dev/sda1", "/", "ext4")]

        ignored_fs = {"tmpfs", "devtmpfs", "squashfs", "iso9660", "overlay", "ramfs"}
        for dev, mount, fstype in mountpoints:
            if fstype in ignored_fs and not self.include_all:
                continue
            if mount.startswith("/snap") or mount.startswith("/boot/efi") and not self.include_all:
                continue

            try:
                st = os.statvfs(mount)
                total = st.f_blocks * st.f_frsize
                free = st.f_bavail * st.f_frsize
                used = total - (st.f_bfree * st.f_frsize)
                if total <= 0 or (total < 100 * 1024 * 1024 and not self.include_all):
                    continue

                pct = (used / total * 100.0) if total > 0 else 0.0
                model, media_type = lsblk_map.get(dev, ("Linux Storage", "SSD/HDD"))

                disks.append(DiskInfo(
                    device=dev,
                    mountpoint=mount,
                    fstype=fstype,
                    total_bytes=total,
                    used_bytes=used,
                    free_bytes=free,
                    percent=round(pct, 1),
                    model=model,
                    media_type=media_type,
                    is_removable=mount.startswith("/media") or mount.startswith("/mnt"),
                    is_system=(mount == "/"),
                ))
            except Exception:
                continue

        return disks

    def _get_linux_lsblk_info(self) -> Dict[str, Tuple[str, str]]:
        mapping: Dict[str, Tuple[str, str]] = {}
        try:
            out = subprocess.check_output(
                ["lsblk", "-J", "-o", "NAME,MODEL,ROTA,TRAN,MOUNTPOINT"],
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=3
            )
            data = json.loads(out)
            for dev in data.get("blockdevices", []):
                name = "/dev/" + dev.get("name", "")
                model = dev.get("model") or "Generic Drive"
                is_rotational = dev.get("rota") == "1" or dev.get("rota") is True
                tran = dev.get("tran", "")
                media = "HDD" if is_rotational else ("NVMe" if "nvme" in tran.lower() else "SSD")
                mapping[name] = (model.strip(), media)
                for child in dev.get("children", []):
                    cname = "/dev/" + child.get("name", "")
                    mapping[cname] = (model.strip(), media)
        except Exception:
            pass
        return mapping

    def _collect_generic(self) -> List[DiskInfo]:
        """Fallback when native collectors encounter issues."""
        disks: List[DiskInfo] = []
        try:
            import psutil
            for part in psutil.disk_partitions(all=self.include_all):
                try:
                    usage = psutil.disk_usage(part.mountpoint)
                    pct = usage.percent
                    disks.append(DiskInfo(
                        device=part.device,
                        mountpoint=part.mountpoint,
                        fstype=part.fstype or "Generic",
                        total_bytes=usage.total,
                        used_bytes=usage.used,
                        free_bytes=usage.free,
                        percent=pct,
                        model="Generic Storage Device",
                        media_type="Fixed Disk",
                        is_system=(part.mountpoint in ("/", "C:\\")),
                    ))
                except (PermissionError, OSError):
                    continue
        except ImportError:
            # Minimal statvfs fallback for current directory / root
            root_path = "C:\\" if self.system == "Windows" else "/"
            try:
                st = os.statvfs(root_path)
                total = st.f_blocks * st.f_frsize
                free = st.f_bavail * st.f_frsize
                used = total - (st.f_bfree * st.f_frsize)
                disks.append(DiskInfo(
                    device="Default",
                    mountpoint=root_path,
                    fstype="Standard",
                    total_bytes=total,
                    used_bytes=used,
                    free_bytes=free,
                    percent=round(used / total * 100.0, 1) if total > 0 else 0.0,
                    model="System Storage",
                    media_type="SSD",
                    is_system=True,
                ))
            except Exception:
                pass
        return disks

    def _update_io_rates(self, disks: List[DiskInfo]) -> None:
        """Query IO counters via psutil if available to compute real-time I/O transfer rates."""
        try:
            import psutil
            io_counters = psutil.disk_io_counters(perdisk=True)
            curr_time = time.time()
            time_diff = curr_time - self._prev_io_time if self._prev_io_time > 0 else 0

            for disk in disks:
                dev_name = os.path.basename(disk.device)
                if dev_name in io_counters:
                    io = io_counters[dev_name]
                    disk.read_bytes = io.read_bytes
                    disk.write_bytes = io.write_bytes
                    disk.read_count = io.read_count
                    disk.write_count = io.write_count

                    if time_diff > 0 and disk.device in self._prev_io_data:
                        prev_r, prev_w = self._prev_io_data[disk.device]
                        disk.read_rate_bps = max(0.0, (io.read_bytes - prev_r) / time_diff)
                        disk.write_rate_bps = max(0.0, (io.write_bytes - prev_w) / time_diff)

                    self._prev_io_data[disk.device] = (io.read_bytes, io.write_bytes)

            self._prev_io_time = curr_time
        except Exception:
            pass


def get_disks(include_all: bool = False) -> List[DiskInfo]:
    """Convenience function to collect all disks."""
    collector = DiskCollector(include_all=include_all)
    return collector.collect()
