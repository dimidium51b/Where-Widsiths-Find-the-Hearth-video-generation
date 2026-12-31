import os
import sys
import pytest

# Ensure project root is on sys.path so `src` can be imported from tests
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

pytest.importorskip('manim')

from manim import tempconfig
from src.renderer import PegasiBMonitor


@pytest.mark.smoke
def test_manim_smoke_render(tmp_path):
    """Smoke test: attempt a very short, low-res Manim render.

    This test will be skipped if the environment cannot provide a GL/display context
    (common in headless CI or machines without GPU drivers).
    """
    events = [{'time': 0.0, 'note': 60, 'velocity': 64}]
    cfg = {
        'quality': 'low_quality',
        'pixel_height': 240,
        'pixel_width': 320,
        'frame_rate': 15,
        'output_file': str(tmp_path / 'smoke_test'),
        'disable_caching': True,
    }

    with tempconfig(cfg):
        scene = PegasiBMonitor(midi_events=events, start_t=0.0, duration=0.1)
        try:
            scene.render()
        except Exception as e:
            msg = str(e).lower()
            # Common environment-related failure signals
            if any(k in msg for k in ('egl', 'display', 'glx', 'no available', 'cannot connect', 'xcb', 'pyglet')):
                pytest.skip(f"Environment cannot run Manim render: {e}")
            # Re-raise unexpected exceptions to surface real failures
            raise
