import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from src.data_parser import MusicDNA


def test_duration_positive():
    dna = MusicDNA('Dimidiums_Orbit_1.mid', 'Dimidiums_Orbit_1_v2.wav')
    assert dna.get_duration() >= 0


def test_midi_events_shape():
    dna = MusicDNA('Dimidiums_Orbit_1.mid', 'Dimidiums_Orbit_1_v2.wav')
    ev = dna.get_midi_events()
    assert isinstance(ev, list)
    if ev:
        assert all('time' in e and 'note' in e and 'velocity' in e for e in ev)
