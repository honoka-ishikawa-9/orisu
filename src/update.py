import os
import platform
import sys
from datetime import datetime
from pathlib import Path
from functools import cache
from threading import Thread
import subprocess

import requests

executable = Path(sys.argv[0]).resolve()

# if run as the main program
# change the current working directory and append path for import
if __name__ == "__main__":
    if executable.suffix == ".py":
        sys.path[0] = os.environ["PYTHONPATH"] = str(Path(__file__).parent.parent)
        os.chdir(Path(__file__).parent.parent)
    else:
        os.chdir(executable.parent)

from src.core.console import c_ask, c_print
from src.core.i18n import g_i18n
from src.core.settings import SETTINGS_FILE
from src.version import __version__
from src.utils import read_keyboard, download_file
from src.standalones.hardlink_copy import _hardlink_copy_dir
from src.external import require_7z, _extract_7z


@cache
def _get_latest_version() -> tuple[str, str]:
    try:
        resp = requests.get("https://github.com/honoka-ishikawa-9/orisu/releases/latest", allow_redirects=True, timeout=10)
    except Exception:
        return "", ""
    final_url = resp.url
    if not "/releases/tag/" in final_url:
        raise RuntimeError("Failed to redirect to latest release page.")
    tag_name = final_url.split("/releases/tag/")[1].split("/")[0]
    version = tag_name.lstrip("vV")
    # define in .github\workflows\main.yml
    platform_name = {"Windows": "Windows", "Linux": "Linux", "Darwin": "macOS"}.get(platform.system())
    asset_name = f"Orisu-{platform_name}-{version}.7z"
    download_url = f"https://github.com/honoka-ishikawa-9/orisu/releases/download/{tag_name}/{asset_name}"
    return version, download_url


def start_check_update_thread() -> None:
    """
    Start a daemon thread to check update.
    """
    # if run in code, no effect
    if executable.suffix == ".py":
        return

    def _job() -> None:
        latest_version, _ = _get_latest_version()
        if not latest_version or __version__ == latest_version:
            return
        update_exe = "update.exe" if sys.platform == "win32" else "update"
        subprocess.run([update_exe])

    t = Thread(target=_job, daemon=True)
    t.start()


def update() -> bool:
    """
    Return True if update successfully.
    """
    latest_version, _ = _get_latest_version()
    if not latest_version or __version__ == latest_version:
        c_print(g_i18n.CLI_20261201205309.format(__version__))
        return False

    c_print(g_i18n.CLI_20261201205300.format(__version__))
    c_print(g_i18n.CLI_20261201205301.format(latest_version))

    if c_ask(g_i18n.CLI_20261201205306, choices=["Y", "N"], default="N") != "Y":
        return False

    _, download_url = _get_latest_version()
    asset_file = Path("tmp", download_url.split("/")[-1]).absolute()
    c_print(g_i18n.CLI_20261201205307.format(download_url, asset_file))
    download_file(download_url, asset_file)
    c_print(g_i18n.CLI_20261201205356)

    dst_dir = executable.parent.parent / asset_file.stem
    if dst_dir.is_dir():
        dst_dir = dst_dir.with_name(dst_dir.name + datetime.now().strftime("%Y%m%d-%H%M%S"))
    require_7z(ask_if_not_exist=True)
    _extract_7z(asset_file, dst_dir)
    asset_file.unlink()
    c_print(g_i18n.CLI_20261201205308.format(dst_dir))

    c_print(g_i18n.CLI_20261201205303)
    for directory in ("caches", "database", "log", "tmp"):
        src_dir = executable.parent / directory
        if src_dir.is_dir():
            _hardlink_copy_dir(src_dir, dst_dir / directory)

    SETTINGS_FILE.is_file() and SETTINGS_FILE.hardlink_to(Path(dst_dir, "settings.json"))

    c_print(g_i18n.CLI_20261201205304.format(dst_dir, executable.parent))
    c_print(g_i18n.CLI_20261201205305)
    read_keyboard()
    return True


if __name__ == "__main__":

    # must in a terminal
    if not (sys.stdin is not None and sys.stdin.isatty()):
        raise RuntimeError("Must run in terminal.")

    update()

















