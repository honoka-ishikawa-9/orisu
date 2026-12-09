from src.core.basemodel_similarity import date_str_to_int, extract_track_titles
from src.core.basemodels import Album
from src.core.console import c_print, with_track
from src.core.i18n import g_i18n
from src.workbench._common import interactively_match_albums
from src.workbench.scrape_metadata._require_album_db import _require_album_db
from src.scrapers import MusicBrainzScraper


def _patch_vgmdb_albums(albums: list[Album]) -> None:
    database = _require_album_db(MusicBrainzScraper.NAME)

    if not database:
        c_print(g_i18n.CLI_20260307_103444)
        return

    similars = []

    for a in with_track(albums, desc="search similar"):
        filter_params = [None, a.catalognumber, a.date, a.album, date_str_to_int(a.date), len(a.tracks), None, None]
        order_params = [a.catalognumber, a.album, extract_track_titles(a), None]
        #  when catalognumber is the same， track count can be different
        tmp = database.select_albums(*[p if int(b) else None for p, b in zip(filter_params, "01000000")], *order_params)
        tmp += database.select_albums(*[p if int(b) else None for p, b in zip(filter_params, "00100100")], *order_params) or \
            database.select_albums(*[p if int(b) else None for p, b in zip(filter_params, "00001100")], *order_params)
        similars.append(tmp)

    a2candidates = {a: cs for a, cs in zip(albums, similars)}
    matched = interactively_match_albums(a2candidates)

    for a1, j in matched.items():
        a2 = a2candidates[a1][j]
        for field in ["catalognumber", "date", "album"]:
            if not getattr(a1, field) and getattr(a2, field):
                setattr(a1, field, getattr(a2, field))
        if a2.tracks:
            a1.tracks = a2.tracks
        a1.links = a1.links + a2.links

    c_print(g_i18n.CLI_20260331_075205.format(len(matched), len(albums)))
    database.close()

