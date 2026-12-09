import json
from pathlib import Path
from typing import Optional

import requests

from src.constants import DATABASE_DIRECTORY, TMP_DIRECTORY
from src.core.console import c_print, c_ask
from src.core.i18n import g_i18n
from src.external import init_pgdata, pg_ctl_start, pg_drop_database, pg_restore_dump, \
    require_pg_ctl, pg_ctl_stop
from src.utils import download_file
from src.workbench.scrape_metadata.album_database import AlbumDatabase


ALBUM_DB_PGDATA = Path(DATABASE_DIRECTORY, "album_database")
ALBUM_DB_INFO_FILE = Path(ALBUM_DB_PGDATA, "album_database.json")
ALBUM_DB_PORT = 55434


def _require_album_db(dbname: str) -> Optional[AlbumDatabase]:
    local_info = json.loads(ALBUM_DB_INFO_FILE.read_text(encoding="utf-8")) if ALBUM_DB_INFO_FILE.is_file() else {}
    local_version = local_info.get(dbname, {}).get("version", "")

    if not local_version:
        if c_ask(g_i18n.CLI_20261209_091908.format(dbname), choices=["Y", "N"], default="N") != "Y":
            return None
        require_pg_ctl(ask_if_not_exist=True)

    try:
        latest_info = requests.get("https://github.com/honoka-ishikawa-9/orisu/releases/download/database-dump-release/info.json").json()
    except Exception:
        latest_info = {}

    latest_version = latest_info.get(dbname, {}).get("version", "")

    if local_version:
        require_pg_ctl(ask_if_not_exist=True)
        if not latest_version or local_version == latest_version:
            return AlbumDatabase(str(ALBUM_DB_PGDATA), ALBUM_DB_PORT, dbname)

        c_print(g_i18n.CLI_20261209_091905.format(dbname, local_version))
        c_print(g_i18n.CLI_20261209_091905.format(dbname, latest_version))
        if c_ask(g_i18n.CLI_20261209_091907, choices=["Y", "N"], default="N") != "Y":
            return AlbumDatabase(str(ALBUM_DB_PGDATA), ALBUM_DB_PORT, dbname)

    download_url = latest_info[dbname]["url"]
    downpath = Path(TMP_DIRECTORY, download_url.split("/")[-1]).absolute()

    c_print(g_i18n.CLI_20261209_091900.format(download_url, downpath))
    download_file(download_url, downpath)
    c_print(g_i18n.CLI_20261209_091901)

    init_pgdata(ALBUM_DB_PGDATA, port=ALBUM_DB_PORT)
    pg_ctl_start(ALBUM_DB_PGDATA)

    try:
        pg_drop_database(dbname, ALBUM_DB_PORT)
        local_info = json.loads(ALBUM_DB_INFO_FILE.read_text(encoding="utf-8")) if ALBUM_DB_INFO_FILE.is_file() else {}
        local_info.pop(dbname, None)
        ALBUM_DB_INFO_FILE.write_text(json.dumps(local_info), encoding="utf-8")
        c_print(g_i18n.CLI_20261209_091903.format(dbname))

        c_print(g_i18n.CLI_20261209_091902.format(dbname))
        pg_restore_dump(downpath, ALBUM_DB_PORT)
        downpath.unlink()
        local_info = json.loads(ALBUM_DB_INFO_FILE.read_text(encoding="utf-8"))
        local_info[dbname] = {"version": latest_version}
        ALBUM_DB_INFO_FILE.write_text(json.dumps(local_info), encoding="utf-8")
        c_print(g_i18n.CLI_20261209_091904.format(dbname, latest_version))

        return AlbumDatabase(str(ALBUM_DB_PGDATA), ALBUM_DB_PORT, dbname)
    except Exception:
        pg_ctl_stop(ALBUM_DB_PGDATA)
        raise


