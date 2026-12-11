import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Optional, Union

from src.console import c_ask, c_print
from src.constants import BIN_DIRECTORY, TMP_DIRECTORY
from src.infra.i18n import g_i18n
from src.infra.logger import logger
from src.infra.settings import g_settings, save_g_settings
from src.utils import download_file


def run_subprocess(cmd: list[str], stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                   check: bool = True, encoding: Optional[str] = None, new_window: bool = False, **kwargs
                   ) -> subprocess.CompletedProcess:
    """
    Like `subprocess.run` .

    1. Record the log before and after the execution of the command, and when there is a process error.

    :param check: When it is True and the process return value is not 0, an exception is thrown.
    :param new_window: whether a new window pops up under Windows system.
    """
    logger.debug(f"Begin to run cmd. {cmd}")

    # Windows create new console window
    if sys.platform == "win32":
        if new_window:
            creationflags = subprocess.CREATE_NEW_CONSOLE
            startupinfo = None
        else:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            creationflags = 0
    else:
        startupinfo, creationflags = None, 0

    # `NotADirectoryError` exception will be thrown on Windows, 
    # if a path greater than 256 characters input as the `subprocess.Popen` `cwd` parameter.
    # soft link to temporary directory
    tmpdir = None
    if sys.platform == "win32" and isinstance((cwd:= kwargs.get("cwd")), str):
        if len(cwd) >= 257:
            tmpdir = tempfile.TemporaryDirectory(prefix="run_subprocess_")
            d = os.path.join(tmpdir.name, "_")
            os.symlink(cwd, d, target_is_directory=True)
            kwargs["cwd"] = d
            logger.info(f"Parameter cwd exceeds 256 characters, replace it with a temp directory. {len(cwd)} {cwd}.")

    try:
        process = subprocess.run(cmd, stdout=stdout, stderr=stderr, check=check, 
                                 encoding=encoding, startupinfo=startupinfo, creationflags=creationflags, 
                                 **kwargs)
    except subprocess.CalledProcessError as e:
        if encoding:
            logger.debug(f"stdout: {e.stdout}")
            logger.debug(f"stderr: {e.stderr}")
        logger.error(f"Failed to run cmd. {cmd}", exc_info=1)
        raise
    finally:
        tmpdir and tmpdir.cleanup()

    logger.info(f"Succeed to run cmd. {cmd}")
    return process


# =============================================================================
# FFMpeg
# https://www.ffmpeg.org/documentation.html
# =============================================================================


def require_ffmpeg(ask_if_not_exist: bool = False) -> str:
    """
    :return p: binary filepath
    :raise FileNotFoundError: if binary file not exist and not `ask_if_not_exist`
    """
    p = g_settings.ffmpeg_bin_path
    if p and os.path.isfile(p):
        return p

    if not ask_if_not_exist:
        raise FileNotFoundError("ffmpeg exe file not exist.")

    # download or ask
    if sys.platform in ["win32", "darwin"] \
        and c_ask(g_i18n.CLI_20261208_190800.format("ffmpeg"), choices=["Y", "N"], default="Y") == "Y":
        base = "https://github.com/honoka-ishikawa-9/orisu/releases/download/external-dependency-release/"
        _n = {"win32": "ffmpeg-Windows-9.1.exe", "darwin": "ffmpeg-macOS-9.1"}
        url = base + _n[sys.platform]
        _s = {"win32": "3ab4a9c404504ebff6662d6a48661db952f88ee7fb7d5949a711cad7a763b2cf", "darwin": "1e3026f19f8b8d67c5fa0987aa3bac376d45c7b0e0485dc22515fc011546f8c2"}
        sha256 = _s[sys.platform]
        downpath = os.path.join(TMP_DIRECTORY, _n[sys.platform])

        c_print(g_i18n.CLI_20261208_190802.format(url, downpath))
        download_file(url, downpath, sha256)
        c_print(g_i18n.CLI_20261208_190803)

        p = os.path.join(BIN_DIRECTORY, "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg")
        os.rename(downpath, p)

        if sys.platform != "win32":
            mode = os.stat(p).st_mode
            os.chmod(p, mode | 0o111)
    else:
        p = ""
        while not (p and os.path.isfile(p)):
            p = c_ask(g_i18n.CLI_20261208_190801.format("ffmpeg")).strip(" '\"")

    g_settings.ffmpeg_bin_path = p
    save_g_settings()
    return p


