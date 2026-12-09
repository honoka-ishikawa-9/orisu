"""
Multi Languages Message Module.
"""

from pathlib import Path
from types import SimpleNamespace

import rtoml

from src.constants import LOCALES_DIRECTORY


def _load_toml(p: Path) -> dict:
    return rtoml.load(p) if p.is_file() else {}


def _load_i18n(lang: str) -> SimpleNamespace:
    data = {
        **_load_toml(Path(LOCALES_DIRECTORY, "en.toml")),
        **_load_toml(Path(LOCALES_DIRECTORY, f"{lang}.toml"))
    }

    return SimpleNamespace(**data)


g_i18n = SimpleNamespace()


def set_g_i18n(lang: str) -> None:
    global g_i18n
    data = _load_i18n(lang)
    g_i18n.__dict__.update(data.__dict__)





