"""Constants for the Phonak integration."""

from datetime import timedelta

DOMAIN = "phonak"

CONF_WEBHOOK_ID = "webhook_id"

SIDE_RIGHT = "right"
SIDE_LEFT = "left"
SIDES = (SIDE_RIGHT, SIDE_LEFT)
SIDE_NAMES = {SIDE_RIGHT: "Right hearing aid", SIDE_LEFT: "Left hearing aid"}

# The phone app reports this often when it has nothing to do; it is "connected"
# while its last check-in is younger than this.
PHONE_TIMEOUT = timedelta(minutes=3)

# Commands the phone hasn't picked up by then are dropped (the aids or the
# phone are out of reach, and a stale volume change would only surprise).
COMMAND_TIMEOUT = timedelta(minutes=10)

# Unitron: controls stay locked while a change is on its way (the aid accepts
# only one change per bridge session), at most this long.
BUSY_TIMEOUT = timedelta(seconds=75)
MAX_RETRIES = 2  # Unitron: retry a failed change (e.g. "Disconnected (status 147)") this often

DEFAULT_MANUFACTURER = "Sonova (Unitron)"

# Program ids of one Unitron fitting, read from the aid after picking each
# program in the Unitron Remote Plus app (ids are per fitting: yours may differ, see
# README). Order as in the Unitron Remote Plus app. Switching is a direct write of 0x00b0,
# which needs the Unitron Bridge app from this repository.
PROGRAM_AUTOMATIC = 0x00
PROGRAM_STREAMING = 0x07  # Phonak: entered by the aid itself while audio is streamed
PROGRAM_STREAMING_UNITRON = 0x04  # Unitron: entered by the aid itself while the phone streams audio
PROGRAM_NAMES = {
    PROGRAM_AUTOMATIC: "Automatic",
    0x21: "Restaurant",
    0x1E: "Television",
    0x1F: "Transportation",
    0x23: "Outdoors",
    0x20: "Live Music",
    0x22: "Café",
    PROGRAM_STREAMING_UNITRON: "Streaming from phone",  # not selectable
}

# 0 is the fitted default (the middle of the myPhonak slider). Limited to what
# myPhonak itself was seen sending (-3..+2): the aid's real range hasn't been
# probed, and a too-loud setting is a hearing risk. The phone app clamps to the
# same range. Widen only once the aid's range is confirmed.
MIN_VOLUME = -3
MAX_VOLUME = 2

# Commands for the phone app: "action" -> the AidState attribute it changes.
ACTION_VOLUME = "volume"  # value: s8 level, this ear only
ACTION_PROGRAM = "program"  # value: program id
ACTION_MUTE = "mute"  # value: bool
ACTION_AUTO_ON = "auto_on"  # value: bool
ACTION_TAP_CONTROL = "tap_control"  # value: bool, this ear only
ACTION_STREAMING = "streaming"  # device: paired address, value: bool
ACTION_REFRESH = "refresh"  # read the aids now
ACTION_SOUND = "sound"  # Unitron: value 0 Normal, 1 Comfort, 2 Clarity
ACTION_ATTRIBUTES = {
    ACTION_VOLUME: "volume",
    ACTION_PROGRAM: "program",
    ACTION_MUTE: "muted",
    ACTION_AUTO_ON: "auto_on",
    ACTION_TAP_CONTROL: "tap_control",
    ACTION_SOUND: "sound",
}

# Unitron sound mode of the Automatic program. Write-only: the aid doesn't report
# it, so Home Assistant shows the last one set (kept across restarts).
SOUND_NAMES = {0: "Normal", 1: "Comfort", 2: "Clarity"}
