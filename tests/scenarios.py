"""What can happen in a house, and what the blueprint must do about it.

Every function named `test_*` receives a new `House`. After each of them the
runner also checks that the alarm was never disarmed.
"""

from homeassistant.exceptions import HomeAssistantError

from house import AUTOMATION, DELAY, MOTION, PANEL, House

ARM_WITH_SCRIPT = [{"action": "script.set_mode", "data": {"mode": "away"}}]


# ---- Leaving and coming back ---------------------------------------------


async def test_arms_after_the_last_person_leaves(house: House):
    await house.start()
    house.move(alice="not_home")
    await house.wait_countdown()
    house.expect_nothing()

    house.move(bob="not_home")
    await house.wait_most_of_countdown()
    house.expect_nothing()
    await house.wait(1.2)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)
    assert house.panel == "armed_away"


async def test_real_one_minute_delay(house: House):
    await house.start(away_delay=1)
    house.everyone_leaves()
    await house.wait(58)
    house.expect_nothing()
    await house.wait(3)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


async def test_return_during_countdown(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait_most_of_countdown()
    house.move(alice="home")
    await house.wait_countdown()
    house.expect_nothing()

    house.move(alice="not_home")
    await house.wait_most_of_countdown()
    house.expect_nothing()
    await house.wait(1.2)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


async def test_return_after_arming_does_not_disarm(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait_countdown()
    house.move(alice="home", bob="home")
    await house.wait_countdown()
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)
    assert house.panel == "armed_away"


async def test_unstable_gps(house: House):
    await house.start()
    house.move(alice="not_home")
    for _ in range(4):
        house.move(bob="not_home")
        await house.wait(0.6)
        house.move(bob="home")
        await house.wait(0.3)
    await house.wait_countdown()
    house.expect_nothing()


async def test_another_zone_counts_as_away(house: House):
    await house.start()
    house.set_state(
        "device_tracker.alice",
        "Work",
        source_type="gps",
        latitude=48.5,
        longitude=2.5,
        gps_accuracy=10,
    )
    house.move(bob="not_home")
    await house.wait_countdown()
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


async def test_remote_disarm_is_respected(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait_countdown()
    house.set_state(PANEL, "disarmed")
    await house.wait(2 * DELAY + 1)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


# ---- Simulation ----------------------------------------------------------


async def test_simulation_is_the_default(house: House):
    await house.start(simulation=None)
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=["simulated"], log_lines=1)
    assert house.panel == "disarmed"


async def test_simulation_does_not_run_a_custom_action(house: House):
    await house.start(simulation=True, arm_action=ARM_WITH_SCRIPT)
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=["simulated"], log_lines=1)
    assert not house.script_modes


async def test_only_required_inputs(house: House):
    await house.start(
        stay_home=None,
        activity_sensors=None,
        simulation=None,
        confirm_timeout=None,
        panel_wait=None,
        report_action=None,
    )
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=1)
    assert house.log[0].startswith("[Simulation]")


# ---- Unknown locations ---------------------------------------------------


async def test_phone_frozen_at_home(house: House):
    await house.start()
    house.move(alice="not_home")
    await house.wait_countdown()
    house.expect_nothing()


async def test_tracker_unavailable(house: House):
    await house.start()
    house.move(alice="not_home", bob="unavailable")
    await house.wait_countdown()
    assert house.state("person.bob") == "unknown"
    house.expect(arm_calls=0, reports=["uncertain"], log_lines=1)
    assert "Bob" in house.log[0]

    house.move(bob="not_home")
    await house.wait_countdown()
    house.expect(arm_calls=1, reports=["uncertain", "armed"], log_lines=2)


async def test_short_tracker_drop_restarts_the_countdown(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait_most_of_countdown()
    house.move(bob="unknown")
    await house.wait(0.3)
    house.move(bob="not_home")
    await house.wait_most_of_countdown()
    house.expect_nothing()
    await house.wait(1.2)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


async def test_deleted_person(house: House):
    await house.start(people=["person.alice", "person.deleted"])
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=["uncertain"], log_lines=1)


