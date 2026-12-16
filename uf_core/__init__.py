"""Shared LxveFlasher device management, flashing and serial control.
The library grew out of Headless Marauder."""

__version__ = "1.4.0"

from .controller import MarauderController
from .parsing import MarauderParser, AP, Station
from .capture import CaptureLogger, default_log_dir
from .device_detect import DeviceInfo, scan_ports, generate_manifest
from . import commands
from . import flasher
from . import updater
from . import device_detect
from . import plugins

# Every interface reads flasher.PROFILES, so register plugins before the first
# lookup. A malformed plugin must not prevent startup. The UI can retrieve
# errors through plugins.load_plugins_with_errors().
try:
    plugins.register_plugins(flasher.PROFILES)
except Exception:
    pass

__all__ = [
    "MarauderController", "MarauderParser", "AP", "Station",
    "CaptureLogger", "default_log_dir",
    "DeviceInfo", "scan_ports", "generate_manifest",
    "commands", "flasher", "updater", "device_detect", "plugins", "__version__",
]
