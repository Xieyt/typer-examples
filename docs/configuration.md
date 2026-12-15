# Configuration

`ExamplesConfig` controls the visual style and variable defaults for the examples panel. You can set it globally (as a project-wide fallback) or per-app (independent config on each `Typer()` instance).

## ExamplesConfig fields

```python
from typer_examples import ExamplesConfig

ExamplesConfig(
    panel_title="Examples",      # Panel header text
    heading_style="bold",        # Rich style applied to the example description line
    heading_prefix="",           # Printed before each description, e.g. "▸ "
    detail_style="dim",          # Rich style applied to the optional detail line
    syntax_theme="ansi_dark",    # Pygments theme used for shell syntax highlighting
    syntax_highlight=True,       # Whether to syntax-highlight the code line at all
    command_prompt="$ ",         # Printed before the command; "" makes the line pasteable
    command_style=None,          # Rich style for the whole command line; None = unstyled
    command_indent=0,            # Extra spaces before the command line, as padding
    show_command_prefix=True,    # Prepend the command NAME (ctx.command_path), not the prompt
    panel_border_style=None,     # None = inherit Typer's own border style at render time
    panel_padding=None,          # None = inherit Typer's own panel padding
    title_align=None,            # None = inherit Typer's own title alignment
    vars={},                     # App-level template variable defaults (see below)
)
```

Fields set to `None` are read from `typer.rich_utils` at render time, so they automatically match whatever version of Typer (and any Rich theme) is installed.

### `command_prompt` and `command_style`

`command_prompt` is the text printed immediately before the command. The default `"$ "` marks the
line as a shell invocation; set it to `""` when readers are expected to copy the line and paste it
into a shell as it stands.

Bash syntax highlighting only colours quoted strings and numbers, so a plain `myapp deploy --tag x`
line renders with no colour at all — quieter than its own bold description. If you drop the prompt,
set `command_style` so the line still reads as a command:

```python
ExamplesConfig(command_prompt="", command_style="bold cyan")
```

`command_style` applies underneath the syntax colours: highlighted strings and numbers keep their
theme colour, everything else picks up your style.

`show_command_prefix` controls the command **name**, not the prompt. With it `False`, an example
coded as `staging --tag 1.4.2` renders without `myapp deploy` in front of it.

### `heading_prefix` and `command_indent`

Consoles where colour is disabled (`NO_COLOR`, dumb terminals) still render bold and dim, but every
colour is dropped — so a colour-based marker disappears. These two fields mark an example by shape
instead:

```python
ExamplesConfig(heading_prefix="▸ ", command_indent=3, command_prompt="")
```

```
╭─ Examples ───────────────────────────────────────────────╮
│ ▸ Create a bench with Frappe only                        │
│    fmx create mybench                                    │
│                                                          │
│ ▸ Add a site to a bench that already exists              │
│ The bench and its other sites are untouched.             │
│    fmx create mybench/b.example.com                      │
╰──────────────────────────────────────────────────────────╯
```

`command_indent` is Rich padding, not spaces inside the command string, so the command still copies
as exactly itself. The detail line stays flush with the description.

### `vars`

A dict mapping placeholder names to values. Values can be plain strings or **callables** — the callable receives the Click `Context` and is called once per `--help` invocation:

```python
ExamplesConfig(vars={
    "env": "staging",
    "version": lambda ctx: read_version_from_pyproject(),
})
```

## Global config

`configure()` sets a project-wide fallback used by every app that does not have its own config:

```python
from typer_examples import ExamplesConfig, configure

configure(ExamplesConfig(
    panel_title="Examples",
    syntax_theme="monokai",
    vars={"env": "staging"},
))
```

Call order does not matter: `install(app)` with no config follows the global one, which is read at
render time. Sub-apps that call `install(their_app)` in their own module at import time still pick
up a `configure()` that runs later. Only `install(app, config=...)` opts an app out of the global.

## Per-app config

Pass a config directly to `install()` to scope it to a single `Typer()` instance. Commands in that app use their app's config — not the global fallback and not the root app's config.

```python
import typer
from typer_examples import ExamplesConfig, example, install

app = typer.Typer()
install(app, config=ExamplesConfig(
    panel_title="Platform Examples",
    vars={"env": "staging", "version": "1.4.2"},
))

db_app = typer.Typer()
install(db_app, config=ExamplesConfig(
    panel_title="DB Examples",
    syntax_theme="monokai",
    vars={"db_url": "postgres://localhost/mydb"},
))
app.add_typer(db_app, name="db")

@app.command()
@example("Deploy to staging", "{env} --tag {version}")
def deploy(env: str, tag: str = typer.Option("latest")): ...

@db_app.command()
@example("Run pending migrations", "--url {db_url}")
def migrate(url: str = typer.Option(..., help="Database URL.")): ...
```

```
$ python myapp.py deploy --help
╭─ Platform Examples ─╮   ← root app's config

$ python myapp.py db migrate --help
╭─ DB Examples ───────╮   ← db_app's config; {db_url} resolved from db_app's vars
```

See [`examples/app.py`](../examples/app.py) for a full working demo with root app, two sub-apps, per-example overrides, and docs generation.

## Config resolution order

When rendering examples for a command, the config is resolved as follows:

1. Config explicitly passed to `install(app, config=...)` for the app that owns the command
2. Global fallback set via `configure()`
3. Built-in defaults (`panel_title="Examples"`, `syntax_theme="ansi_dark"`, etc.)
