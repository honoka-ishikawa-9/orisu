import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from functools import cache
from pathlib import Path
from threading import Thread

import requests

# append path for import
if __name__ == "__main__" and Path(sys.argv[0]).suffix.lower() == ".py":
    sys.path[0] = str(Path(__file__).parent.parent)

from src.console import c_ask, c_print, c_ask_confirm
from src.infra.i18n import g_i18n, set_g_i18n
from src.infra.settings import g_settings
from src.constants import SETTINGS_FILE, CACHES_DIRECTORY, LOG_DIRECTORY, \
    DATABASE_DIRECTORY, TMP_DIRECTORY, IS_RUN_FROM_SOURCE
from src.version import __version__
from src.utils import read_keyboard, download_file
from src.external import require_7z, _extract_7z


@cache
def _get_latest_version() -> tuple[str, str]:
    try:
        resp = requests.get("https://github.com/honoka-ishikawa-9/orisu/releases/latest", 
                            allow_redirects=True, timeout=10)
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
    if IS_RUN_FROM_SOURCE:
        return

    def _job() -> None:
        latest_version, _ = _get_latest_version()
        if not latest_version or __version__ == latest_version:
            return
        from src.constants import UPDATE_BINARY
        subprocess.run([str(UPDATE_BINARY)])

    t = Thread(target=_job, daemon=True)
    t.start()


def update() -> bool:
    """
    Return True if update successfully.
    """
    latest_version, _ = _get_latest_version()
    if not latest_version or __version__ == latest_version:
        c_print(g_i18n.CLI_20261201205309.format(__version__))
        c_print(g_i18n.CLI_20261201205305)
        read_keyboard()
        return False

    c_print(g_i18n.CLI_20261201205300.format(__version__))
    c_print(g_i18n.CLI_20261201205301.format(latest_version))

    if not c_ask_confirm(g_i18n.CLI_20261201205306, default=False):
        return False

    _, download_url = _get_latest_version()
    downpath = Path(TMP_DIRECTORY, download_url.split("/")[-1]).absolute()
    c_print(g_i18n.CLI_20261201205307.format(download_url, downpath))
    download_file(download_url, downpath)
    c_print(g_i18n.CLI_20261201205356)

    if IS_RUN_FROM_SOURCE:
        from src.constants import _PROJECT
        now_dir = _PROJECT
    else:
        from src.constants import _INTERNAL
        now_dir = _INTERNAL.parent

    new_dir = now_dir.parent / downpath.stem

    if new_dir.is_dir():
        new_dir = new_dir.with_name(new_dir.name + datetime.now().strftime("%Y%m%d-%H%M%S"))

    require_7z(ask_if_not_exist=True)
    _extract_7z(downpath, new_dir)
    downpath.unlink()
    c_print(g_i18n.CLI_20261201205308.format(new_dir))

    c_print(g_i18n.CLI_20261201205303)
    for d in (CACHES_DIRECTORY, DATABASE_DIRECTORY, TMP_DIRECTORY, LOG_DIRECTORY):
        if d.is_dir():
            shutil.copytree(d, new_dir / d.name, copy_function=os.link)

    SETTINGS_FILE.is_file() and Path(new_dir, SETTINGS_FILE.name).hardlink_to(SETTINGS_FILE)

    c_print(g_i18n.CLI_20261201205304.format(new_dir, now_dir))
    c_print(g_i18n.CLI_20261201205305)
    read_keyboard()
    return True


if __name__ == "__main__":
    set_g_i18n(g_settings.language)

    # must in a terminal
    if not (sys.stdin is not None and sys.stdin.isatty()):
        raise RuntimeError("Must run in terminal.")

    update()

















