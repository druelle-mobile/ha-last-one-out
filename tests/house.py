"""A throwaway house running in a real Home Assistant core.

It has two people, a "staying home" switch, a motion sensor and a `manual`
alarm panel. Nothing here connects to an existing Home Assistant.
"""

import asyncio
import os
import shutil
import socket
from pathlib import Path

# Home Assistant 2024.10 uses os.fchmod, missing on Windows before Python 3.13.
if not hasattr(os, "fchmod"):
    os.fchmod = lambda *args: None

import voluptuous as vol
from homeassistant import bootstrap, core, loader
from homeassistant.config import async_hass_config_yaml
from homeassistant.helpers import config_validation as cv
from homeassistant.util import yaml as yaml_util

# Only start what the scenarios need: no discovery, no cloud, no frontend.
for _name in ("DEFAULT_INTEGRATIONS", "DEFAULT_INTEGRATIONS_RECOVERY_MODE"):
    if hasattr(bootstrap, _name):
        setattr(bootstrap, _name, set())

BLUEPRINT = "last_one_out/last_one_out.yaml"
BLUEPRINT_FILE = (
    Path(__file__).resolve().parent.parent / "blueprints" / "automation" / BLUEPRINT
)

AUTOMATION = "automation.last_one_out"
PANEL = "alarm_control_panel.house"
MOTION = "binary_sensor.motion"
STAY_HOME = "input_boolean.stay_home"

DELAY = 1.5  # countdown used by the scenarios, in seconds
MARGIN = 0.7  # enough for the automation to finish after the countdown

CONFIGURATION = """
homeassistant:
  name: Test house
  latitude: 48.0
  longitude: 2.0
  elevation: 0
  unit_system: metric
  time_zone: UTC
  internal_url: "http://localhost:{port}"
  external_url: "http://localhost:{port}"
http:
  server_host: 127.0.0.1
  server_port: {port}
person:
  - id: alice
    name: Alice
    device_trackers: [device_tracker.alice]
  - id: bob
    name: Bob
    device_trackers: [device_tracker.bob]
input_boolean:
  stay_home:
    name: Someone stays
    initial: false
alarm_control_panel:
  - platform: manual
    name: house
    code_arm_required: false
    arming_time: 0
    delay_time: 0
    trigger_time: 60
script:
  set_mode:
    sequence:
      - event: test_script_mode
        event_data:
          mode: "{{{{ mode }}}}"
      - action: alarm_control_panel.alarm_arm_away
        target:
          entity_id: alarm_control_panel.house
  stops_with_error:
    sequence:
      - stop: Something went wrong
        error: true
  false_condition:
    sequence:
      - condition: template
        value_template: "{{{{ false }}}}"
automation: !include automations.yaml
"""

DEFAULT_INPUTS = {
    "alarm_panel": PANEL,
    "people": ["person.alice", "person.bob"],
    "away_delay": DELAY / 60,
    "stay_home": [STAY_HOME],
    "activity_sensors": [MOTION],
    "simulation": False,
    "confirm_timeout": 1,
    "panel_wait": 3 / 60,
    "report_action": [
        {"event": "test_report", "event_data": {"outcome": "{{ outcome }}"}}
    ],
}