async def test_nobody_selected(house: House):
    await house.start(people=[])
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect_nothing()


# ---- Somebody stays home -------------------------------------------------


async def test_switch_on_blocks_until_turned_off(house: House):
    await house.start()
    await house.stay_home(True)
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=1)
    assert "Someone stays is on" in house.log[0]

    await house.stay_home(False)
    await house.wait_most_of_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=1)
    await house.wait(1.2)
    house.expect(arm_calls=1, reports=["armed"], log_lines=2)


async def test_switch_turned_on_during_countdown(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait_most_of_countdown()
    await house.stay_home(True)
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=1)


async def test_missing_switch_blocks(house: House):
    await house.start(stay_home=["input_boolean.deleted"])
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=1)


async def test_activity_inside_restarts_the_countdown(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait_most_of_countdown()
    house.set_state(MOTION, "on")
    await house.wait(DELAY)
    house.expect(arm_calls=0, reports=[], log_lines=1)
    assert "activity" in house.log[0]

    house.set_state(MOTION, "off")
    await house.wait_most_of_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=1)
    await house.wait(1.2)
    house.expect(arm_calls=1, reports=["armed"], log_lines=2)


async def test_unavailable_motion_sensor_is_ignored(house: House):
    await house.start()
    house.set_state(MOTION, "unavailable")
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


# ---- State of the panel --------------------------------------------------


async def test_already_armed_away(house: House):
    await house.start()
    await house.set_alarm("alarm_arm_away")
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=1)


async def test_armed_home_is_left_alone_by_default(house: House):
    await house.start()
    await house.set_alarm("alarm_arm_home")
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=1)
    assert house.panel == "armed_home"


async def test_armed_home_when_allowed(house: House):
    await house.start(arm_from=["disarmed", "armed_home"])
    await house.set_alarm("alarm_arm_home")
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)
    assert house.panel == "armed_away"


async def test_triggered_alarm_is_left_alone(house: House):
    await house.start()
    await house.set_alarm("alarm_trigger")
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=1)
    assert house.panel == "triggered"


async def test_busy_panel_is_left_alone(house: House):
    await house.start()
    for state in ("triggered", "pending", "arming", "disarming"):
        house.move(alice="home", bob="home")
        house.set_state(PANEL, state)
        await house.wait(0.1)
        house.everyone_leaves()
        await house.wait_countdown()
    house.expect(arm_calls=0, reports=[], log_lines=4)


async def test_unavailable_panel_comes_back(house: House):
    await house.start()
    house.set_state(PANEL, "unavailable")
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect_nothing()

    house.set_state(PANEL, "disarmed")
    await house.wait(0.5)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


async def test_unavailable_panel_stays_away(house: House):
    await house.start()
    house.set_state(PANEL, "unavailable")
    house.everyone_leaves()
    await house.wait_countdown()
    await house.wait(3)
    house.expect(arm_calls=0, reports=["failed"], log_lines=1)


async def test_return_while_waiting_for_the_panel(house: House):
    await house.start()
    house.set_state(PANEL, "unavailable")
    house.everyone_leaves()
    await house.wait_countdown()
    house.move(alice="home")
    await house.wait(0.3)
    house.set_state(PANEL, "disarmed")
    await house.wait(3)
    house.expect_nothing()


# ---- Arming action -------------------------------------------------------


async def test_custom_script(house: House):
    await house.start(arm_action=ARM_WITH_SCRIPT)
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)
    assert house.script_modes == ["away"]


async def _expect_failure(house: House, arm_action: list) -> None:
    await house.start(arm_action=arm_action)
    house.everyone_leaves()
    await house.wait_countdown()
    await house.wait(1)
    house.expect(arm_calls=0, reports=["failed"], log_lines=1)


async def test_action_that_does_not_arm(house: House):
    await _expect_failure(house, [{"event": "nothing_happens"}])


