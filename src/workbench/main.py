import sys
import traceback
from pathlib import Path

# append path for import
if __name__ == "__main__" and Path(sys.argv[0]).suffix.lower() == ".py":
    sys.path[0] = str(Path(__file__).parent.parent.parent)

from src.constants import IS_RUN_FROM_SOURCE
from src.console import c_ask, c_print, console, UserInputInterrupt
from src.infra.logger import set_logger, logger
from src.infra.settings import g_settings
from src.infra.i18n import set_g_i18n, g_i18n
from src.update import start_check_update_thread
from src.external import is_pgdata_inited, pg_ctl_stop
from src.workbench.scrape_metadata._require_album_db import ALBUM_DB_PGDATA
from src.workbench.scrape_metadata.scrape_metadata import scrape_metadata
from src.workbench.merge_albums import merge_albums
from src.workbench.shelve_audios import shelve_audios
from src.workbench.export_favourites import export_favourites
from src.workbench.archive_albums import archive_albums


if __name__ == "__main__":
    set_logger("workbench", g_settings.log_level)
    set_g_i18n(g_settings.language)

    # must in a terminal
    if not (sys.stdin is not None and sys.stdin.isatty()):
        raise RuntimeError("Must run in terminal.")

    if not IS_RUN_FROM_SOURCE:
        start_check_update_thread()

    title2operation = {}
    title2operation[g_i18n.CLI_20260307_103500] = scrape_metadata
    title2operation[g_i18n.CLI_20260409_140000] = merge_albums
    title2operation[g_i18n.CLI_20251204_190036] = shelve_audios
    title2operation[g_i18n.CLI_20251204_194420] = export_favourites
    title2operation[g_i18n.CLI_20251221_202001] = archive_albums

    titles, operations = list(title2operation.keys()), list(title2operation.values())

    while True:
        prompt = "\n".join(f"{str(i+1).rjust(len(str(len(titles))))}. {m}" for i, m in enumerate(titles))
        try:
            number = c_ask(prompt, choices=range(1, len(titles)+1), return_type=int)
        except UserInputInterrupt:
            break
        number -= 1

        try:
            if number in (0, 1, 2):
                console.record = True
            console.rule(f"{titles[number]} Start")
            func = operations[number]
            func()
            if console.record == True:
                console.export_text(clear=True)
                console.record = False
        except UserInputInterrupt:
            continue
        except Exception as e:
            c_print(traceback.format_exc())
            logger.error("", exc_info=1)
            break
        finally:
            console.rule(f"{titles[number]} End")

    # in case that scrape_metadata raise exception
    is_pgdata_inited(ALBUM_DB_PGDATA) and pg_ctl_stop(ALBUM_DB_PGDATA)