# Same fields as the real `logbook.log`, which would need a database.
LOGBOOK_SCHEMA = vol.Schema(
    {
        vol.Required("name"): cv.string,
        vol.Required("message"): cv.string,
        vol.Optional("domain"): cv.slug,
        vol.Optional("entity_id"): cv.entity_id,
    }
)


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class House:
    """The house, and a record of everything the blueprint did in it."""

    def __init__(self, config_dir: Path, blueprint: Path = BLUEPRINT_FILE) -> None:
        self.config_dir = config_dir
        self.blueprint = blueprint
        self.hass: core.HomeAssistant | None = None
        self.inputs: dict = {}
        self.arm_calls: list[str] = []
        self.disarm_calls: list[str] = []
        self.script_modes: list[str] = []
        self.reports: list[str] = []
        self.log: list[str] = []

    # ---- Starting and stopping ------------------------------------------

    async def start(self, alice="home", bob="home", **inputs) -> None:
        """Start Home Assistant. An input set to None keeps its default."""
        self.inputs = {
            key: value
            for key, value in (DEFAULT_INPUTS | inputs).items()
            if value is not None
        }
        self._write_config()

        hass = self.hass = core.HomeAssistant(str(self.config_dir))
        hass.config.skip_pip = True
        loader.async_setup(hass)
        self._record(hass)

        config = await async_hass_config_yaml(hass)
        self.move(alice=alice, bob=bob)
        self.set_state(MOTION, "off")
        assert await bootstrap.async_from_config_dict(config, hass)
        assert self.state("person.alice") is not None, "person did not load"
        assert self.state(AUTOMATION) == "on", "the blueprint did not load"
        await hass.async_start()
        await self.wait(0.2)

    async def stop(self) -> None:
        if self.hass:
            await self.hass.async_stop(force=True)
            self.hass = None

    async def reload_automations(self, **changed_inputs) -> None:
        self.inputs |= changed_inputs
        self._write_automations()
        await self.call("automation.reload")

    def _write_config(self) -> None:
        target = self.config_dir / "blueprints" / "automation" / BLUEPRINT
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(self.blueprint, target)
        (self.config_dir / "configuration.yaml").write_text(
            CONFIGURATION.format(port=_free_port()), encoding="utf-8"
        )
        self._write_automations()

    def _write_automations(self) -> None:
        automation = {
            "id": "last_one_out",
            "alias": "Last One Out",
            "use_blueprint": {"path": BLUEPRINT, "input": self.inputs},
        }
        (self.config_dir / "automations.yaml").write_text(
            yaml_util.dump([automation]), encoding="utf-8"
        )

    def _record(self, hass: core.HomeAssistant) -> None:
        """Record what happens, ignoring an instance that has been stopped."""

        @core.callback
        def on_log(call: core.ServiceCall) -> None:
            if hass is self.hass:
                self.log.append(call.data["message"])

        @core.callback
        def on_report(event: core.Event) -> None:
            if hass is self.hass:
                self.reports.append(event.data["outcome"])

        @core.callback
        def on_script(event: core.Event) -> None:
            if hass is self.hass:
                self.script_modes.append(event.data["mode"])

        @core.callback
        def on_call(event: core.Event) -> None:
            if hass is self.hass and event.data["domain"] == "alarm_control_panel":
                service = event.data["service"]
                calls = self.disarm_calls if "disarm" in service else self.arm_calls
                calls.append(service)

        hass.services.async_register("logbook", "log", on_log, schema=LOGBOOK_SCHEMA)
        hass.bus.async_listen("test_report", on_report)
        hass.bus.async_listen("test_script_mode", on_script)
        hass.bus.async_listen("call_service", on_call)

    # ---- Living in it ----------------------------------------------------

    async def wait(self, seconds: float) -> None:
        await asyncio.sleep(seconds)

    async def wait_countdown(self) -> None:
        """Wait until the countdown is over and the automation has finished."""
        await self.wait(DELAY + MARGIN)

    async def wait_most_of_countdown(self) -> None:
        await self.wait(DELAY - 0.5)

    def move(self, alice: str | None = None, bob: str | None = None) -> None:
        """Change where the trackers see people."""
        for name, state in (("alice", alice), ("bob", bob)):
            if state:
                self.set_state(f"device_tracker.{name}", state, source_type="router")

    def everyone_leaves(self) -> None:
        self.move(alice="not_home", bob="not_home")

    async def stay_home(self, on: bool) -> None:
        await self.call(
            f"input_boolean.turn_{'on' if on else 'off'}", entity_id=STAY_HOME
        )

    async def set_alarm(self, service: str) -> None:
        """Use the panel by hand: not counted as done by the blueprint."""
        await self.call(f"alarm_control_panel.{service}", entity_id=PANEL)
        self.arm_calls.clear()

    async def call(self, action: str, **data) -> None:
        domain, service = action.split(".")
        await self.hass.services.async_call(domain, service, data, blocking=True)

    def set_state(self, entity_id: str, state: str, **attributes) -> None:
        self.hass.states.async_set(entity_id, state, attributes)

    def state(self, entity_id: str) -> str | None:
        state = self.hass.states.get(entity_id)
        return state.state if state else None

    @property
    def panel(self) -> str | None:
        return self.state(PANEL)

    # ---- Checking --------------------------------------------------------

    def expect(self, arm_calls: int, reports: list[str], log_lines: int) -> None:
        """Check everything the blueprint has done since the start."""
        actual = (len(self.arm_calls), self.reports, len(self.log))
        expected = (arm_calls, reports, log_lines)
        assert actual == expected, (
            f"expected (arm calls, reports, log lines) {expected}, got {actual}; "
            f"log: {self.log}"
        )

    def expect_nothing(self) -> None:
        self.expect(arm_calls=0, reports=[], log_lines=0)
