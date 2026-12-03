# my_plugin: Klipper extras module template.
#
# Installed by symlinking this file into klippy/extras/ (see install.sh).
# Klipper loads it when printer.cfg contains a [my_plugin] section.
#
# This file may be distributed under the terms of the GNU GPLv3 license.
import logging

STATUS_HELP = "Report the status of my_plugin"


class MyPlugin:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.name = config.get_name().split()[-1]

        # Config options. Keep config/my_plugin.cfg in sync with these.
        self.greeting = config.get("greeting", "Hello from my_plugin")
        self.enabled = config.getboolean("enabled", True)
        self.repeat = config.getint("repeat", 1, minval=1, maxval=10)

        # Runtime state
        self.ready = False
        self.run_count = 0

        # Register G-code commands
        gcode = self.printer.lookup_object("gcode")
        gcode.register_command(
            "MY_PLUGIN_STATUS", self.cmd_MY_PLUGIN_STATUS, desc=STATUS_HELP
        )

        # Register event handlers
        self.printer.register_event_handler("klippy:ready", self._handle_ready)

    def _handle_ready(self):
        self.ready = True
        logging.info("my_plugin: ready (enabled=%s)", self.enabled)

    def cmd_MY_PLUGIN_STATUS(self, gcmd):
        if not self.enabled:
            gcmd.respond_info("my_plugin: disabled")
            return
        message = gcmd.get("MESSAGE", self.greeting)
        self.run_count += 1
        for _ in range(self.repeat):
            gcmd.respond_info("my_plugin: %s" % (message,))

    # Exposed to macros as printer["my_plugin"].<key>
    def get_status(self, eventtime):
        return {
            "enabled": self.enabled,
            "ready": self.ready,
            "greeting": self.greeting,
            "run_count": self.run_count,
        }


def load_config(config):
    return MyPlugin(config)
