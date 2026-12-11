"""
Global Settings Module.
"""

import json
import logging
import os
import shutil
import sys

from attrs import define, field, validators, fields
from cattrs import Converter

from src.constants import BIN_DIRECTORY, SETTINGS_FILE

_LOG_LEVELS = (logging.DEBUG, logging.INFO, logging.WARNING)
_LANGUAGES = ("en", "zh", "ja", "ko", "es", "fr", "de", "it", "pt", "ru")
_UI_COLOR_THEMES = ("light", "dark")
_UI_FONT_SIZES = tuple(range(8, 16))
_ALBUM_STEMNAME_FMTS = ("[{catalognumber}] [{date}] {album} [{trackcounts}]", 
                        "[{date}] [{catalognumber}] {album} [{trackcounts}]")

_converter = Converter()
empty_if_not_file = lambda p: "" if (p and not os.path.isfile(p)) else p


@define(slots=True)
class _Settings:
    language: str = field(default="zh", validator=validators.in_(_LANGUAGES))

    metadata_directory: str = field(default="", validator=validators.instance_of(str))
    resource_directory: str = field(default="", validator=validators.instance_of(str))

    ui_color_theme: str = field(default="light", validator=validators.in_(_UI_COLOR_THEMES))
    ui_font_size: int = field(default=9, validator=validators.in_(_UI_FONT_SIZES))
    ui_font_family: str = field(default="JetBrains Mono", validator=validators.instance_of(str))
    ui_render_mark: bool = field(default=True, validator=validators.instance_of(bool))
    cov_sources: str = field(default="amazonmusic,applemusic,itunes,ototoy,kkbox,lastfm,musicbrainz,discogs,soundcloud", 
                                validator=validators.instance_of(str))
    cov_country: str = field(default="jp", validator=validators.instance_of(str))

    log_level: int = field(default=logging.INFO, validator=validators.in_(_LOG_LEVELS))
    album_stemname_fmt: str = field(default="[{catalognumber}] [{date}] {album} [{trackcounts}]", 
                                    validator=validators.in_(_ALBUM_STEMNAME_FMTS))

    ffmpeg_bin_path: str = field(default="", validator=validators.instance_of(str), converter=empty_if_not_file)
    pngquant_bin_path: str = field(default="", validator=validators.instance_of(str), converter=empty_if_not_file)
    winrar_bin_path: str = field(default="", validator=validators.instance_of(str), converter=empty_if_not_file)
    sevenz_bin_path: str = field(default="", validator=validators.instance_of(str), converter=empty_if_not_file)
    pgctl_bin_path: str = field(default="", validator=validators.instance_of(str), converter=empty_if_not_file)

    lastfm_api_key: str = field(default="", validator=validators.instance_of(str))
    applemusic_developer_token: str = field(default="", validator=validators.instance_of(str))
    spotify_access_token: str = field(default="", validator=validators.instance_of(str))
    shiqianjiang_api_key: str = field(default="", validator=validators.instance_of(str))

    @classmethod
    def structure_from(cls, data: dict) -> "_Settings":
        # replaced invalid values with default values
        for attr in fields(cls):
            name = attr.name
            if name in data:
                try:
                    attr.validator and attr.validator(None, attr, data[name])
                except Exception as e:
                    print(f"Invalid field value: {name}")
                    print(e)
                    data.pop(name)

        return _converter.structure(data, cls)


def _load_settings() -> _Settings:
    if not SETTINGS_FILE.is_file():
        return _Settings()

    try:
        settings = _Settings.structure_from(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
    except Exception as e:
        print(f"Failed to parse settings file. {e}")
        return _Settings()

    # detect if external dependency are already installed on the system
    if not settings.sevenz_bin_path:
        settings.sevenz_bin_path = shutil.which("7z") or shutil.which("7zz") or ""
    if not settings.sevenz_bin_path and sys.platform == "win32":
        settings.sevenz_bin_path = "C:/Program Files/7-Zip/7z.exe"
    if not settings.pngquant_bin_path:
        settings.pngquant_bin_path = shutil.which("pngquant") or ""
    if not settings.ffmpeg_bin_path:
        settings.pngquant_bin_path = shutil.which("ffmpeg") or ""
    if not settings.winrar_bin_path and sys.platform == "win32":
        settings.winrar_bin_path = "C:/Program Files/WinRAR/Rar.exe"

    # detect if external dependency are in BIN_DIRECTORY
    if not settings.pngquant_bin_path:
        settings.pngquant_bin_path = os.path.join(BIN_DIRECTORY, "pngquant.exe" if sys.platform == "win32" else "pngquant")
    if not settings.ffmpeg_bin_path:
        os.path.join(BIN_DIRECTORY, "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg")
    if not settings.pgctl_bin_path:
        os.path.join(BIN_DIRECTORY, "postgresql", "bin", "pg_ctl.exe" if sys.platform == "win32" else "pg_ctl")
  
    return settings


g_settings = _load_settings()


def save_g_settings() -> None:
    SETTINGS_FILE.write_text(json.dumps(_converter.unstructure(g_settings), ensure_ascii=False, indent=4))


save_g_settings()


