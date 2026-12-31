import wave

import mido
import pytest

from src.data_parser import MusicDNA


@pytest.fixture
def dna(tmp_path):
    midi = mido.MidiFile()
    track = midi.add_track()
    track.append(mido.Message("note_on", note=60, velocity=64))
    track.append(mido.Message("note_off", note=60, time=midi.ticks_per_beat))
    midi.save(tmp_path / "test.mid")

    with wave.open(str(tmp_path / "test.wav"), "wb") as audio:
        audio.setparams((1, 2, 8000, 0, "NONE", ""))
        audio.writeframes(bytes(16000))

    return MusicDNA(str(tmp_path / "test.mid"), str(tmp_path / "test.wav"))


def test_duration_uses_longer_audio(dna):
    assert dna.get_duration() == pytest.approx(1.0)


def test_midi_events_shape(dna):
    assert dna.get_midi_events() == [{"time": 0.0, "note": 60, "velocity": 64}]
