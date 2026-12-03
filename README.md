# my_plugin

A template for Klipper extras plugins. Copy it, rename it, and replace the example logic with your own.

## Quick start

```bash
# 1. Copy the template and rename it (run from the repo root)
python scripts/rename.py my_new_plugin        # add --dry-run to preview

# 2. Install into Klipper (symlinks the module into klippy/extras)
KLIPPER_PATH=~/klipper ./install.sh --restart

# 3. Add the config section to printer.cfg
#    (see config/my_plugin.cfg), then restart Klipper.
```

`rename.py` replaces `my_plugin`, `MyPlugin` and `MY_PLUGIN` in file contents and in file and folder names. It runs on every platform that has Python 3.

After Klipper restarts, run `MY_PLUGIN_STATUS` in the console.

## Layout

| Path | Purpose |
| --- | --- |
| `my_plugin/my_plugin.py` | The extras module |
| `config/my_plugin.cfg` | Example `printer.cfg` section |
| `tests/` | Pytest suite using fake Klipper objects |
| `scripts/rename.py` | Renames the template |
| `install.sh`, `uninstall.sh` | Link and unlink the module in Klipper |
| `.github/workflows/ci.yml` | Lint and tests on Python 3.9 to 3.12, plus a rename check |

## Configuration

```ini
[my_plugin]
greeting: Hello from my_plugin
enabled: True
repeat: 1
```

| Option | Default | Description |
| --- | --- | --- |
| `greeting` | `Hello from my_plugin` | Message printed when `MESSAGE` is not given |
| `enabled` | `True` | When `False`, the command reports "disabled" |
| `repeat` | `1` | Times the message is printed (1 to 10) |

## G-code commands

- `MY_PLUGIN_STATUS [MESSAGE=<text>]` prints the message `repeat` times.

Macros can read `printer["my_plugin"].enabled`, `.ready`, `.greeting` and `.run_count`.

## Development

```bash
pip install pytest ruff
ruff check .
python -m pytest
```

Tests use fake config, printer and gcode objects (`tests/conftest.py`), so no Klipper checkout is needed. The install tests run only where `bash` is available (Linux, macOS).

A test checks that every option in `config/my_plugin.cfg` is read by the module and the other way round. Update both when you add an option.

## Uninstall

```bash
KLIPPER_PATH=~/klipper ./uninstall.sh --restart
```

This removes only the symlink created by `install.sh`. It refuses to delete a file it did not create.

## Adapting the template

- **Add a command:** call `gcode.register_command("NAME", self.cmd_NAME, desc="...")` in `__init__` and write a `cmd_NAME(self, gcmd)` method. Read parameters with `gcmd.get`, `gcmd.get_int` or `gcmd.get_float`.
- **React to events:** `printer.register_event_handler("klippy:connect" | "klippy:ready" | "klippy:shutdown", callback)`.
- **Look up other modules:** use `printer.lookup_object("toolhead")` inside a handler that runs after `klippy:connect`, not in `__init__`, because those modules may not be loaded yet.
- **Several sections:** add a second entry point, `load_config_prefix(config)`, to support `[my_plugin name1]`, `[my_plugin name2]`. Each call returns its own instance, and `config.get_name().split()[-1]` gives the instance name. Register commands with `register_mux_command` so they take a `NAME=` parameter.
- **Expose state:** return a dict from `get_status(eventtime)`.

## License

MIT. See `LICENSE`.