def convert_audio_bytes_to_wav(audio_data: bytes, outfile: str = "") -> bytes:
    """
    :param outfile: output file
    """
    if not audio_data:
        raise ValueError(f"Empty audio data.")

    logger.info(f"Convert audio data to wav data. {len(audio_data)} bytes")

    cmd = [require_ffmpeg(), "-i", "pipe:0", "-f", "wav", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", "-"]
    process = run_subprocess(cmd, input=audio_data)

    if outfile:
        outfile = os.path.abspath(outfile)
        Path(outfile).write_bytes(process.stdout)

    return process.stdout


def calculate_audio_md5(audio_input: Union[str, bytes]) -> str:
    """
    :param audio_input: Audio file path of `str` type, or audio byte data of `bytes` type.
    """
    if not isinstance(audio_input, (str, bytes)):
        raise TypeError(f"audio_input is not str or bytes. {type(audio_input)}")
    if not audio_input:
        raise ValueError(f"Empty audio_input.")

    is_path = isinstance(audio_input, str)
    logger.info(f"Calculate audio md5. {audio_input if is_path else ''}")
    if is_path:
        audio_input = os.path.abspath(audio_input)
        cmd = [require_ffmpeg(), "-i", audio_input, "-map", "0:a", "-c", "copy", "-f", "md5", "-"]
        process = run_subprocess(cmd)
    else:
        cmd = [require_ffmpeg(), "-i", "pipe:0", "-map", "0:a", "-c", "copy", "-f", "md5", "-"]
        process = run_subprocess(cmd, input=audio_input)
    return process.stdout.decode("utf-8")


# =============================================================================
# PNGQuant
# https://pngquant.org/
# =============================================================================

def require_pngquant(ask_if_not_exist: bool = False) -> str:
    """
    :return p: binary filepath
    :raise FileNotFoundError: if binary file not exist and not `ask_if_not_exist`
    """
    p = g_settings.pngquant_bin_path
    if p and os.path.isfile(p):
        return p

    if not ask_if_not_exist:
        raise FileNotFoundError("pngquant executable not found.")

    # download or ask
    if c_ask(g_i18n.CLI_20261208_190800.format("pngquant"), choices=["Y", "N"], default="Y") == "Y":
        base = "https://github.com/honoka-ishikawa-9/orisu/releases/download/external-dependency-release/"
        _n = {"win32": "pngquant-Windows-3.0.3.exe", "darwin": "pngquant-macOS-3.0.3", "linux": "pngquant-Linux-3.0.3"}
        url = base + _n[sys.platform]
        _s = {"win32": "7aadad6a50aa5c40cfcb20f9478c92f6030360a3424bc262ce383dc1e97fb86a", "darwin": "00d3e980ab3c3c39a9df1069b406f4e5013b97394988f66d8356d4d7d05f011c", "linux": "083fb25467068f5840865f961baede2fe563d48f28a750ff1ee4eac1ff5f5756"}
        sha256 = _s[sys.platform]
        downpath = os.path.join(TMP_DIRECTORY, _n[sys.platform])

        c_print(g_i18n.CLI_20261208_190802.format(url, downpath))
        download_file(url, downpath, sha256)
        c_print(g_i18n.CLI_20261208_190803)

        p = os.path.join(BIN_DIRECTORY, "pngquant.exe" if sys.platform == "win32" else "pngquant")
        os.rename(downpath, p)

        if sys.platform != "win32":
            mode = os.stat(p).st_mode
            os.chmod(p, mode | 0o111)
    else:
        p = ""
        while not (p and os.path.isfile(p)):
            p = c_ask(g_i18n.CLI_20261208_190801.format("pngquant")).strip(" '\"")

    g_settings.pngquant_bin_path = p
    save_g_settings()
    return p


def compress_png_file(png_path: str) -> None:
    """
    Compressed png file in the original location.
    """
    png_path = os.path.abspath(png_path)
    logger.info(f"Compress png. {png_path}")
    cmd = [require_pngquant(), "--force", "--output", png_path, "--", png_path]
    run_subprocess(cmd)


# =============================================================================
# WinRAR
# =============================================================================

def require_winrar(ask_if_not_exist: bool = False) -> str:
    """
    :return p: binary filepath
    :raise FileNotFoundError: if binary file not exist and not `ask_if_not_exist`
    """
    p = g_settings.winrar_bin_path
    if p and os.path.isfile(p):
        return p

    if not ask_if_not_exist:
        raise FileNotFoundError("WinRAR executable not found.")

    p = ""
    while not (p and os.path.isfile(p)):
        p = c_ask(g_i18n.CLI_20261208_190801.format("WinRAR Rar.exe")).strip(" '\"")
    g_settings.winrar_bin_path = p
    save_g_settings()
    return p


def _make_rar(dstrar: str, srcdir: str) -> None:
    """
    a       add files to compressed files
    -@      disable file list
    -ams    retains compressed file metadata
    -cfg-   ignore default configuration files and environment variables
    -m0     compression only
    -qo+    add Quick Open Information
    -r      contains subfiles
    -rr5    add 5% data recovery record
    -scf    UTF-8 character set
    -s-     disable solid compression
    -ts     save file time
    """
    if not os.path.isdir(srcdir):
        raise NotADirectoryError(f"path is not a directory. {srcdir}")
    
    srcdir, dstrar = os.path.abspath(srcdir), os.path.abspath(dstrar)
    logger.info(f"Archive to rar. {srcdir} -> {dstrar}")

    cmd = ([require_winrar(), "a", "-@", "-ams", "-cfg-", "-m0", "-r", "-rr5", "-qo+", "-scf", "-s-", "-ts"] + 
           [dstrar, "*"])
    run_subprocess(cmd, cwd=srcdir)


def _add_to_rar(dstrar: str, srcfiles: list[str]) -> None:
    """
    Add files into rar.
    Will overwrite the file with the same name that already exists.

    -ep     add a file without path information. Flat.
    """
    if not all(map(os.path.isfile, srcfiles)):
        raise FileNotFoundError(f"paths are not all files. {srcfiles}")
    
    srcfiles, dstrar = list(map(os.path.abspath, srcfiles)), os.path.abspath(dstrar)
    logger.info(f"Add to rar. {srcfiles} -> {dstrar}")

    cmd = ([require_winrar(), "a", "-@", "-ams", "-cfg-", "-ep", "-m0", "-rr5", "-qo+", "-scf", "-s-", "-ts"] + 
           [dstrar] + srcfiles)
    run_subprocess(cmd)


def _stat_rar(dstrar: str) -> dict[str, os.stat_result]:
    """
    lt       displays the detailed file information in multiline mode.
    -scf     specify UTF-8 charset
    """
    dstrar = os.path.abspath(dstrar)
    logger.info(f"Stat file from rar. {dstrar}")

    cmd = [require_winrar(), "lt", "-scf", dstrar]
    process = run_subprocess(cmd, encoding="utf-8")

    _dict = {}
    for block in process.stdout.split("\n\n"):
        lines = block.strip().split("\n")
        if len(lines) < 9:
            continue
        name = lines[0].split(": ", maxsplit=1)[-1]
        size = lines[2].split(": ", maxsplit=1)[-1]

        if name and size:
            _dict[name] = os.stat_result((0,)*6 + (int(size),) + (0,)*3)

    logger.debug(f"stats: {_dict}")
    return _dict


def _read_rar(dstrar: str, filename: str) -> bytes:
    """
    p       print file to stdout
    """
    dstrar = os.path.abspath(dstrar)
    logger.info(f"Read rar's file. {dstrar} {filename}")

    if not filename:
        return b""

    cmd = ([require_winrar(), "p", dstrar, filename])
    process = run_subprocess(cmd)
    return process.stdout


# =============================================================================
# 7-Zip
# =============================================================================

def require_7z(ask_if_not_exist: bool = False) -> str:
    """
    :return p: binary filepath
    :raise FileNotFoundError: if binary file not exist and not `ask_if_not_exist`
    """
    p = g_settings.sevenz_bin_path
    if p and os.path.isfile(p):
        return p

    if not ask_if_not_exist:
        raise FileNotFoundError("7z executable not found.")

    p = ""
    while not (p and os.path.isfile(p)):
        p = c_ask(g_i18n.CLI_20261208_190801.format("7z")).strip(" '\"")
    g_settings.sevenz_bin_path = p
    save_g_settings()
    return p


def _make_7z(dst7z: str, srcdir: str) -> None:
    """
    a       add files to archive
    -t7z    set archive type to 7z
    -mx0    no compression (store only)
    -r      recurse subdirectories
    -scsUTF-8  set charset for list files to UTF-8
    -bd     disable progress indicator
    -y      assume Yes on all queries
    """
    if not os.path.isdir(srcdir):
        raise NotADirectoryError(f"path is not a directory. {srcdir}")

    srcdir, dst7z = os.path.abspath(srcdir), os.path.abspath(dst7z)
    logger.info(f"Archive to 7z. {srcdir} -> {dst7z}")

    cmd = ([require_7z(), "a", "-t7z", "-mx0", "-r", "-scsUTF-8", "-bd", "-y"] +
           [dst7z, "*"])
    run_subprocess(cmd, cwd=srcdir)


def _add_to_7z(dst7z: str, srcfiles: list[str]) -> None:
    """
    Add files into 7z.
    Will overwrite the file with the same name that already exists.
    """
    if not all(map(os.path.isfile, srcfiles)):
        raise FileNotFoundError(f"paths are not all files. {srcfiles}")

    srcfiles, dst7z = list(map(os.path.abspath, srcfiles)), os.path.abspath(dst7z)
    logger.info(f"Add to 7z. {srcfiles} -> {dst7z}")

    cmd = ([require_7z(), "a", "-t7z", "-mx0", "-scsUTF-8", "-bd", "-y"] +
           [dst7z] + srcfiles)
    run_subprocess(cmd)


def _stat_7z(dst7z: str) -> dict[str, os.stat_result]:
    """
    l           list contents of archive
    -slt        show technical information (one file per block)
    -sccUTF-8   set charset for console input/output
    """
    dst7z = os.path.abspath(dst7z)
    logger.info(f"Stat file from 7z. {dst7z}")

    cmd = [require_7z(), "l", "-slt", "-sccUTF-8", dst7z]
    process = run_subprocess(cmd, encoding="utf-8")

    _dict = {}
    for block in process.stdout.split("----------")[1].split("\n\n"):
        fields = dict(l.split("=", maxsplit=1) for l in block.strip().split("\n") if l)
        name = fields.get("Path ", "").strip()
        size = fields.get("Size ", "").strip()

        if name and size:
            _dict[name] = os.stat_result((0,)*6 + (int(size),) + (0,)*3)

    logger.debug(f"stats: {_dict}")
    return _dict


def _read_7z(dst7z: str, filename: str) -> bytes:
    """
    x -so   extract file to stdout
    """
    dst7z = os.path.abspath(dst7z)
    logger.info(f"Read 7z's file. {dst7z} {filename}")

    if not filename:
        return b""

    cmd = [require_7z(), "x", "-so", dst7z, filename]
    process = run_subprocess(cmd)
    return process.stdout


def _extract_7z(src7z: str, dst_dir: str) -> None:
    """
    x       extract files with full paths
    -t7z    set archive type to 7z
    -bd     disable progress indicator
    -y      assume Yes on all queries
    -o      set output directory
    """
    if not os.path.isfile(src7z):
        raise FileNotFoundError(f"path is not a file. {src7z}")

    dst_dir, src7z = os.path.abspath(dst_dir), os.path.abspath(src7z)
    logger.info(f"Extract from 7z. {src7z} -> {dst_dir}")

    os.makedirs(dst_dir, exist_ok=True)

    cmd = ([require_7z(), "x", "-t7z", "-bd", "-y", src7z, f"-o{dst_dir}"])
    run_subprocess(cmd, cwd=dst_dir)


# =============================================================================
# unified archive API
# =============================================================================

def make_archive(dstarch: str, srcdir: str) -> None:
    if Path(dstarch).suffix.lower() == ".rar":
        return _make_rar(dstarch, srcdir)
    elif Path(dstarch).suffix.lower() == ".7z":
        return _make_7z(dstarch, srcdir)
    if Path(dstarch).suffix.lower() != ".zip":
        raise ValueError(f"Unsupported archive format. {dstarch}")

    if not os.path.isdir(srcdir):
        raise NotADirectoryError(f"path is not a directory. {srcdir}")

    srcdir, dstarch = os.path.abspath(srcdir), os.path.abspath(dstarch)
    logger.info(f"Archive to zip. {srcdir} -> {dstarch}")

    with zipfile.ZipFile(dstarch, "w", compression=zipfile.ZIP_STORED) as zf:
        [zf.write(p, p.relative_to(srcdir)) for p in Path(srcdir).rglob("*")]


def add_to_archive(dstarch: str, srcfiles: list[str]) -> None:
    if Path(dstarch).suffix.lower() == ".rar":
        return _add_to_rar(dstarch, srcfiles)
    elif Path(dstarch).suffix.lower() == ".7z":
        return _add_to_7z(dstarch, srcfiles)
    if Path(dstarch).suffix.lower() != ".zip":
        raise ValueError(f"Unsupported archive format. {dstarch}")

    if not all(map(os.path.isfile, srcfiles)):
        raise FileNotFoundError(f"paths are not all files. {srcfiles}")
    
    srcfiles, dstarch = list(map(os.path.abspath, srcfiles)), os.path.abspath(dstarch)
    logger.info(f"Add to zip. {srcfiles} -> {dstarch}")

    with zipfile.ZipFile(dstarch, "a", compression=zipfile.ZIP_STORED) as zf:
        [zf.write(f, os.path.basename(f)) for f in srcfiles]


def stat_archive(dstarch: str) -> dict[str, os.stat_result]:
    if Path(dstarch).suffix.lower() == ".rar":
        return _stat_rar(dstarch)
    elif Path(dstarch).suffix.lower() == ".7z":
        return _stat_7z(dstarch)
    if Path(dstarch).suffix.lower() != ".zip":
        raise ValueError(f"Unsupported archive format. {dstarch}")

    dstarch = os.path.abspath(dstarch)
    logger.info(f"Stat file from zip. {dstarch}")

    stats = {}
    with zipfile.ZipFile(dstarch, "r") as zf:
        for info in zf.infolist():
            stats[info.filename] = os.stat_result((0,) * 6 + (info.file_size,) + (0,) * 3)

    logger.debug(f"stats: {stats}")
    return stats


def read_archive(dstarch: str, filename: str) -> bytes:
    """
    Read the file byte data from `dstarch`.
    Returns empty bytes when the `filename` does not exist.
    """
    if Path(dstarch).suffix.lower() == ".rar":
        return _read_rar(dstarch, filename)
    elif Path(dstarch).suffix.lower() == ".7z":
        return _read_7z(dstarch, filename)
    if Path(dstarch).suffix.lower() != ".zip":
        raise ValueError(f"Unsupported archive format. {dstarch}")

    dstarch = os.path.abspath(dstarch)
    logger.info(f"Read file from archive. {dstarch, filename}")

    if not filename:
        return b""

    with zipfile.ZipFile(dstarch, "r") as zf:
        return zf.read(filename)


# =============================================================================
# PostgreSQL
# https://www.postgresql.org/docs/current/index.html
# =============================================================================


def require_pg_ctl(ask_if_not_exist: bool = False) -> str:
    """
    :return p: binary filepath
    :raise FileNotFoundError: if binary file not exist and not `ask_if_not_exist`
    """
    p = g_settings.pgctl_bin_path
    if p and os.path.isfile(p):
        return p

    if not ask_if_not_exist:
        raise FileNotFoundError("PostgreSQL pg_ctl executable not found.")

    # download or ask
    if sys.platform in ["win32", "darwin"] \
        and c_ask(g_i18n.CLI_20261208_190800.format("PostgreSQL 19.0"), choices=["Y", "N"], default="Y") == "Y":
        require_7z(ask_if_not_exist=True)

        base = "https://github.com/honoka-ishikawa-9/orisu/releases/download/external-dependency-release/"
        _n = {"win32": "postgresql-Windows-19.0.7z", "darwin": "postgresql-macOS-19.0.7z"}
        url = base + _n[sys.platform]
        _s = {"win32": "3022aacafe4af228f1c8c04032c2e6408501e0f3e5184d1cacced10a61d5172f", "darwin": "f02f3df4dc99f1805151fa88e75a07e4802a1b13b865cd100c76f1880e8e3fa7"}
        sha256 = _s[sys.platform]
        downpath = os.path.join(TMP_DIRECTORY, _n[sys.platform])

        c_print(g_i18n.CLI_20261208_190802.format(url, downpath))
        download_file(url, downpath, sha256)
        c_print(g_i18n.CLI_20261208_190803)

        _extract_7z(downpath, os.path.join(BIN_DIRECTORY, "postgresql"))
        c_print(g_i18n.CLI_20261208_190804)
        os.unlink(downpath)

        if sys.platform != "win32":
            for f in Path(BIN_DIRECTORY, "postgresql", "bin").glob("*"):
                mode = os.stat(f).st_mode
                os.chmod(f, mode | 0o111)

        p = os.path.join(BIN_DIRECTORY, "postgresql", "bin", "pg_ctl.exe" if sys.platform == "win32" else "pg_ctl")
    else:
        p = ""
        while not (p and os.path.isfile(p)):
            p = c_ask(g_i18n.CLI_20261208_190801.format("PostgreSQL 19.0 pg_ctl")).strip(" '\"")

    g_settings.pgctl_bin_path = p
    save_g_settings()
    return p


def is_pgdata_inited(pgdata: str) -> bool:
    return Path(os.path.abspath(pgdata), "postgresql.conf").is_file()


def is_postgres_running(pgdata: str) -> bool:
    pgdata = os.path.abspath(pgdata)

    cmd = [require_pg_ctl(), "-D", pgdata, "status"]
    process = run_subprocess(cmd, check=False)

    running = process.returncode == 0
    logger.info(f"Postgres is{' not'*running} running. {pgdata}")
    return running


def init_pgdata(pgdata: str, port: Optional[int] = None, inited_ok: bool = True) -> None:
    """
    Initialize PostgreSQL data directory。

    :param pgdata: 
    :param port: After inited, configure port in postgresql.conf 
    :param inited_ok: Ignored if pgdata has been inited

    --auth=trust        local trust  
    --encoding=UTF8       
    --no-locale         Equivalent to-locale = c, the default locale independent of specific language and region.  
    --nosync            Do not wait for the file to be safely written to disk.  
    --username=postgres Super user name  
    """
    pgdata = os.path.abspath(pgdata)
    if is_pgdata_inited(pgdata):
        if inited_ok:
            return
        else:
            raise RuntimeError(f"Already inited pgdata. {pgdata}")

    logger.info(f"Init pgdata. {pgdata}")

    cmd = [str(Path(require_pg_ctl()).with_stem("initdb")), "--auth=trust", "--encoding=UTF8", "--no-locale", 
           "--nosync", "--username=postgres", "-D", pgdata]
    run_subprocess(cmd)

    if port:
        with Path(pgdata, "postgresql.conf").open("a", encoding="utf-8") as f:
            f.write(f"\nport={port}\n")


def pg_ctl_start(pgdata: str, started_ok: bool = True) -> None:
    """
    :param pgdata: 
    :param started_ok: Ignored if pgdata has been started

    --silent        only print error
    """
    pgdata = os.path.abspath(pgdata)
    if is_postgres_running(pgdata):
        if started_ok:
            return
        else:
            raise RuntimeError(f"Already started pgdata. {pgdata}")

    logger.info(f"Start postgres. {pgdata}")

    cmd = [require_pg_ctl(), "--silent", "-D", pgdata, "start"]
    # don't let postgres process inherit the output pipeline
    run_subprocess(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def pg_ctl_stop(pgdata: str, stopped_ok: bool = True) -> None:
    """
    :param pgdata: 
    :param stopped_ok: Ignored if pgdata has been stopped

    --silent        only print error
    """
    pgdata = os.path.abspath(pgdata)
    if not is_postgres_running(pgdata):
        if stopped_ok:
            return
        else:
            raise RuntimeError(f"Already stopped pgdata. {pgdata}")

    logger.info(f"Stop postgres. {pgdata}")

    cmd = [require_pg_ctl(), "--silent", "-D", pgdata, "stop"]
    run_subprocess(cmd)


def pg_drop_database(dbname: str, port: int) -> None:
    """
    Drop the database if it exists.

    :param dbname: Database to drop
    :param port: Port of the running postgres server

    --if-exists     Do not error if the database does not exist
    --force         Terminate existing connections before dropping
    --username      Connect as this user
    """
    logger.info(f"Drop database if exists. {dbname}")

    cmd = [str(Path(require_pg_ctl()).with_stem("psql")), "-U", "postgres", 
           "-p", str(port), "-d", "postgres",
           "-c", f'DROP DATABASE IF EXISTS "{dbname}" WITH (FORCE)']
    run_subprocess(cmd)


def pg_restore_dump(dmp_file: str, port: int) -> None:
    """
    Restore a dump file into PostgreSQL.

    :param dump_path: 
    :param port: Port of the running postgres server
    """
    dmp_file = os.path.abspath(dmp_file)
    if not os.path.isfile(dmp_file):
        raise RuntimeError(f"Dump file not found. {dmp_file}")

    logger.info(f"Restore dump. {dmp_file, port}")

    cmd = [str(Path(require_pg_ctl()).with_stem("pg_restore")), "-U", "postgres", 
           "-p", str(port), "-d", "postgres", "--create", dmp_file]
    run_subprocess(cmd)


# =============================================================================
# File manager
# =============================================================================

def open_in_explorer(path: str) -> None:
    """
    Open a folder or reveal a file in the platform's file manager.

    :param path: file/folder path
    """
    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    if sys.platform == "win32":
        cmd = ["explorer", "/select,", path] if os.path.isfile(path) else ["explorer", path]
    elif sys.platform == "darwin":
        cmd = ["open", "-R", path] if os.path.isfile(path) else ["open", path]
    else:
        cmd = ["xdg-open", path]

    run_subprocess(cmd, check=False, new_window=True)


# =============================================================================
# Extra
# =============================================================================

def calculate_archive_audio_md5(dstarch: str, filename: str) -> str:
    """
    Calculate the audio stream md5 in the compressed package.
    """
    return calculate_audio_md5(read_archive(dstarch, filename))


