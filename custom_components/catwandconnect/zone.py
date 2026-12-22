"""The robot's local time: a time zone's UTC offsets for the years to come.

The robot has no time zone rules: whoever sets its clock works the offsets out
(CatWandConnect ADR 0017), so its Schedule stays right across summer-time
changes.
"""

from __future__ import annotations

from datetime import UTC, datetime, tzinfo

# The most pairs the robot takes: more than five years of summer time.
MAX_OFFSETS = 12

_DAY = 86400
_HORIZON = 6 * 365 * _DAY
# Shorter than any stay at an offset (Morocco's Ramadan: 5 weeks).
_STEP = 28 * _DAY
# Zones change on a quarter of an hour.
_GRAIN = 900


def _offset(zone: tzinfo, epoch: int) -> int:
    offset = datetime.fromtimestamp(epoch, UTC).astimezone(zone).utcoffset()
    return int(offset.total_seconds() // 60) if offset is not None else 0


def zone_offsets(zone: tzinfo, now: int) -> list[list[int]]:
    """``[[from, offset], ...]``: minutes east of UTC from last week on."""
    at = now // _GRAIN * _GRAIN - 7 * _DAY
    offsets = [[at, _offset(zone, at)]]
    end = now + _HORIZON
    while at < end and len(offsets) < MAX_OFFSETS:
        before = offsets[-1][1]
        if _offset(zone, at + _STEP) != before:
            low, high = at, at + _STEP  # still the old offset, already another
            while high - low > _GRAIN:
                middle = low + (high - low) // _GRAIN // 2 * _GRAIN
                if _offset(zone, middle) == before:
                    low = middle
                else:
                    high = middle
            offsets.append([high, _offset(zone, high)])
        at += _STEP
    return offsets
