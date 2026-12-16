"""Minimal Standard MIDI File reader. Pure Python, no third-party packages.

Camera Humanizer only needs the time (in seconds) and velocity of drum notes,
so this reader keeps exactly that: it parses the header, every track, the
complete tempo map, and returns the Note-On events. It handles running status,
SysEx, meta events, MIDI formats 0, 1 and 2, and both PPQN and SMPTE timing.

Blender does not ship a MIDI library, so a self-contained reader means MIDI
sync works on a fresh Blender install with nothing else to set up.
"""

from __future__ import annotations

import bisect
import struct
from dataclasses import dataclass
from typing import Iterable

DEFAULT_TEMPO_US_PER_QUARTER = 500_000  # 120 BPM, the MIDI default


class MidiFileError(Exception):
    """The file is not a MIDI file we can read. The message is user-facing."""


@dataclass(frozen=True)
class NoteOn:
    time_s: float
    channel: int   # 0..15
    note: int      # 0..127
    velocity: int  # 1..127


@dataclass(frozen=True)
class MidiData:
    notes: tuple[NoteOn, ...]
    duration_s: float

    def notes_in(self, pitches: Iterable[int]) -> list[NoteOn]:
        """Note-On events whose pitch is in ``pitches`` (any channel), by time."""
        wanted = frozenset(pitches)
        return [n for n in self.notes if n.note in wanted]


# ---------------------------------------------------------------------------
# Public entry points.
# ---------------------------------------------------------------------------

def read(path: str) -> MidiData:
    """Read a MIDI file from disk."""
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except FileNotFoundError as exc:
        raise MidiFileError(f"MIDI file not found: {path}") from exc
    except OSError as exc:
        raise MidiFileError(f"Could not open the MIDI file: {exc}") from exc
    return parse_bytes(raw)


def parse_bytes(raw: bytes) -> MidiData:
    """Parse the bytes of a Standard MIDI File."""
    pos = 0
    header = None
    tracks: list[bytes] = []
    while pos + 8 <= len(raw):
        chunk_id = raw[pos:pos + 4]
        (length,) = struct.unpack(">I", raw[pos + 4:pos + 8])
        body = raw[pos + 8:pos + 8 + length]
        if len(body) < length:
            raise MidiFileError("The MIDI file is truncated.")
        if chunk_id == b"MThd":
            header = body
        elif chunk_id == b"MTrk":
            tracks.append(body)
        # Any other chunk type is skipped, as the MIDI spec requires.
        pos += 8 + length

    if header is None or len(header) < 6:
        raise MidiFileError("This is not a Standard MIDI File (no MThd header).")

    _fmt, _ntracks, division = struct.unpack(">HHH", header[:6])

    events: list[tuple[int, int, int, int, int]] = []  # (tick, order, ch, note, vel)
    tempos: list[tuple[int, int]] = []                  # (tick, us per quarter)
    last_tick = 0
    order = 0
    for track in tracks:
        for tick, kind, a, b, c in _iter_track(track):
            order += 1
            last_tick = max(last_tick, tick)
            if kind == "tempo":
                tempos.append((tick, a))
            elif kind == "note_on":
                events.append((tick, order, a, b, c))

    to_seconds = _tick_converter(division, tempos)
    events.sort()
    notes = tuple(
        NoteOn(time_s=to_seconds(tick), channel=ch, note=note, velocity=vel)
        for tick, _order, ch, note, vel in events
    )
    return MidiData(notes=notes, duration_s=to_seconds(last_tick))


# ---------------------------------------------------------------------------
# Track parsing.
# ---------------------------------------------------------------------------

# Number of data bytes for each channel-message type (high nibble).
_DATA_LEN = {0x80: 2, 0x90: 2, 0xA0: 2, 0xB0: 2, 0xC0: 1, 0xD0: 1, 0xE0: 2}


