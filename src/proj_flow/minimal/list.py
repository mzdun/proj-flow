# Copyright (c) 2025 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.minimal.list** implements ``./flow list`` command.
"""

import os
import re
import shutil
import sys
from typing import Annotated, Dict, Iterable, List, Set, cast

from proj_flow import cli
from proj_flow.api import arg, env, step
from proj_flow.base import matrix

if sys.platform == "win32":
    import ctypes
    import ctypes.wintypes
else:
    import termios


@arg.command("list")
def main(
    builtin: Annotated[bool, arg.FlagArgument(help="Show all builtin commands")],
    alias: Annotated[bool, arg.FlagArgument(help="Show all alias commands")],
    steps: Annotated[bool, arg.FlagArgument(help="Show all run steps")],
    configs: Annotated[bool, arg.FlagArgument(help="Show all known matrix keys")],
    all: Annotated[
        bool, arg.FlagArgument(help="Show builtins, aliases, steps and configs")
    ],
    pipe: Annotated[bool, arg.FlagArgument(help="Do not show additional information")],
    rt: env.Runtime,
    menu: cli.argument.Command,
):
    """List all the commands and/or steps for proj-flow"""

    printed_something = False
    bold = "\033[96m" if rt.use_color else ""
    reset = "\033[0m" if rt.use_color else ""

    if all:
        builtin = True
        alias = True
        steps = True
        configs = True

    if builtin:
        builtin_entries = list(sorted(_walk_menu(menu)))
        if not pipe and len(builtin_entries) > 0:
            print("Builtin commands")
            print("----------------")

        for entry_name, entry_doc in builtin_entries:
            if pipe:
                print(entry_name)
                continue

            name = f"{bold}{entry_name}{reset}"
            if entry_doc:
                print(f"- {name}:", end=" ")
                _write_console_para(
                    " ".join(para.split("\n")) for para in entry_doc.split("\n\n")
                )
            else:
                print(f"- {name}")

        printed_something = True

    if alias:
        aliases = rt.aliases

        if not pipe and len(aliases) > 0:
            if printed_something:
                print()

            print("Known aliases")
            print("-------------")

        for run_alias in aliases:
            if pipe:
                print(run_alias.name)
                continue

            name = f"{bold}{run_alias.name}{reset}"
            print(f"- {name}:", end=" ")
            _write_console_para([", ".join(run_alias.steps)])

        printed_something = True

    if steps:
        rt_steps = cast(List[step.Step], rt.steps)

        if not pipe and len(rt_steps) > 0:
            if printed_something:
                print()

            print("Run steps")
            print("---------")

        some_unused = False
        aliased_steps = set(matrix.flatten([alias.steps for alias in rt.aliases]))

        for rt_step in rt_steps:
            if pipe:
                print(rt_step.name)
                continue

            step_used = rt_step.name in aliased_steps
            if not step_used:
                some_unused = True

            name = f"{bold}{rt_step.name}{reset}"
            if step_used:
                print(f"- {name}")
            else:
                print(f"- {name}*")

        if some_unused:
            _write_console_para(
                [
                    f"*step can only be run by explicitly calling through {bold}run{reset}."
                ]
            )

        printed_something = True

    if configs:
        m, keys = _load_flow_data(rt)
        if pipe:
            for key in keys:
                print(key)
        else:
            if len(keys) > 0:
                if printed_something:
                    print()

                print("Matrix keys")
                print("-----------")

            values: Dict[str, Set[str]] = {}

            for config in m:
                for key in keys:
                    value = config[key]
                    if isinstance(value, bool):
                        value = "ON" if value else "OFF"
                    else:
                        value = str(value)
                    try:
                        values[key].add(value)
                    except KeyError:
                        values[key] = {value}

            empty = set()
            for key in keys:
                value = ", ".join(values.get(key, empty))
                name = f"{bold}{key}{reset}"
                if value:
                    print(f"- {name}:", end=" ")
                    _write_console_para([value])
                else:
                    print(f"- {name}")

        printed_something = True

    if not printed_something and not pipe:
        print(f"Use {bold}--help{reset} to see, which listings are available")


def _iterate_levels(menu: cli.argument.Command, prefix: str):
    """
    Go through the subcommands of the menu, one list for each group of
    siblings. A group is always followed by the groups nested in it.

    :param menu: command to list the subcommands of
    :param prefix: names of the parent commands, with a trailing space, or an
        empty string for the root of the menu
    :returns: generator of lists, with a full name and a description of each
        command
    """
    yield [(f"{prefix}{cmd.name}", cmd.doc) for cmd in menu.children]
    for cmd in menu.children:
        child_prefix = f"{prefix}{cmd.name} "
        for layer in _iterate_levels(cmd, child_prefix):
            yield layer


def _walk_menu(menu: cli.argument.Command):
    """
    List all the commands in the whole menu.

    :param menu: any command of the menu; the search always starts at the root
    :returns: list of full names (e.g. ``"github release"``) and descriptions
        of the commands
    """
    root = menu
    while root.parent is not None:
        root = root.parent

    items: list[tuple[str, str]] = []
    for layer in _iterate_levels(root, ""):
        items.extend(layer)

    return items


if sys.platform == "win32":

    class _ConsoleScreenBufferInfo(ctypes.Structure):
        """``CONSOLE_SCREEN_BUFFER_INFO`` structure from Windows Console API."""

        _fields_ = [
            ("dwSize", ctypes.wintypes._COORD),
            ("dwCursorPosition", ctypes.wintypes._COORD),
            ("wAttributes", ctypes.wintypes.WORD),
            ("srWindow", ctypes.wintypes.SMALL_RECT),
            ("dwMaximumWindowSize", ctypes.wintypes._COORD),
        ]

    def _cursor_pos():
        """
        Get the position of the cursor from Windows Console API.

        :returns: column and row inside the console window, both counted from 1;
            ``(1, 1)``, if stdout is not a console
        """
        # Ask the console, not the terminal: the answer to "\x1b[6n" comes
        # through stdin and some terminals (e.g. the one in VS Code) never
        # deliver it, unless ENABLE_VIRTUAL_TERMINAL_INPUT is set.
        kernel32 = ctypes.windll.kernel32
        stdout = kernel32.GetStdHandle(-11)

        old_stdout_mode = ctypes.wintypes.DWORD()
        if not kernel32.GetConsoleMode(stdout, ctypes.byref(old_stdout_mode)):
            # not a console
            return (1, 1)

        # colors in the text still in the buffer must not move the cursor
        kernel32.SetConsoleMode(stdout, 7)
        try:
            sys.stdout.flush()
            info = _ConsoleScreenBufferInfo()
            if not kernel32.GetConsoleScreenBufferInfo(stdout, ctypes.byref(info)):
                return (1, 1)
        finally:
            kernel32.SetConsoleMode(stdout, old_stdout_mode)

        return (
            info.dwCursorPosition.X - info.srWindow.Left + 1,
            info.dwCursorPosition.Y - info.srWindow.Top + 1,
        )

else:

    def _cursor_pos():
        """
        Get the position of the cursor by sending the ``ESC[6n`` query to the
        terminal and reading the answer from stdin.

        :returns: column and row, both counted from 1; ``(1, 1)``, if either stdin
            or stdout is not a terminal, or the answer is not recognized
        """
        if not sys.stdin.isatty() or not sys.stdout.isatty():
            # nobody to ask, or nobody to answer
            return (1, 1)

        old_stdin_mode = termios.tcgetattr(sys.stdin)
        _ = termios.tcgetattr(sys.stdin)
        _[3] = _[3] & ~(termios.ECHO | termios.ICANON)
        termios.tcsetattr(sys.stdin, termios.TCSAFLUSH, _)
        try:
            _ = ""
            sys.stdout.write("\x1b[6n")
            sys.stdout.flush()
            while not _.endswith("R"):
                char = sys.stdin.read(1)
                if not char:
                    break
                _ += char
            res = re.match(r".*\[(?P<y>\d*);(?P<x>\d*)R", _)
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSAFLUSH, old_stdin_mode)
        if res:
            return (int(res.group("x")), int(res.group("y")))
        return (1, 1)


def _write_console_para(text: Iterable[str]):
    """
    Print paragraphs wrapped to the width of the terminal. The text starts at
    the current position of the cursor and the following lines are indented to
    the same column, but no further than half of the terminal width.

    :param text: paragraphs to print; any whitespace in them separates words
    """
    term_width = shutil.get_terminal_size().columns
    margin = min(_cursor_pos()[0], term_width // 2) - 1
    width = term_width - 1
    pos = margin
    for para in text:
        for word in para.split():
            if not word:
                continue
            word_len = len(word)
            next_pos = pos + word_len + 1

            if next_pos >= width:
                orig = pos
                if orig == margin:
                    pos = margin - word_len
                    print(word, end="")

                print()
                print(" " * margin, end="")

                if orig != margin:
                    pos = margin
                    print(word, end=" ")
            else:
                print(word, end=" ")

            pos += word_len + 1

            continue
            if (word_len + 1) > term_width:
                first_word = pos == margin
                if first_word:
                    print(word, end="")

                print(f"\n{' ' * margin}", end="")
                pos = margin

                if not first_word:
                    print(word, "", end="")
                    pos += word_len + 1
                continue

            print(word, "", end="")
            pos += word_len + 1
        print()


def _load_flow_data(rt: env.Runtime):
    """
    Load the project matrix from ``.flow/matrix.yml``.

    :param rt: runtime of the command; with ``no_coverage`` set, the
        ``coverage`` key is removed from the configurations
    :returns: list of configurations and list of the matrix keys
    """
    paths = [os.path.join(".flow", "matrix.yml")]
    m, keys = matrix.load_matrix(*paths)

    if rt.no_coverage:
        for conf in m:
            if "coverage" in conf:
                del conf["coverage"]

    return m, keys
