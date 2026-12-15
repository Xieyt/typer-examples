"""Data models for typer-examples."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Optional, Tuple, Union


@dataclass
class Example:
    """A single CLI usage example attached to a command.

    Attributes:
        desc:   Short heading (5-8 words, imperative). Answers: *what is this example for?*
        code:   The CLI invocation string. May contain ``{placeholder}`` template variables.
        detail: Optional prose line. Answers: *why or when to use this invocation?*
        vars:   Per-example template variable overrides (highest priority in resolution chain).
    """

    desc: str
    code: str
    detail: str = ""
    vars: Dict[str, str] = field(default_factory=dict)


# Template var values can be a plain string or a lazy callable(ctx) -> str
VarValue = Union[str, Callable[..., str]]


@dataclass
class ExamplesConfig:
    """Global rendering configuration for typer-examples.

    Style fields that are ``None`` are auto-matched to the values Typer itself uses
    (read from ``typer.rich_utils`` at render time).

    Attributes that affect the command line itself:
        command_prompt:      Printed immediately before the command. The default ``"$ "``
                             marks the line as a shell invocation; set it to ``""`` to make
                             the line copy-pasteable verbatim.
        command_style:       Rich style applied to the whole command line (e.g. ``"bold"``).
                             ``None`` leaves the line unstyled apart from syntax highlighting.
                             Bash highlighting colours quoted strings and numbers only, so a
                             plain ``app sub --flag`` line renders with no colour at all; set
                             this when the command should stand out from its description.
        command_indent:      Extra spaces before the command line, added as padding rather
                             than as part of the command text, so the line still copies as
                             exactly the command.
        heading_prefix:      Printed before each example's description, e.g. ``"▸ "``. Marks
                             where an example starts without relying on colour.
        show_command_prefix: Whether to prepend the COMMAND NAME (``ctx.command_path``, e.g.
                             ``myapp deploy``) to each example's code string. This has nothing
                             to do with the ``"$ "`` prompt -- that is ``command_prompt``.
    """

    panel_title: str = "Examples"
    panel_border_style: Optional[str] = None
    panel_padding: Optional[Tuple[Any, ...]] = None
    title_align: Optional[str] = None
    heading_style: str = "bold"
    heading_prefix: str = ""
    detail_style: str = "dim"
    syntax_theme: str = "ansi_dark"
    syntax_highlight: bool = True
    command_prompt: str = "$ "
    command_style: Optional[str] = None
    command_indent: int = 0
    show_command_prefix: bool = True
    vars: Dict[str, VarValue] = field(default_factory=dict)
