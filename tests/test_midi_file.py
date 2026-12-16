"""Tests for the dependency-free MIDI reader."""

from __future__ import annotations

import struct

import pytest

from camera_humanizer import midi_file


def _vlq(value: int) -> bytes:
    out = [value & 0x7F]
    value >>= 7
    while value:
        out.append(0x80 | (value & 0x7F))
        value >>= 7
    return bytes(reversed(out))


def _track(events: list[tuple[int, bytes]]) -> bytes:
    body = b"".join(_vlq(delta) + data for delta, data in events)
    body += _vlq(0) + b"\xFF\x2F\x00"
    return b"MTrk" + struct.pack(">I", len(body)) + body


def _smf(tracks: list[bytes], fmt: int = 1, division: int = 480) -> bytes:
    header = b"MThd" + struct.pack(">IHHH", 6, fmt, len(tracks), division)
    return header + b"".join(tracks)


def _tempo(bpm: float) -> bytes:
    us = round(60_000_000 / bpm)
    return b"\xFF\x51\x03" + us.to_bytes(3, "big")


def test_default_tempo_is_120_bpm():
    raw = _smf([_track([(0, b"\x99\x24\x64"), (480, b"\x99\x24\x50")])], fmt=0)
    data = midi_file.parse_bytes(raw)
    assert [round(n.time_s, 6) for n in data.notes] == [0.0, 0.5]
    assert [n.velocity for n in data.notes] == [100, 80]
    assert data.notes[0].channel == 9 and data.notes[0].note == 36


def test_tempo_map_from_conductor_track():
    conductor = _track([(0, _tempo(60)), (960, _tempo(120))])
    drums = _track([(480, b"\x99\x24\x64"), (960, b"\x99\x24\x64")])
    data = midi_file.parse_bytes(_smf([conductor, drums]))
    # 480 ticks at 60 BPM = 1 s; tempo changes at tick 960 (2 s);
    # tick 1440 = 2 s + 480 ticks at 120 BPM = 2.5 s.
    assert [round(n.time_s, 6) for n in data.notes] == [1.0, 2.5]


def test_running_status_and_note_on_velocity_zero():
    # Note-on, then running-status note-on with velocity 0 (= note off),
    # then another running-status note-on.
    events = [(0, b"\x90\x23\x7F"), (240, b"\x23\x00"), (240, b"\x24\x40")]
    data = midi_file.parse_bytes(_smf([_track(events)], fmt=0))
    assert [(n.note, n.velocity) for n in data.notes] == [(35, 127), (36, 64)]


def test_sysex_and_meta_events_are_skipped():
    events = [
        (0, b"\xF0\x03\x7E\x7F\xF7"),
        (0, b"\xFF\x03\x05Drums"),
        (0, b"\x99\x24\x64"),
        (10, b"\xB0\x07\x64"),
        (10, b"\xC0\x05"),
    ]
    data = midi_file.parse_bytes(_smf([_track(events)], fmt=0))
    assert [n.note for n in data.notes] == [36]


def test_notes_in_filters_pitches_on_any_channel():
    events = [(0, b"\x99\x24\x64"), (0, b"\x90\x23\x64"), (0, b"\x99\x26\x64")]
    data = midi_file.parse_bytes(_smf([_track(events)], fmt=0))
    assert sorted(n.note for n in data.notes_in({35, 36})) == [35, 36]


def test_smpte_timing():
    # 25 fps, 40 ticks per frame -> 1000 ticks per second.
    division = ((256 - 25) << 8) | 40
    data = midi_file.parse_bytes(_smf([_track([(500, b"\x99\x24\x64")])], fmt=0, division=division))
    assert data.notes[0].time_s == pytest.approx(0.5)


def test_unknown_chunks_are_ignored():
    extra = b"XFIH" + struct.pack(">I", 3) + b"abc"
    raw = _smf([_track([(0, b"\x99\x24\x64")])], fmt=0)
    raw = raw[:14] + extra + raw[14:]
    assert len(midi_file.parse_bytes(raw).notes) == 1


@pytest.mark.parametrize("raw", [b"", b"not a midi file at all", b"MThd\x00\x00\x00\x06\x00"])
def test_garbage_raises_a_readable_error(raw):
    with pytest.raises(midi_file.MidiFileError):
        midi_file.parse_bytes(raw)


def test_truncated_track_raises():
    raw = _smf([_track([(0, b"\x99\x24\x64")])], fmt=0)
    with pytest.raises(midi_file.MidiFileError):
        midi_file.parse_bytes(raw[:-6])


def test_missing_file_raises(tmp_path):
    with pytest.raises(midi_file.MidiFileError):
        midi_file.read(str(tmp_path / "missing.mid"))


def test_read_from_disk(tmp_path):
    path = tmp_path / "beat.mid"
    path.write_bytes(_smf([_track([(0, b"\x99\x24\x64"), (480, b"\x99\x24\x64")])], fmt=0))
    data = midi_file.read(str(path))
    assert len(data.notes) == 2
    assert data.duration_s == pytest.approx(0.5)
