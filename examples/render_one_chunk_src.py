import os
import sys
from manim import tempconfig

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from src.data_parser import MusicDNA
from src.renderer import PegasiBMonitor

if __name__ == '__main__':
    dna = MusicDNA('Dimidiums_Orbit_1.mid', 'Dimidiums_Orbit_1_v2.wav')
    duration = min(10, dna.get_duration())
    events = dna.get_midi_events()
    chunk_events = [e for e in events if e['time'] < duration]
    envelope = dna.get_audio_envelope()

    cfg = {
        'quality': 'low_quality',
        'pixel_height': 720,
        'pixel_width': 1280,
        'frame_rate': 30,
        'output_file': 'test_chunk_src',
        'disable_caching': True
    }

    with tempconfig(cfg):
        scene = PegasiBMonitor(midi_events=chunk_events, midi_stream=events, audio_envelope=envelope, start_t=0, duration=duration)
        print(f"Rendering test chunk: duration={duration}, events={len(chunk_events)} (stream len: {len(events)})")
        try:
            scene.render()
        except Exception as exc:
            print("Render likely failed due to headless/display issues or missing binary:", exc)
            raise
