"""
UTILITY FUNCTIONS 
based on standard libraries or third-party libraries 
and irrelevant to this project.
"""

import difflib
import os
import sys
import time
import hashlib
from functools import wraps
from io import BytesIO
from pathlib import Path
from threading import Lock
from typing import Callable, Mapping, Any, Optional

if sys.platform.startswith("win"):
    import msvcrt
else:
    import select
    import termios
    import tty

import requests
import pyperclip
from PIL import Image
from mutagen.flac import FLAC, Picture
from mutagen.id3 import ID3, APIC, PictureType
from mutagen.mp3 import EasyMP3, MP3
from rich.table import Table
from rich.text import Text
from rich.progress import Progress, TextColumn, BarColumn, DownloadColumn, TransferSpeedColumn, \
    TimeRemainingColumn


def retry(retries: int = 3, delay: int | float = 5) -> Callable:
    """
    Function retry decorator.

    :param retries: retry times
    :param delay: retry delay
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            while attempt < retries:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempt += 1
                    time.sleep(delay)
                    if attempt == retries:
                        raise e
            return None
        return wrapper
    return decorator


class RateLimiter:
    """
    Function calls frequency limit decorator.

    :param interval: call interval
    """

    def __init__(self, interval: int | float) -> None:
        self._interval = interval
        self._last_call = 0
        self._lock = Lock()

    def __call__(self, func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            with self._lock:
                if 0 < (wait:= self._last_call + self._interval - time.time()):
                    time.sleep(wait)
                self._last_call = time.time()
            return func(*args, **kwargs)
        
        return wrapper


def legalize_filename(name: str) -> str:
    """
    1. Replace illegal symbols in the path with full-width symbols.
    2. Remove the spaces at the end of the path

    :param name: filename, such as 1.txt

    :raises ValueError: filename exceeds 256 characters.
    """
    name = str(name)
    if len(name) > 250:
        raise ValueError(f"File name too long. {len(name)} {name}")

    for i, j in zip(r'\/:*?"<>|', "＼／：＊？＂＜＞｜"):
        name = name.replace(i, j)
        name = name.rstrip()
    return name


def dump_toml(obj: Mapping[str, Any], file: Optional[str] = None) -> str:
    """
    1. Flat list does not break and indent.

    :param obj: 
    :param file: save filepath
    :return text: 
    """
    from tomli_w._writer import Context, format_literal, ARRAY_TYPES

    def custom_format_inline_array(obj: tuple | list, ctx: Context, nest_level: int) -> str:
        if not obj:
            return "[]"
        item_indent = ctx.indent_str * (1 + nest_level)
        closing_bracket_indent = ctx.indent_str * nest_level

        if not any(isinstance(item, ARRAY_TYPES) for item in obj):
            return "[" + ", ".join(format_literal(item, ctx, nest_level=nest_level + 1) for item in obj) + f"]"
        
        return (
            "[\n"
            + ",\n".join(
                item_indent + format_literal(item, ctx, nest_level=nest_level + 1)
                for item in obj
            )
            + f",\n{closing_bracket_indent}]"
        )
    
    import tomli_w._writer
    old = tomli_w._writer.format_inline_array
    tomli_w._writer.format_inline_array = custom_format_inline_array
    try:
        text = tomli_w.dumps(obj)
    finally:
        tomli_w._writer.format_inline_array = old

    file and Path(file).write_text(text, encoding="utf-8")
    return text


def read_audio_cover(audio: str) -> bytes:
    """
    Read the audio cover data.

    :param audio: audio file, format [".mp3", ".flac"].
    """
    audio: Path = Path(audio)
    if audio.suffix.lower() == ".flac":
        flac = FLAC(audio)
        if not flac.pictures:
            return b""
        return flac.pictures[0].data
    elif audio.suffix.lower() == ".mp3":
        mp3 = MP3(audio, ID3=ID3)
        apic_tag = next((t for t in mp3.tags.values() if isinstance(t, APIC)), None)
        if not apic_tag:
            return b""
        return apic_tag.data
    else:
        raise ValueError(f"Unsupported audio format. {audio}")

def read_audio_tags(audio: str, standard: bool = True) -> dict[str, str]:
    """
    Read the audio `standard metadata tag`.

    `standard metadata tag`:
    1. include keys ["catalog number", "date", "album", "track number", "title", "artist"].
    2. The value is a string and // is a multivalued connector.

    :param audio: audio file, format [".mp3", ".flac"].
    :param standard: whether to return the `standard metadata tag`
    """
    audio: Path = Path(audio)
    if audio.suffix.lower() == ".flac":
        tags = FLAC(audio).tags
    elif audio.suffix.lower() == ".mp3":
        tags = EasyMP3(audio).tags
    else:
        raise ValueError(f"Unsupported audio format. {audio}")
    if tags is None:
        tags = {}
    if not standard:
        return dict(tags)
    standard_tags = {k: "//".join(tags.get(k, [])) 
                     for k in ["catalognumber", "date", "album", "tracknumber", "title", "artist"]}
    return standard_tags


def write_audio_tags(audio: str, 
                     cover: bytes = b"",
                     catalognumber: str = "", date: str = "", album: str = "",
                     tracknumber: str = "", title: str = "", artist: str = "") -> None:
    """
    Write audio metadata tags. 
    Update only incoming non-null labels.

    :param audio: Audio file, format [".mp3", ".flac"]
    """
    audio: Path = Path(audio)

    tag_fields = ["catalognumber", "date", "album", "tracknumber", "title", "artist"]
    tags = {k: str(locals().get(k)) for k in tag_fields if locals().get(k)}

    if audio.suffix.lower() == ".flac":
        flac = FLAC(audio)
        flac.update(tags)

        if cover:
            pic = Picture()
            pic.type = PictureType.COVER_FRONT
            pic.mime = "image/png"
            pic.data = cover
            flac.clear_pictures()
            flac.add_picture(pic)

        flac.save()

    elif audio.suffix.lower() == ".mp3":
        mp3 = EasyMP3(audio)
        mp3.update(tags)
        mp3.save()

        if cover:
            id3 = ID3(audio)
            id3.delall("APIC")
            id3.add(APIC(encoding=3, desc="Cover", mime="image/png", type=PictureType.COVER_FRONT, 
                         data=cover))
            id3.save(audio)

    else:
        raise ValueError(f"Unsupported audio format. {audio}")


PILLOW_IMG_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", 
                   ".tiff", ".webp", ".ico", ".svg", ".raw"}


def convert_to_png(data: bytes) -> bytes:
    """
    Convert picture byte data into PNG format byte data.

    :param data: original picture bytes
    """
    input_buffer = BytesIO(data)
    with Image.open(input_buffer) as img:
        img = img.convert("RGBA")
        output_buffer = BytesIO()
        img.save(output_buffer, format="PNG")
        return output_buffer.getvalue()


def get_text_diff_table(text1: str, text2: str, 
                    title: str = "", header1: str = "", header2: str = "") -> Table:
    """
    Compare the differences between two strings character by character, 
    and output them side by side in tabular form.

    :param title: table title
    :param header1: text1 title
    :param header2: text2 title
    """
    table = Table(show_header=bool(header1 or header2), title=title)
    table.add_column(Text.from_markup(header1, justify="center") if header1 else "", ratio=1, overflow="fold")
    table.add_column(Text.from_markup(header2, justify="center") if header2 else "", ratio=1, overflow="fold")

    lines1 = text1.splitlines()
    lines2 = text2.splitlines()
    max_lines = max(len(lines1), len(lines2))

    for i in range(max_lines):
        l1 = lines1[i] if i < len(lines1) else ""
        l2 = lines2[i] if i < len(lines2) else ""

        t1_rich = Text()
        t2_rich = Text()

        matcher = difflib.SequenceMatcher(None, l1, l2)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                t1_rich.append(l1[i1:i2], style="dim")
                t2_rich.append(l2[j1:j2], style="dim")
            elif tag == 'replace':
                t1_rich.append(l1[i1:i2], style="black on red")
                t2_rich.append(l2[j1:j2], style="black on green")
            elif tag == 'delete':
                t1_rich.append(l1[i1:i2], style="black on red")
            elif tag == 'insert':
                t2_rich.append(l2[j1:j2], style="black on green")

        table.add_row(t1_rich, t2_rich)

    return table


def read_keyboard() -> bytes:
    """
    Blocking to get a keyboard key.
    """
    if sys.platform.startswith("win"):
        first = msvcrt.getch()
        if first in (b"\x00", b"\xe0"):
            return first + msvcrt.getch()
        return first

    fd = sys.stdin.fileno()
    if not os.isatty(fd):
        return sys.stdin.buffer.read(1)

    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        first = os.read(fd, 1)
        if first != b"\x1b" or not select.select([fd], [], [], 0.1)[0]:
            return first

        second = os.read(fd, 1)
        if second != b"[" or not select.select([fd], [], [], 0.1)[0]:
            return first + second

        sequence = first + second + os.read(fd, 1)
        return {
            b"\x1b[D": b"\x00K",
            b"\x1b[C": b"\x00M",
            b"\x1b[A": b"\x00H",
            b"\x1b[B": b"\x00P",
        }.get(sequence, sequence)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def read_clipboard(keywords: list[str], block: bool = False) -> str:
    """
    Read clipboard.

    :param keywords: clipboard content must contain all keywords
    :param block: block util correct content is read
    """
    while True:
        text = pyperclip.paste()
        if all(x in text for x in keywords):
            return text
        if not block:
            return ""
        time.sleep(0.1)


def compute_file_sha256(filepath: str) -> str:
    chunk_size = 1 * 1024 * 1024
    sha = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            sha.update(chunk)
    return sha.hexdigest()


def download_file(url: str, dst_file: str, sha256: str = "") -> None:
    """
    :param url: 
    :param dst_path: destination file path
    :param sha256: 
    """
    dst_file: Path = Path(dst_file)
    dst_file.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dst_file.with_name(f"{dst_file.name}.part")

    columns = [TextColumn("[bold blue] Download"), BarColumn(), 
               DownloadColumn(), TransferSpeedColumn(), TimeRemainingColumn()]

    try:
        with requests.get(url, stream=True, timeout=10, allow_redirects=True) as resp:
            resp.raise_for_status()
            total_size = int(resp.headers.get("Content-Length") or 0)

            # return if file exist
            if dst_file.is_file() and dst_file.stat().st_size == total_size \
                and (not sha256 or compute_file_sha256(dst_file).lower() == sha256.lower()):
                tmp_path.is_file() and tmp_path.unlink()
                return

            columns = [TextColumn("[bold blue]{task.fields[filename]}"), BarColumn(), 
                    DownloadColumn(), TransferSpeedColumn(), TimeRemainingColumn()]

            with Progress(*columns, transient=True) as progress:
                task_id = progress.add_task("download", filename=dst_file.name, total=total_size if total_size > 0 else None)
                with open(tmp_path, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=1*1024*1024):
                        if chunk:
                            f.write(chunk)
                            progress.update(task_id, advance=len(chunk))

        tmp_path.replace(dst_file)
    except Exception:
        tmp_path.is_file() and tmp_path.unlink()
        raise

    if not sha256 or compute_file_sha256(dst_file).lower() == sha256.lower():
        return

    try:
        dst_file.unlink()
    except OSError:
        pass
    raise RuntimeError(f"SHA256 mismatch for {dst_file.name}: expected={sha256.lower()}")




