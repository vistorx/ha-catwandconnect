"""Switches: the Play session, the Schedule and Automatic sessions."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import CatWandConnectConfigEntry
from .api import Refused, RobotError, RobotState
from .const import DOMAIN
from .entity import CatWandConnectEntity, command_error

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 0

PLAY_SESSION = SwitchEntityDescription(key="play_session", translation_key="play_session")


@dataclass(frozen=True, kw_only=True)
class ScheduleSwitchDescription(SwitchEntityDescription):
    """A switch of the Schedule: its field in PUT /api/schedule and in the state."""

    field: str
    is_on: Callable[[RobotState], bool | None]


SCHEDULE_SWITCHES = (
    ScheduleSwitchDescription(
        key="schedule",
        translation_key="schedule",
        field="enabled",
        is_on=lambda state: state.schedule_on,
    ),
    ScheduleSwitchDescription(
        key="automatic_sessions",
        translation_key="automatic_sessions",
        field="automatic",
        is_on=lambda state: state.automatic_on,
    ),
)

# Why the robot refuses to start a Play session (409), and the message shown.
_REFUSALS = {"not_calibrated": "play_not_calibrated", "busy": "play_busy"}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CatWandConnectConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the Play session switch, and the Schedule's if the firmware has it."""
    live = entry.runtime_data
    entities: list[SwitchEntity] = [PlaySessionSwitch(live, PLAY_SESSION)]
    if live.has_schedule:
        entities += [ScheduleSwitch(live, each) for each in SCHEDULE_SWITCHES]
    async_add_entities(entities)


class PlaySessionSwitch(CatWandConnectEntity, SwitchEntity):
    """Starts and stops a Play session; on while the activity is playing."""

    _platform_domain = "switch"

    @property
    def is_on(self) -> bool | None:
        """On during a Play session."""
        state = self.live.state
        return state.activity == "playing" if state else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Start a Play session for the Session duration."""
        try:
            await self.live.client.play("start")
        except Refused as err:
            if err.code not in _REFUSALS:
                raise command_error(err) from err
            # The switch stays off: the robot pushes no change.
            _LOGGER.warning(
                "%s refused to start a Play session: %s",
                self.live.entry.title,
                err.code,
            )
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=_REFUSALS[err.code]
            ) from err
        except RobotError as err:
            raise command_error(err) from err

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Stop the Play session; the robot Stows."""
        await self._command(self.live.client.play("stop"))


class ScheduleSwitch(CatWandConnectEntity, SwitchEntity):
    """Schedule or Automatic sessions; the Time slots stay as they are."""

    _platform_domain = "switch"
    entity_description: ScheduleSwitchDescription

    @property
    def is_on(self) -> bool | None:
        """The robot's own switch."""
        state = self.live.state
        return self.entity_description.is_on(state) if state else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn it on in the robot."""
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn it off in the robot."""
        await self._set(False)

    async def _set(self, on: bool) -> None:
        await self._command(self.live.client.update_schedule({self.entity_description.field: on}))
