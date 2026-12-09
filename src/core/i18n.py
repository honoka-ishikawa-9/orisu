"""
Multi Languages Message Module.
"""

import os
import rtoml
import sys
from pathlib import Path
from types import SimpleNamespace

from src.constants import LOCALES_DIRECTORY
from src.core.settings import g_settings


def _load_toml(p: Path) -> dict:
    return rtoml.load(p) if p.is_file() else {}


def _load_i18n(lang: str) -> SimpleNamespace:
    data = {
        **_load_toml(Path(LOCALES_DIRECTORY, "en.toml")),
        **_load_toml(Path(LOCALES_DIRECTORY, f"{lang}.toml"))
    }

    return SimpleNamespace(**data)


g_i18n = _load_i18n(g_settings.language)



