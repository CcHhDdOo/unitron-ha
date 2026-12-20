"""Hearing program selector for Phonak hearing aids."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import (
    ACTION_PROGRAM,
    ACTION_SOUND,
    PROGRAM_AUTOMATIC,
    PROGRAM_NAMES,
    PROGRAM_STREAMING,
    PROGRAM_STREAMING_UNITRON,
    SIDES,
    SOUND_NAMES,
)
from .coordinator import AidState, PhonakConfigEntry
from .entity import PhonakEntity

# Programs that can be picked; the streaming programs are entered by the aid itself.
SELECTABLE = {
    pid: name for pid, name in PROGRAM_NAMES.items()
    if pid not in (PROGRAM_STREAMING, PROGRAM_STREAMING_UNITRON)
}
BY_NAME = {name: pid for pid, name in SELECTABLE.items()}


def program_name(program: int) -> str:
    return PROGRAM_NAMES.get(program, f"Program {program:#04x}")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PhonakConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(PhonakProgram(coordinator, side, "program") for side in SIDES)
    async_add_entities(PhonakSound(coordinator, side, "sound") for side in SIDES)


class PhonakProgram(PhonakEntity, SelectEntity):
    """Active hearing program. Changing it switches both aids, like myPhonak."""

    _lock_while_busy = True

    @property
    def current_option(self) -> str | None:
        data = self.aid
        return program_name(data.program) if data and data.program is not None else None

    @property
    def options(self) -> list[str]:
        options = list(SELECTABLE.values())
        # Show programs we can't select (streaming, unknown ids) while they're active.
        if (current := self.current_option) is not None and current not in options:
            options.append(current)
        return options

    async def async_select_option(self, option: str) -> None:
        if (program := BY_NAME.get(option)) is None:
            raise HomeAssistantError(f"{option} can't be selected; the hearing aid enters it itself")

        def update(data: AidState) -> None:
            data.program = program

        self.send(ACTION_PROGRAM, program, both=True, apply=update)


class PhonakSound(PhonakEntity, SelectEntity, RestoreEntity):
    """Unitron sound mode (Normal / Comfort / Clarity) of the Automatic program.

    The aid doesn't report it, so this shows the last mode set, restored after a
    restart. The aid keeps it when you switch programs and come back.
    """

    _lock_while_busy = True
    _attr_options = list(SOUND_NAMES.values())
    _restored: str | None = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        # Show the last mode set again after a restart.
        if (last := await self.async_get_last_state()) and last.state in SOUND_NAMES.values():
            self._restored = last.state

    @property
    def current_option(self) -> str | None:
        data = self.aid
        if data and data.sound is not None:
            return SOUND_NAMES.get(data.sound)
        return self._restored

    async def async_select_option(self, option: str) -> None:
        mode = next((m for m, name in SOUND_NAMES.items() if name == option), None)
        if mode is None:
            raise HomeAssistantError(f"Unknown sound mode {option}")
        if (data := self.aid) is not None and data.program not in (None, PROGRAM_AUTOMATIC):
            # Unitron Remote Plus offers the sound modes only in the Automatic program.
            raise HomeAssistantError("The sound can only be changed in the Automatic program")

        def update(data: AidState) -> None:
            data.sound = mode

        self.send(ACTION_SOUND, mode, both=True, apply=update)