async def test_action_with_a_false_condition(house: House):
    condition = {"condition": "template", "value_template": "{{ false }}"}
    await _expect_failure(house, [condition])


async def test_script_that_stops_with_an_error(house: House):
    await _expect_failure(house, [{"action": "script.stops_with_error"}])


async def test_script_with_a_false_condition(house: House):
    await _expect_failure(house, [{"action": "script.false_condition"}])


async def test_action_that_raises_an_error(house: House):
    async def fail(call):
        raise HomeAssistantError("the alarm cannot be reached")

    await house.start(arm_action=[{"action": "test.fail"}])
    house.hass.services.async_register("test", "fail", fail)
    house.everyone_leaves()
    await house.wait_countdown()
    await house.wait(1)
    house.expect(arm_calls=0, reports=["failed"], log_lines=1)


async def _expect_silent_end(house: House, arm_action: list) -> None:
    """Known limit, described in the README: the run ends without a report."""
    await house.start(arm_action=arm_action)
    house.everyone_leaves()
    await house.wait_countdown()
    await house.wait(1)
    house.expect_nothing()
    assert house.panel == "disarmed"


async def test_action_that_does_not_exist(house: House):
    await _expect_silent_end(house, [{"action": "script.does_not_exist"}])


async def test_action_with_an_inline_stop(house: House):
    await _expect_silent_end(house, [{"stop": "Not today", "error": True}])


# ---- Restarts and reloads ------------------------------------------------


async def test_restart_during_countdown(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait(0.3)
    await house.stop()

    await house.start(alice="not_home", bob="not_home")
    await house.wait(DELAY - 0.7)
    house.expect_nothing()
    await house.wait(1.5)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


async def test_restart_with_late_trackers(house: House):
    await house.start(alice="unavailable", bob="unavailable")
    await house.wait(0.5)
    house.everyone_leaves()
    await house.wait_most_of_countdown()
    house.expect_nothing()
    await house.wait(1.5)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


async def test_restart_with_a_tracker_that_stays_away(house: House):
    await house.start(alice="not_home", bob="unavailable")
    await house.wait_countdown()
    house.expect(arm_calls=0, reports=["uncertain"], log_lines=1)


async def test_restart_with_somebody_home(house: House):
    await house.start(alice="not_home", bob="home")
    await house.wait_countdown()
    house.expect_nothing()


async def test_return_during_the_countdown_after_a_restart(house: House):
    await house.start(alice="not_home", bob="not_home")
    await house.wait(0.5)
    house.move(alice="home")
    await house.wait_countdown()
    house.expect_nothing()


async def test_switch_turned_on_after_a_restart(house: House):
    await house.start(alice="not_home", bob="not_home")
    await house.stay_home(True)
    await house.wait_countdown()
    house.expect_nothing()


async def test_check_after_restart_disabled(house: House):
    await house.start(alice="not_home", bob="not_home", check_after_restart=False)
    await house.wait_countdown()
    house.expect_nothing()


async def test_automation_changed_during_countdown(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait(0.7)
    await house.reload_automations(confirm_timeout=2)
    await house.wait_most_of_countdown()
    house.expect_nothing()
    await house.wait(1.2)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


async def test_reload_caused_by_another_automation(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait_countdown()
    house.set_state(PANEL, "disarmed")
    await house.wait(31)  # the blueprint ignores reloads after 30 seconds
    await house.reload_automations()
    await house.wait(2 * DELAY)
    house.expect(arm_calls=1, reports=["armed"], log_lines=1)


# ---- Other ---------------------------------------------------------------


async def test_run_button_does_nothing(house: House):
    await house.start()
    house.everyone_leaves()
    await house.wait(0.2)
    await house.call("automation.trigger", entity_id=AUTOMATION)
    await house.wait(0.3)
    house.expect_nothing()


async def test_reports_can_be_filtered(house: House):
    await house.start(report_on=["failed"])
    house.everyone_leaves()
    await house.wait_countdown()
    house.expect(arm_calls=1, reports=[], log_lines=1)
