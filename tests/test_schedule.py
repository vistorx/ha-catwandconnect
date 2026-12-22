"""The robot's Schedule: its two switches, the Next Play session and local time.

vistorx/CatWandConnect#176. The slots are set on the robot's page; Home
Assistant shows when the next one starts, pauses them, and gives the robot the
time with its zone's offsets for the years to come.
"""

from __future__ import annotations

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from custom_components.catwandconnect import live
from custom_components.catwandconnect.zone import MAX_OFFSETS, zone_offsets

from .common import (
    ACTIVITY,
    AUTOMATIC_SESSIONS,
    NEXT_PLAY_SESSION,
    PLAY_SESSION,
    SCHEDULE,
    SESSIONS_TODAY,
    set_up,
    state_of,
    until,
)
from .fake_robot import FakeRobot

FRIDAY_18H = 1792771200  # 2026-10-23 18:00 in Paris


@pytest.fixture(autouse=True)
def fast_reconnect(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reconnect within milliseconds instead of seconds."""
    monkeypatch.setattr(live, "RECONNECT_DELAYS", (0.01, 0.02, 0.05))


async def turn(hass: HomeAssistant, entity_id: str, on: bool) -> None:
    service = "turn_on" if on else "turn_off"
    await hass.services.async_call("switch", service, {"entity_id": entity_id}, blocking=True)


# --- Next Play session --------------------------------------------------------


async def test_next_play_session_is_a_timestamp(hass: HomeAssistant, robot: FakeRobot) -> None:
    robot.next_play = FRIDAY_18H
    await set_up(hass, robot)
    await until(lambda: state_of(hass, NEXT_PLAY_SESSION) == "2026-10-23T16:00:00+00:00")
    attributes = hass.states.get(NEXT_PLAY_SESSION).attributes
    assert attributes["device_class"] == "timestamp"
    assert attributes["friendly_name"] == "CatWandConnect Next Play session"


async def test_next_play_session_is_unknown_when_nothing_will_start(
    hass: HomeAssistant, robot: FakeRobot
) -> None:
    await set_up(hass, robot)
    assert state_of(hass, NEXT_PLAY_SESSION) == STATE_UNKNOWN
    robot.next_play = FRIDAY_18H
    await robot.push_state()
    await until(lambda: state_of(hass, NEXT_PLAY_SESSION) != STATE_UNKNOWN)
    await turn(hass, SCHEDULE, False)
    await until(lambda: state_of(hass, NEXT_PLAY_SESSION) == STATE_UNKNOWN)


# --- Switches -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("entity_id", "field"), [(SCHEDULE, "enabled"), (AUTOMATIC_SESSIONS, "automatic")]
)
async def test_a_switch_changes_only_its_own_setting(
    hass: HomeAssistant, robot: FakeRobot, entity_id: str, field: str
) -> None:
    await set_up(hass, robot)
    assert state_of(hass, entity_id) == STATE_ON
    await turn(hass, entity_id, False)
    assert robot.commands[-1] == ("PUT", "/api/schedule", {field: False}, False)
    await until(lambda: state_of(hass, entity_id) == STATE_OFF)
    others = {SCHEDULE, AUTOMATIC_SESSIONS} - {entity_id}
    assert {state_of(hass, other) for other in others} == {STATE_ON}
    await turn(hass, entity_id, True)
    assert robot.commands[-1] == ("PUT", "/api/schedule", {field: True}, False)
    await until(lambda: state_of(hass, entity_id) == STATE_ON)


async def test_switches_follow_the_robot_s_page(hass: HomeAssistant, robot: FakeRobot) -> None:
    await set_up(hass, robot)
    robot.schedule_enabled = False
    robot.automatic = False
    await robot.push_state()
    await until(lambda: state_of(hass, SCHEDULE) == STATE_OFF)
    assert state_of(hass, AUTOMATIC_SESSIONS) == STATE_OFF


@pytest.mark.parametrize("robot_config", [{"pin": "1234"}])
async def test_a_switch_unlocks_with_the_stored_pin(hass: HomeAssistant, robot: FakeRobot) -> None:
    await set_up(hass, robot, pin="1234")
    await turn(hass, SCHEDULE, False)
    assert robot.commands[-1] == ("PUT", "/api/schedule", {"enabled": False}, True)
    assert robot.schedule_enabled is False


async def test_a_switch_says_when_the_robot_is_gone(hass: HomeAssistant, robot: FakeRobot) -> None:
    await set_up(hass, robot)
    robot.offline = True
    with pytest.raises(HomeAssistantError):
        await turn(hass, SCHEDULE, False)
    robot.offline = False


async def test_entities_go_unavailable_with_the_robot(hass: HomeAssistant, robot: FakeRobot) -> None:
    await set_up(hass, robot)
    await robot.go_offline()
    await until(lambda: state_of(hass, SCHEDULE) == STATE_UNAVAILABLE)
    assert state_of(hass, NEXT_PLAY_SESSION) == STATE_UNAVAILABLE


# --- Older firmware -------------------------------------------------------------


@pytest.mark.parametrize("robot_config", [{"schedule": False}])
async def test_firmware_without_the_schedule_gets_none_of_them(
    hass: HomeAssistant, robot: FakeRobot
) -> None:
    entry = await set_up(hass, robot)
    ids = {e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)}
    assert not ids & {SCHEDULE, AUTOMATIC_SESSIONS, NEXT_PLAY_SESSION}
    assert {PLAY_SESSION, SESSIONS_TODAY} <= ids
    assert state_of(hass, ACTIVITY) == "idle"


@pytest.mark.parametrize("robot_config", [{"schedule": False}, {"schedule": False, "journal": False}])
async def test_entities_appear_once_the_firmware_has_the_schedule(
    hass: HomeAssistant, robot: FakeRobot
) -> None:
    await set_up(hass, robot)
    robot.schedule = True  # updated
    robot.journal = True
    await robot.disconnect()
    await until(lambda: state_of(hass, SCHEDULE) == STATE_ON, timeout=10)


# --- Local time ---------------------------------------------------------------------


async def test_the_time_comes_with_the_zone_s_offsets(hass: HomeAssistant, robot: FakeRobot) -> None:
    await hass.config.async_update(time_zone="Europe/Paris")
    await set_up(hass, robot)
    await until(lambda: robot.clock is not None)
    offsets = robot.clock["offsets"]
    assert len(offsets) == MAX_OFFSETS
    assert {offset for _, offset in offsets} == {60, 120}


def test_offsets_have_each_summer_time_change_to_the_second() -> None:
    offsets = zone_offsets(ZoneInfo("Europe/Paris"), FRIDAY_18H)
    assert offsets[0][0] < FRIDAY_18H
    assert offsets[0][1] == 120
    assert offsets[1] == [int(datetime(2026, 10, 25, 1, tzinfo=UTC).timestamp()), 60]
    assert offsets[2] == [int(datetime(2027, 3, 28, 1, tzinfo=UTC).timestamp()), 120]
    assert len(offsets) == MAX_OFFSETS


def test_offsets_of_other_zones() -> None:
    assert zone_offsets(ZoneInfo("UTC"), FRIDAY_18H)[0][1] == 0
    assert len(zone_offsets(ZoneInfo("Asia/Kolkata"), FRIDAY_18H)) == 1
    assert zone_offsets(ZoneInfo("Asia/Kolkata"), FRIDAY_18H)[0][1] == 330
    # Half an hour of summer time, changing at 15:00 and 15:30 UTC.
    lord_howe = zone_offsets(ZoneInfo("Australia/Lord_Howe"), FRIDAY_18H)
    assert [offset for _, offset in lord_howe[:3]] == [660, 630, 660]
    assert lord_howe[1][0] == int(datetime(2027, 4, 3, 15, tzinfo=UTC).timestamp())
