import itertools
from datetime import datetime
from pathlib import Path

from src.constants import TMP_DIRECTORY
from src.core.basemodels import Album
from src.core.console import c_print, c_ask, with_track
from src.core.i18n import g_i18n
from src.core.settings import g_settings, save_g_settings
from src.core.storage import dump_albums_to_toml, load_albums_from_toml
from src.utils import read_clipboard
from src.workbench.scrape_metadata._require_album_db import _require_album_db
from src.workbench.scrape_metadata._patch_vgmdb_albums import _patch_vgmdb_albums
from src.scrapers import (VGMdbScraper, MusicBrainzScraper, DojinMusicInfoScraper, LastFMScraper,
                          QQMusicScraper, NeteaseCloudMusicScraper, AppleMusicScraper, VocaDBScraper,
                          SpotifyScraper, AmzazonMusicScraper)


OPERATION_TITLE = g_i18n.CLI_20260307_103500


def _scrape_vgmdb(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(VGMdbScraper.ROOT_URL)]
    if not urls:
        return []

    keywords = ["vgmdb.net", "cf_clearance"]
    c_print(g_i18n.CLI_20260811_083100.format("vgmdb.net"))
    curl = read_clipboard(keywords, block=True).replace("\\", "").replace("\n", " ")
    c_print(g_i18n.CLI_20260307_106988)

    scraper = VGMdbScraper(curl)

    a_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        if "/album/" in url:
            a_ids.append(url.split("/album/")[1].split("/")[0])
        elif "/product/" in url:
            product_id = url.split("/")[-1]
            a_ids.extend(scraper.get_album_ids_by_product_id(product_id))
        elif "/artist/" in url:
            artist_id = url.split("/")[-1]
            a_ids.extend(scraper.get_album_ids_by_artist_id(artist_id))
        elif "/search?" in url:
            a_ids.extend(scraper.get_album_ids_by_search_url(url))

    existing_a_ids = [link.split("/")[-1] for a in existing_albums for link in a.links if link.startswith(VGMdbScraper.ROOT_URL)]
    a_ids = list(set(a_ids) - set(existing_a_ids))

    if not a_ids:
        return []

    database = _require_album_db(VGMdbScraper.NAME)

    new_albums = []
    for a_id in with_track(a_ids, desc=f"scrape {scraper.NAME}"):
        if database:
            albums = database.select_albums(filter_source_id=a_id) or scraper.get_albums_by_album_id(a_id)
        else:
            albums = scraper.get_albums_by_album_id(a_id)
        new_albums.extend(albums)

    database and database.close()
    return new_albums


def _scrape_musicbrainz(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(MusicBrainzScraper.PAGE_ROOT_URL) or u.startswith(MusicBrainzScraper.BETA_PAGE_ROOT_URL)]
    if not urls:
        return []

    scraper = MusicBrainzScraper()

    r_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        if "/artist/" in url:
            r_ids.extend(scraper.get_release_ids_by_artist_id(url.split("/artist/")[1].split("/")[0]))
        elif "/release/" in url:
            r_ids.append(url.split("/release/")[1].split("/")[0])
        elif "/release-group/" in url:
            r_ids.extend(scraper.get_release_ids_by_release_group_id(url.split("/release-group/")[1].split("/")[0]))
        elif "/series/" in url:
            r_ids.extend(scraper.get_release_ids_by_series_id(url.split("/series/")[1].split("/")[0]))

    existing_r_ids = [link.split("/")[-1] for a in existing_albums for link in a.links if link.startswith(MusicBrainzScraper.PAGE_ROOT_URL)]
    r_ids = list(set(r_ids) - set(existing_r_ids))

    if not r_ids:
        return []

    database = _require_album_db(MusicBrainzScraper.NAME)

    new_albums = []
    for r_id in with_track(r_ids, desc=f"scrape {scraper.NAME}"):
        if database:
            albums = database.select_albums(filter_source_id=r_id) or scraper.get_album_by_release_id(r_id)
        else:
            albums = scraper.get_album_by_release_id(r_id)
        new_albums.extend(albums)

    database and database.close()
    return new_albums


def _scrape_dojinmusicinfo(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(DojinMusicInfoScraper.ROOT_URL)]
    if not urls:
        return []

    keywords = ["dojin-music.info", "cf_clearance"]
    c_print(g_i18n.CLI_20260811_083100.format("www.dojin-music.info"))
    curl = read_clipboard(keywords, block=True).replace("\\", "").replace("\n", " ")
    c_print(g_i18n.CLI_20260307_106988)

    scraper = DojinMusicInfoScraper(curl)

    cd_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        if "/cd/" in url:
            cd_ids.append(url.split("/cd/")[1].split("/")[0])
        elif "/circle/" in url:
            circle_id = url.split("/")[-1]
            cd_ids.extend(scraper.get_cd_ids_by_circle_id(circle_id))
        elif "/artist/" in url:
            artist_id = url.split("/")[-1]
            cd_ids.extend(scraper.get_cd_ids_by_artist_id(artist_id))

    existing_cd_ids = [link.split("/")[-1] for a in existing_albums for link in a.links if link.startswith(DojinMusicInfoScraper.ROOT_URL)]
    cd_ids = list(set(cd_ids) - set(existing_cd_ids))

    if not cd_ids:
        return []

    database = _require_album_db(DojinMusicInfoScraper.NAME)

    new_albums = []
    for cd_id in with_track(cd_ids, desc=f"scrape {scraper.NAME}"):
        if database:
            albums = database.select_albums(filter_source_id=cd_id) or [scraper.get_album_by_cd_id(cd_id)]
        else:
            albums = [scraper.get_album_by_cd_id(cd_id)]
        new_albums.extend(albums)

    database and database.close()
    return new_albums


