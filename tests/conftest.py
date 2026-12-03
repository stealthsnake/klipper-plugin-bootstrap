"""Fake Klipper objects so the plugin can be tested without Klipper."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "my_plugin"))

MISSING = object()


class FakeConfigError(Exception):
    pass


class FakeGcodeError(Exception):
    pass


def _to_bool(value):
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in ("1", "true", "yes", "on"):
            return True
        if lowered in ("0", "false", "no", "off"):
            return False
        raise FakeConfigError("Not a boolean: %r" % (value,))
    return bool(value)


class FakeConfig:
    def __init__(self, printer, options=None, name="my_plugin"):
        self._printer = printer
        self._options = dict(options or {})
        self._name = name
        self.read = []  # option names the plugin asked for

    def get_printer(self):
        return self._printer

    def get_name(self):
        return self._name

    def _lookup(self, option, default):
        self.read.append(option)
        if option in self._options:
            return self._options[option]
        if default is MISSING:
            raise FakeConfigError("Option '%s' is required" % (option,))
        return default

    def get(self, option, default=MISSING, note_valid=True):
        return self._lookup(option, default)

    def getboolean(self, option, default=MISSING, note_valid=True):
        return _to_bool(self._lookup(option, default))

    def getint(
        self, option, default=MISSING, minval=None, maxval=None, note_valid=True
    ):
        value = int(self._lookup(option, default))
        if minval is not None and value < minval:
            raise FakeConfigError("%s must be >= %s" % (option, minval))
        if maxval is not None and value > maxval:
            raise FakeConfigError("%s must be <= %s" % (option, maxval))
        return value

    def getfloat(
        self, option, default=MISSING, minval=None, maxval=None, note_valid=True
    ):
        value = float(self._lookup(option, default))
        if minval is not None and value < minval:
            raise FakeConfigError("%s must be >= %s" % (option, minval))
        if maxval is not None and value > maxval:
            raise FakeConfigError("%s must be <= %s" % (option, maxval))
        return value


class FakeGcmd:
    error = FakeGcodeError

    def __init__(self, params=None):
        self._params = {k.upper(): v for k, v in (params or {}).items()}
        self.responses = []

    def get(self, name, default=MISSING, **kwargs):
        if name in self._params:
            return self._params[name]
        if default is MISSING:
            raise FakeGcodeError("Error on missing parameter '%s'" % (name,))
        return default

    def respond_info(self, msg, log=True):
        self.responses.append(msg)


class FakeGcode:
    def __init__(self):
        self.commands = {}

    def register_command(self, cmd, func, when_not_ready=False, desc=None):
        if cmd in self.commands:
            raise FakeConfigError("Command %s already registered" % (cmd,))
        self.commands[cmd] = (func, desc)

    def run(self, cmd, **params):
        gcmd = FakeGcmd(params)
        self.commands[cmd][0](gcmd)
        return gcmd


class FakePrinter:
    def __init__(self):
        self.gcode = FakeGcode()
        self.handlers = {}

    def lookup_object(self, name, default=MISSING):
        if name == "gcode":
            return self.gcode
        if default is MISSING:
            raise KeyError(name)
        return default

    def register_event_handler(self, event, callback):
        self.handlers.setdefault(event, []).append(callback)

    def send_event(self, event, *params):
        for callback in self.handlers.get(event, []):
            callback(*params)


@pytest.fixture
def printer():
    return FakePrinter()


@pytest.fixture
def make_config(printer):
    def _make(**options):
        return FakeConfig(printer, options)

    return _make
