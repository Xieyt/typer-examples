from __future__ import annotations

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    import click

from rich.console import Group
from rich.padding import Padding
from rich.panel import Panel
from rich.styled import Styled
from rich.syntax import Syntax
from rich.text import Text

from ._models import Example, ExamplesConfig
from ._providers import _extract_argv_positionals, resolve_vars, safe_format_map


def print_examples_panel(
    examples: List[Example],
    obj: "click.Command",
    ctx: "click.Context",
    config: ExamplesConfig,
) -> None:
    import typer.rich_utils as ut

    console = ut._get_rich_console()  # type: ignore[attr-defined]
    template_vars = resolve_vars(obj, ctx, config.vars)
    argv_vars = _extract_argv_positionals(obj, ctx)

    border_style = (
        config.panel_border_style
        if config.panel_border_style is not None
        else getattr(ut, "STYLE_OPTIONS_PANEL_BORDER", "dim")
    )
    padding = (
        config.panel_padding if config.panel_padding is not None else getattr(ut, "STYLE_OPTIONS_TABLE_PADDING", (0, 1))
    )
    title_align = config.title_align if config.title_align is not None else getattr(ut, "ALIGN_OPTIONS_PANEL", "left")

    rows = []

    for i, ex in enumerate(examples):
        merged_vars = {**template_vars, **ex.vars, **argv_vars}

        desc = safe_format_map(ex.desc, merged_vars)
        code = _build_code(ex.code, obj, ctx, merged_vars, config)
        detail = safe_format_map(ex.detail, merged_vars) if ex.detail else None

        parts: list = [Text(f"{config.heading_prefix}{desc}", style=config.heading_style)]

        if detail:
            parts.append(Text(detail, style=config.detail_style))

        line = f"{config.command_prompt}{code}"

        if config.syntax_highlight:
            rendered: object = Syntax(
                line,
                "bash",
                theme=config.syntax_theme,
                background_color="default",
            )
            # Bash highlighting leaves a bare `app sub --flag` entirely uncoloured, so an
            # explicit command style is the only thing that can mark the line.
            if config.command_style:
                rendered = Styled(rendered, config.command_style)
        else:
            rendered = Text(line, style=config.command_style or "")

        if config.command_indent:
            # Padding, not spaces in the string: the command must still copy verbatim.
            rendered = Padding(rendered, (0, 0, 0, config.command_indent))

        parts.append(rendered)

        rows.append(Group(*parts))

        if i < len(examples) - 1:
            rows.append(Text(""))

    console.print(
        Panel(
            Group(*rows),
            padding=padding,
            border_style=border_style,
            title=config.panel_title,
            title_align=title_align,
        )
    )


def _build_code(
    code: str,
    obj: "click.Command",
    ctx: "click.Context",
    vars: dict,
    config: ExamplesConfig,
) -> str:
    resolved = safe_format_map(code, vars)
    if config.show_command_prefix:
        prefix = ctx.command_path
        resolved = f"{prefix} {resolved}".strip()
    return resolved