def _scrape_lastfm(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(LastFMScraper.PAGE_ROOT_URL)]
    if not urls:
        return []

    if not g_settings.lastfm_api_key:
        g_settings.lastfm_api_key = c_ask("lastfm api key")
    save_g_settings()
    scraper = LastFMScraper(g_settings.lastfm_api_key)

    a_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        artist, album = (url.removeprefix(LastFMScraper.PAGE_ROOT_URL).strip("/").split("/") + [""])[:2]
        artist, album = artist.strip(), album.strip()
        if album:
            a_ids.append((artist, album))
        else:
            a_ids.extend((artist, n) for n in scraper.get_album_names_by_artist_name(artist))

    existing_a_ids = [tuple(link.split("/")[-2:]) for a in existing_albums for link in a.links if link.startswith(LastFMScraper.PAGE_ROOT_URL)]
    a_ids = list(set(a_ids) - set(existing_a_ids))

    if not a_ids:
        return []

    new_albums = []
    for a_id in with_track(a_ids, desc=f"scrape {scraper.NAME}"):
        new_albums.append(scraper.get_album_by_name(*a_id))

    return new_albums


def _scrape_neteasecloudmusic(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(NeteaseCloudMusicScraper.PAGE_ROOT_URL)]
    if not urls:
        return []

    scraper = NeteaseCloudMusicScraper()

    a_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        if "/#/album" in url:
            a_ids.append(url.split("?id=")[1].split("/")[0])
        elif "/#/artist" in url:
            artist_id = url.split("?id=")[1].split("/")[0]
            a_ids.extend(scraper.get_album_ids_by_artist_id(artist_id))

    existing_a_ids = [link.split("?id=")[1] for a in existing_albums for link in a.links if link.startswith(NeteaseCloudMusicScraper.PAGE_ROOT_URL)]
    a_ids = list(set(a_ids) - set(existing_a_ids))

    if not a_ids:
        return []

    new_albums = []
    for a_id in with_track(a_ids, desc=f"scrape {scraper.NAME}"):
        new_albums.append(scraper.get_album_by_album_id(a_id))

    return new_albums


def _scrape_applemusic(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(AppleMusicScraper.PAGE_ROOT_URL)]
    if not urls:
        return []

    token = g_settings.applemusic_developer_token or AppleMusicScraper.get_free_developer_token()
    scraper = AppleMusicScraper(token)

    a_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        storefront, x = url.removeprefix(AppleMusicScraper.PAGE_ROOT_URL).strip("/").split("/")[:2]
        if x == "album":
            a_ids.append(url.strip("/").split("/")[-1])
        elif x == "artist":
            artist_id = url.strip("/").split("/")[-1]
            a_ids.extend(scraper.get_album_ids_by_artist_id(storefront, artist_id))

    existing_a_ids = [link.split("/")[-1] for a in existing_albums for link in a.links if link.startswith(AppleMusicScraper.PAGE_ROOT_URL)]
    a_ids = list(set(a_ids) - set(existing_a_ids))

    if not a_ids:
        return []

    new_albums = []
    for batch in itertools.batched(with_track(a_ids, desc=f"scrape {scraper.NAME}"), n=10):
        new_albums.extend(scraper.get_albums_by_album_ids(storefront, batch).values())

    return new_albums


def _scrape_spotifymusic(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(SpotifyScraper.PAGE_ROOT_URL)]
    if not urls:
        return []

    token = g_settings.spotify_access_token or SpotifyScraper.get_free_access_token()
    scraper = SpotifyScraper(token)

    a_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        if "/album/" in url:
            a_ids.append(url.split("/album/")[1].split("/")[0])
        elif "/#/artist" in url:
            artist_id = url.split("/artist/")[1].split("/")[0]
            a_ids.extend(scraper.get_album_ids_by_artist_id(artist_id))

    existing_a_ids = [link.split("/")[-1] for a in existing_albums for link in a.links if link.startswith(SpotifyScraper.PAGE_ROOT_URL)]
    a_ids = list(set(a_ids) - set(existing_a_ids))

    if not a_ids:
        return []

    new_albums = []
    for a_id in with_track(a_ids, desc=f"scrape {scraper.NAME}"):
        new_albums.append(scraper.get_album_by_album_id(a_id))

    return new_albums


