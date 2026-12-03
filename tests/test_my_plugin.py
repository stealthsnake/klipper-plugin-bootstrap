import configparser
from pathlib import Path

import pytest
from conftest import FakeConfig, FakeConfigError

import my_plugin

CFG_FILE = Path(__file__).resolve().parent.parent / "config" / "my_plugin.cfg"


def test_defaults(make_config):
    plugin = my_plugin.load_config(make_config())
    assert plugin.enabled is True
    assert plugin.repeat == 1
    assert plugin.greeting == "Hello from my_plugin"


def test_config_values(make_config):
    plugin = my_plugin.load_config(
        make_config(greeting="Hi", enabled="false", repeat="3")
    )
    assert plugin.greeting == "Hi"
    assert plugin.enabled is False
    assert plugin.repeat == 3


def test_repeat_out_of_range(make_config):
    with pytest.raises(FakeConfigError):
        my_plugin.load_config(make_config(repeat=0))


def test_registers_command(printer, make_config):
    my_plugin.load_config(make_config())
    assert "MY_PLUGIN_STATUS" in printer.gcode.commands


def test_command_output(printer, make_config):
    my_plugin.load_config(make_config(repeat=2))
    gcmd = printer.gcode.run("MY_PLUGIN_STATUS")
    assert gcmd.responses == ["my_plugin: Hello from my_plugin"] * 2


def test_command_message_param(printer, make_config):
    my_plugin.load_config(make_config())
    gcmd = printer.gcode.run("MY_PLUGIN_STATUS", message="custom")
    assert gcmd.responses == ["my_plugin: custom"]


def test_command_disabled(printer, make_config):
    my_plugin.load_config(make_config(enabled=False))
    gcmd = printer.gcode.run("MY_PLUGIN_STATUS")
    assert gcmd.responses == ["my_plugin: disabled"]


def test_ready_event_and_status(printer, make_config):
    plugin = my_plugin.load_config(make_config())
    assert plugin.get_status(0.0)["ready"] is False
    printer.send_event("klippy:ready")
    printer.gcode.run("MY_PLUGIN_STATUS")
    status = plugin.get_status(0.0)
    assert status == {
        "enabled": True,
        "ready": True,
        "greeting": "Hello from my_plugin",
        "run_count": 1,
    }


def test_example_config_matches_module(printer):
    parser = configparser.ConfigParser()
    parser.read(CFG_FILE)
    options = dict(parser["my_plugin"])
    config = FakeConfig(printer, options)
    my_plugin.load_config(config)
    assert set(config.read) == set(options)
