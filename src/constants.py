import sys
from pathlib import Path


# https://pyinstaller.org/en/stable/runtime-information.html
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    IS_RUN_FROM_SOURCE = False

    _INTERNAL = Path(sys._MEIPASS).absolute()

    ASSETS_DIRECTORY = _INTERNAL / "_assets"
    BIN_DIRECTORY = _INTERNAL.parent / "bin"
    CACHES_DIRECTORY = _INTERNAL.parent / "caches"
    DATABASE_DIRECTORY = _INTERNAL.parent / "database"
    LOCALES_DIRECTORY = _INTERNAL / "_locales"
    LOG_DIRECTORY = _INTERNAL.parent / "log"
    TMP_DIRECTORY = _INTERNAL.parent / "tmp"
    SETTINGS_FILE = _INTERNAL.parent / "settings.json"

    HEALTH_CHECK_BINARY = _INTERNAL.parent / ("health_check.exe" if sys.platform == "win32" else "health_check")
    UPDATE_BINARY = _INTERNAL.parent / ("update.exe" if sys.platform == "win32" else "update")

else:
    IS_RUN_FROM_SOURCE = True

    _PROJECT = Path(__file__).parent.parent.absolute()

    ASSETS_DIRECTORY = _PROJECT / "assets"
    BIN_DIRECTORY = _PROJECT / "bin"
    CACHES_DIRECTORY = _PROJECT / "caches"
    DATABASE_DIRECTORY = _PROJECT / "database"
    LOCALES_DIRECTORY = _PROJECT / "locales"
    LOG_DIRECTORY = _PROJECT / "log"
    TMP_DIRECTORY = _PROJECT / "tmp"
    SETTINGS_FILE = _PROJECT / "settings.json"