def _scrape_amazonmusic(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(AmzazonMusicScraper.PAGE_ROOT_URL)]
    if not urls:
        return []

    keywords = ["gql.music.amazon.com", "am-token", "session-token", "x-api-key"]
    c_print(g_i18n.CLI_20260811_083100.format("gql.music.amazon.com"))
    curl = read_clipboard(keywords, block=True).replace("\\", "").replace("\n", " ")
    c_print(g_i18n.CLI_20260307_106988)

    scraper = AmzazonMusicScraper(curl)

    a_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        if "/albums/" in url:
            a_ids.append(url.split("/albums/")[1].split("/")[0])
        elif "/artists/" in url:
            artist_id = url.split("/")[-1]
            a_ids.extend(scraper.get_album_ids_by_artist_id(artist_id))

    existing_cd_ids = [link.split("/")[-1] for a in existing_albums for link in a.links if link.startswith(AmzazonMusicScraper.PAGE_ROOT_URL)]
    a_ids = list(set(a_ids) - set(existing_cd_ids))

    if not a_ids:
        return []

    new_albums = []
    for a_id in with_track(a_ids, desc=f"scrape {scraper.NAME}"):
        new_albums.append(scraper.get_album_by_album_id(a_id))

    return new_albums


def _scrape_qqmusic(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(QQMusicScraper.PAGE_ROOT_URL)]
    if not urls:
        return []

    scraper = QQMusicScraper()

    a_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        if "/albumDetail/" in url:
            a_ids.append(url.split("/albumDetail/")[1].split("/")[0])
        elif "/singer/" in url:
            singer_id = url.split("/")[-1]
            a_ids.extend(scraper.get_album_ids_by_singer_mid(singer_id))

    existing_a_ids = [link.split("/")[-1] for a in existing_albums for link in a.links if link.startswith(QQMusicScraper.PAGE_ROOT_URL)]
    a_ids = list(set(a_ids) - set(existing_a_ids))

    if not a_ids:
        return []

    new_albums = []
    for a_id in with_track(a_ids, desc=f"scrape {scraper.NAME}"):
        new_albums.append(scraper.get_album_by_album_mid(a_id))

    return new_albums


def _scrape_vocadb(urls: list[str], existing_albums: list[Album]) -> list[Album]:
    urls = [u for u in urls if u.startswith(VocaDBScraper.PAGE_ROOT_URL)]
    if not urls:
        return []

    scraper = VocaDBScraper()

    a_ids = []
    for url in with_track(urls, desc=f"parse {scraper.NAME} url"):
        if "/Al/" in url:
            a_ids.append(url.split("/Al/")[1].split("/")[0])
        elif "/Ar/" in url:
            artist_id = url.split("/Ar/")[1].split("/")[0]
            a_ids.extend(scraper.get_album_ids_by_artist_id(artist_id))

    existing_a_ids = [link.split("/")[-1] for a in existing_albums for link in a.links if link.startswith(VocaDBScraper.PAGE_ROOT_URL)]
    a_ids = list(set(a_ids) - set(existing_a_ids))

    if not a_ids:
        return []

    new_albums = []
    for a_id in with_track(a_ids, desc=f"scrape {scraper.NAME}"):
        new_albums.extend(scraper.get_albums_by_album_id(a_id))

    return new_albums


def scrape_metadata():
    input_urls = c_ask(g_i18n.CLI_20260307_103501, return_type=str, markup=True)
    input_path = c_ask(g_i18n.CLI_20260307_103502, default=TMP_DIRECTORY, return_type=Path)

    if input_path.is_file():
        metadata_file = input_path
    else:
        input_path.mkdir(parents=True, exist_ok=True)
        metadata_file = input_path / f"scrape-{datetime.now().strftime("%Y%m%d-%H%M%S")}.toml"

    urls = list(map(str.strip, input_urls.split()))
    existing_albums = load_albums_from_toml(metadata_file) if metadata_file.is_file() else []

    scrape_funcs = [_scrape_vgmdb, _scrape_musicbrainz, _scrape_dojinmusicinfo, 
                    _scrape_lastfm, _scrape_qqmusic, _scrape_neteasecloudmusic, 
                    _scrape_applemusic, _scrape_vocadb, _scrape_spotifymusic, _scrape_amazonmusic]
    new_albums = list(itertools.chain.from_iterable(func(urls, existing_albums) for func in scrape_funcs))
    c_print(g_i18n.CLI_20260307_103504.format(len(new_albums)))

    from_vgmdbs = [a for a in new_albums if a.links[0].startswith(VGMdbScraper.ROOT_URL)]
    if from_vgmdbs and c_ask(g_i18n.CLI_20260307_103506.format(len(from_vgmdbs)), choices=["Y", "N"], default="Y") == "Y":
        _patch_vgmdb_albums(from_vgmdbs)

    dump_albums_to_toml(existing_albums + new_albums, metadata_file)
    c_print(g_i18n.CLI_20260307_103505.format(len(new_albums), metadata_file))

