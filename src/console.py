"""
Console I/O Module.
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Optional, Any, Type, Iterable

from rich.console import Console
from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn, \
    TaskProgressColumn, TimeRemainingColumn, MofNCompleteColumn
from rich.prompt import Prompt

# log_path=False, the output of console.log() will no longer display the caller filepath
console = Console(log_path=False)


class UserInputInterrupt(Exception):
    pass


def clear_screen() -> None:
    subprocess.run("cls" if sys.platform == "win32" else "clear", shell=True)


def c_print(obj: object, end: str = "\n", markup: bool = False) -> None:
    """
    Similar to `Console.print` in `rich.prompt`.

    1. Print in json format if obj is (tuple, list, dict).

    :param obj: 
    :param end: 
    :param markup: Enable markup.
    """
    if isinstance(obj, (tuple, list, dict)):
        s = json.dumps(obj, indent=4, ensure_ascii=False)
        console.print_json(s)
    elif isinstance(obj, str):
        console.print(obj, end=end, markup=markup)
    else:
        console.print(obj, end=end)


def c_ask[T](prompt: str = "", 
             choices: Optional[Iterable[Any]] = None, default: Any = None, return_type: Type[T] = str, 
             markup: bool = False) -> T:
    """
    Similar to `Prompt.ask` in `rich.prompt`.

    1. Convert user's input to `return_type`.
    1. Returns `default` if user's input is not of `return_type` or not in `choices`, keep asking if `default` is `None`.

    :raise UserInputInterrupt: User input "\\q".
    """
    if default is not None and not isinstance(default, return_type):
        raise TypeError(f"Default value is not instance of {default} {return_type.__name__}")
    if choices is not None:
        # convert to list
        choices = list(choices)
        if not all(isinstance(x, return_type) for x in choices):
            raise TypeError(f"Option values are not all instance of {choices} {return_type.__name__}")
        if default is not None and default not in choices:
            raise ValueError(f"Default value not in choices. {default} {choices}")

    hint = ""
    if choices is not None:
        hint += "[" + ",".join(map(str, choices)) + "] "
    if default is not None:
        hint += f"({default}) "
    hint += "?"

    while True:
        c_print(prompt, markup=markup)
        c_print(hint, end="", markup=False)
        val = Prompt.ask(console=console)

        if not val and default is not None:
            return default
        elif val in ["\\q", "\\Q"]:
            c_print("[red bold]User Input Interrupt ![/]", markup=True)
            raise UserInputInterrupt("input \\q.")
        elif val:
            try:
                if return_type == Path:
                    val = Path(val.strip(" '\""))
                else:
                    val = return_type(val)
                if choices is None or val in choices:
                    return val
            except Exception:
                continue


def c_ask_confirm(prompt: str, default: bool = True) -> bool:
    """
    Ask user to input yes or no.
    """
    return c_ask(prompt, choices=["Y", "N"], default=("Y" if default else "N")) == "Y"


def create_progress() -> Progress:
    """
    Create `rich.progress.Progress` instance.
    """
    columns = [TextColumn("[progress.description]{task.description}"), 
               TaskProgressColumn(show_speed=True), 
               BarColumn(), 
               MofNCompleteColumn(), 
               "[", TimeElapsedColumn(), "<", TimeRemainingColumn(), "]"]

    progress = Progress(*columns, console=console)
    return progress


def with_track[T](sequence: Iterable[T], desc: str = "", total: Optional[int] = None) -> Iterable[T]:
    """
    Similar to `rich.progress.track`.
    """
    with create_progress() as progress:
        yield from progress.track(sequence, description=desc, total=total)