def _read_vlq(data: bytes, pos: int) -> tuple[int, int]:
    """Read a MIDI variable-length quantity. Returns (value, new position)."""
    value = 0
    for _ in range(4):
        if pos >= len(data):
            raise MidiFileError("The MIDI file is truncated.")
        byte = data[pos]
        pos += 1
        value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80:
            return value, pos
    raise MidiFileError("The MIDI file is damaged (invalid length value).")


def _iter_track(data: bytes):
    """Yield ``(tick, kind, a, b, c)`` for the events Camera Humanizer uses.

    kind == "note_on": a = channel, b = note, c = velocity (> 0).
    kind == "tempo":   a = microseconds per quarter note.
    """
    pos = 0
    tick = 0
    running = 0
    n = len(data)
    while pos < n:
        delta, pos = _read_vlq(data, pos)
        tick += delta
        if pos >= n:
            break
        status = data[pos]
        if status == 0xFF:  # meta event
            if pos + 1 >= n:
                break
            meta_type = data[pos + 1]
            length, pos = _read_vlq(data, pos + 2)
            payload = data[pos:pos + length]
            pos += length
            if meta_type == 0x51 and len(payload) == 3:
                yield tick, "tempo", (payload[0] << 16) | (payload[1] << 8) | payload[2], 0, 0
            elif meta_type == 0x2F:  # end of track
                break
            continue
        if status in (0xF0, 0xF7):  # SysEx
            length, pos = _read_vlq(data, pos + 1)
            pos += length
            # Running status is kept on purpose: some writers rely on it
            # after SysEx / meta events, and valid files never depend on
            # it being cleared.
            continue
        if status & 0x80:
            running = status
            pos += 1
        elif not running:
            raise MidiFileError("The MIDI file is damaged (data byte without status).")
        kind = running & 0xF0
        if kind == 0xF0:
            # System common / real-time messages are not allowed in files with
            # data; skip the single status byte.
            running = 0
            continue
        size = _DATA_LEN[kind]
        if pos + size > n:
            raise MidiFileError("The MIDI file is truncated.")
        if kind == 0x90 and data[pos + 1] > 0:
            yield tick, "note_on", running & 0x0F, data[pos], data[pos + 1]
        pos += size


# ---------------------------------------------------------------------------
# Ticks -> seconds.
# ---------------------------------------------------------------------------

def _tick_converter(division: int, tempos: list[tuple[int, int]]):
    """Return a function that converts an absolute tick to seconds."""
    if division & 0x8000:
        # SMPTE timing: -frames_per_second in the high byte, ticks per frame
        # in the low byte. Tempo events do not apply.
        fps_code = (division >> 8) & 0xFF
        fps = 256 - fps_code
        fps = 29.97 if fps == 29 else float(fps)
        ticks_per_frame = division & 0xFF
        if fps <= 0 or ticks_per_frame <= 0:
            raise MidiFileError("The MIDI file uses an unsupported time format.")
        return lambda tick: tick / (fps * ticks_per_frame)

    ppq = division
    if ppq <= 0:
        raise MidiFileError("The MIDI file uses an unsupported time format.")

    # Build segments: (start_tick, start_seconds, us_per_quarter). When two
    # tempo events share a tick, the last one wins.
    by_tick: dict[int, int] = {}
    for tick, tempo in sorted(tempos, key=lambda x: x[0]):
        if tempo > 0:
            by_tick[tick] = tempo
    seg_ticks = [0]
    seg_secs = [0.0]
    seg_tempo = [by_tick.pop(0, DEFAULT_TEMPO_US_PER_QUARTER)]
    for tick in sorted(by_tick):
        secs = seg_secs[-1] + (tick - seg_ticks[-1]) * seg_tempo[-1] / (ppq * 1_000_000)
        seg_ticks.append(tick)
        seg_secs.append(secs)
        seg_tempo.append(by_tick[tick])

    def to_seconds(tick: int) -> float:
        i = bisect.bisect_right(seg_ticks, tick) - 1
        return seg_secs[i] + (tick - seg_ticks[i]) * seg_tempo[i] / (ppq * 1_000_000)

    return to_seconds
