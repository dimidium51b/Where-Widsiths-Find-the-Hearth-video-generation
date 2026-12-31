'''

Customized renderer for the second song in the "In Dimidium's Orbit" series.
This version introduces subtle visual variations to differentiate it from the first song.

'''

import os
import numpy as np
import logging
import collections

from manim import *

from .geometry_engine import OrbitalGeometry
from .renderer import _hex_to_rgb, _rgb_to_hex, _lerp_color

logger = logging.getLogger(__name__)


class PegasiBMonitorSong2(ThreeDScene):
    def __init__(self, midi_events=None, midi_stream=None, audio_envelope=None, start_t=0.0, duration=10.0, max_ships=25, max_trails=2000, trail_spawn_interval=0.15, **kwargs):
        """Customized for second song: slightly more ships, denser trails, faster spawn rate"""
        super().__init__(**kwargs)
        self.midi_events = midi_events or []
        self.midi_stream = midi_stream if midi_stream is not None else (midi_events or [])
        self.audio_envelope = audio_envelope or []
        self.start_t = start_t
        self.duration = duration
        self.max_ships = max_ships
        self.max_trails = max_trails
        self.trail_spawn_interval = trail_spawn_interval
        self._trail_pool = []

    def _sample_audio(self, t: float) -> float:
        """Return normalized audio intensity in [0,1] at time t using linear interpolation."""
        if not self.audio_envelope:
            return 0.0
        times = np.array([p[0] for p in self.audio_envelope])
        vals = np.array([p[1] for p in self.audio_envelope])
        if not vals.any():
            return 0.0
        maxv = vals.max()
        if maxv <= 0:
            return 0.0
        interp = np.interp(t, times, vals)
        return float(interp / maxv)

    def construct(self):
        engine = OrbitalGeometry()
        # Song 2: Slightly different color palette - more purple/blue tones
        PHOSPHOR_GREEN = "#00A896"  # Keep the same HUD color
        PLANET_COLOR = "#7CB342"    # Light green for closer approach
        SHIP_COLOR_LOW = "#4A90E2"  # Lighter blue for low notes
        SHIP_COLOR_MID = "#9B59B6"  # Purple for mid notes
        SHIP_COLOR_HIGH = "#E74C3C" # Red for high notes

        self.camera.background_color = "#0A0A0A"  # Slightly darker background

        axes = ThreeDAxes(axis_config={"stroke_width": 1, "color": BLUE_E}, tips=False)
        self.add(axes)

        # Planet: Larger and closer for song 2 - we're getting into orbit
        try:
            planet = Sphere(radius=1.3, resolution=(40, 40))  # Much larger, higher resolution
            planet.set_color(PLANET_COLOR)
            planet.move_to([0, 0, 0])

            # Add ice-blue polar caps - radius 1.0, centers [0,0,±0.35]
            north_pole = Sphere(radius=1.0, resolution=(20, 20)).set_color("#ADD8E6").move_to([0, 0, 0.35])
            south_pole = Sphere(radius=1.0, resolution=(20, 20)).set_color("#87CEEB").move_to([0, 0, -0.35])

            planet_group = VGroup(planet, north_pole, south_pole)
            planet_group._last_vertical_angle = 0.0
            planet_group._last_horizontal_angle = 0.0

            def _planet_updater(m):
                cur = time_tracker.get_value()
                # Smooth dual-axis rotation for orbital effect

                # Vertical rotation (around Z-axis) - original spin
                vertical_speed = 0.025
                target_vertical = cur * vertical_speed
                delta_vertical = target_vertical - getattr(m, '_last_vertical_angle', 0.0)
                if abs(delta_vertical) > 1e-6:
                    m.rotate(delta_vertical, axis=OUT)
                    m._last_vertical_angle = target_vertical

                # Horizontal rotation (around Y-axis) - orbital precession
                horizontal_speed = 0.008  # Slower for subtle effect
                target_horizontal = cur * horizontal_speed
                delta_horizontal = target_horizontal - getattr(m, '_last_horizontal_angle', 0.0)
                if abs(delta_horizontal) > 1e-6:
                    m.rotate(delta_horizontal, axis=UP)
                    m._last_horizontal_angle = target_horizontal

                # Debug: log every 10 seconds
                if int(cur) % 10 == 0 and int(cur) != getattr(m, '_last_debug_time', -1):
                    logger.debug(f"Planet dual rotation at t={cur:.1f}: vertical={target_vertical:.3f}, horizontal={target_horizontal:.3f}")
                    m._last_debug_time = int(cur)

            planet_group.add_updater(_planet_updater)
            self.add(planet_group)
        except Exception:
            planet = Circle(radius=2.6, color=PLANET_COLOR, fill_opacity=1.0)
            planet.move_to([0, 0, 0])
            self.add(planet)

        # Band icon - same as song 1
        icon_candidates = [
            os.path.join(os.getcwd(), 'assets', 'band_icon.png'),
            os.path.join(os.getcwd(), 'assets', 'band_icon.svg'),
            os.path.join(os.getcwd(), 'media', 'images', 'band_icon.png'),
            os.path.join(os.getcwd(), 'media', 'images', 'band_icon.svg'),
        ]
        fixed_icon = None
        for p in icon_candidates:
            if os.path.exists(p):
                try:
                    if p.lower().endswith('.svg'):
                        fixed_icon = SVGMobject(p)
                    else:
                        fixed_icon = ImageMobject(p)
                except Exception:
                    try:
                        fixed_icon = ImageMobject(p)
                    except Exception:
                        fixed_icon = None
                break

        if fixed_icon is not None:
            fixed_icon.scale(0.12)
            fixed_icon.to_corner(UL).shift(RIGHT * 0.18 + DOWN * 0.12)
            self.add_fixed_in_frame_mobjects(fixed_icon)
        else:
            placeholder = Circle(radius=0.12, color=PHOSPHOR_GREEN, fill_opacity=0.8)
            placeholder.to_corner(UL).shift(RIGHT * 0.18 + DOWN * 0.12)
            self.add_fixed_in_frame_mobjects(placeholder)

        time_tracker = ValueTracker(self.start_t)

        logger.info("Constructing scene (Song 2): start_t=%.3f duration=%.3f events=%d", self.start_t, self.duration, len(self.midi_events))

        # Watermark - same as song 1
        watermark = Text("Human Soul. Digital Craft. No AI Music. Proven.", font="Courier New", font_size=14, color=GREY_B).to_corner(UR)
        self.add_fixed_in_frame_mobjects(watermark)

        # Title and band name - same as song 1
        title_text = Text("Brim Crossing", font="Courier New", font_size=16, color=WHITE).to_corner(DR).shift(LEFT*0.18+UP*0.12)
        band_text = Text("In Dimidium's Orbit", font="Courier New", font_size=12, color=GREY_B).next_to(title_text, DOWN, aligned_edge=RIGHT).shift(LEFT*0.02)
        self.add_fixed_in_frame_mobjects(title_text, band_text)

        # MIDI HUD - same structure as song 1
        hud_state = {'last_sec': -1}

        hud_label = Text("MIDI-DATA:", font="Courier New", font_size=12, color=PHOSPHOR_GREEN).to_corner(DL).shift(UP*0.18 + RIGHT*0.12)
        ev0 = Text("N--- V---", font="Courier New", font_size=12, color=PHOSPHOR_GREEN).next_to(hud_label, RIGHT, buff=0.28)
        ev1 = Text("N--- V---", font="Courier New", font_size=12, color=PHOSPHOR_GREEN).next_to(ev0, RIGHT, buff=0.18)
        ev2 = Text("N--- V---", font="Courier New", font_size=12, color=PHOSPHOR_GREEN).next_to(ev1, RIGHT, buff=0.18)
        time_text = Text("TIME -> 00:00:00", font="Courier New", font_size=12, color=PHOSPHOR_GREEN).next_to(ev2, RIGHT, buff=0.40)

        hud_bg = Rectangle(width=4.2, height=0.40, fill_opacity=0.12, fill_color=BLACK, stroke_opacity=0).move_to(hud_label.get_center())
        self.add_fixed_in_frame_mobjects(hud_bg, hud_label, ev0, ev1, ev2, time_text)

        def _format_hms(sec_float):
            s = int(round(sec_float))
            h = s // 3600
            m = (s % 3600) // 60
            s = s % 60
            return f"{h:02d}:{m:02d}:{s:02d}"

        def hud_multi_updater(mob):
            cur = time_tracker.get_value()
            sec = int(cur)
            if sec == hud_state['last_sec']:
                return
            hud_state['last_sec'] = sec

            next_idx = None
            for idx, ev in enumerate(self.midi_stream):
                if ev['time'] >= cur:
                    next_idx = idx
                    break
            if next_idx is None:
                for idx in range(len(self.midi_stream) - 1, -1, -1):
                    if self.midi_stream[idx]['time'] <= cur:
                        next_idx = idx
                        break

            parts = []
            for offset in range(3):
                idx = (next_idx + offset) if next_idx is not None else None
                if idx is not None and 0 <= idx < len(self.midi_stream):
                    e = self.midi_stream[idx]
                    parts.append(f"N{e['note']:03d} V{e['velocity']:03d}")
                else:
                    parts.append("N--- V---")

            now_str = _format_hms(cur)

            try:
                new0 = Text(parts[0], font="Courier New", font_size=12, color=PHOSPHOR_GREEN)
                new0.move_to(ev0.get_center())
                ev0.become(new0)
            except Exception:
                pass
            try:
                new1 = Text(parts[1], font="Courier New", font_size=12, color=PHOSPHOR_GREEN)
                new1.move_to(ev1.get_center())
                ev1.become(new1)
            except Exception:
                pass
            try:
                new2 = Text(parts[2], font="Courier New", font_size=12, color=PHOSPHOR_GREEN)
                new2.move_to(ev2.get_center())
                ev2.become(new2)
            except Exception:
                pass

            try:
                newt = Text(f"TIME -> {now_str}", font="Courier New", font_size=12, color=PHOSPHOR_GREEN)
                newt.move_to(time_text.get_center())
                time_text.become(newt)
            except Exception:
                pass

            try:
                left = hud_label.get_left()[0]
                right = time_text.get_right()[0]
                width = max(1.8, float(right - left) + 0.4)
                new_bg = Rectangle(width=width, height=hud_label.height + 0.24, fill_opacity=0.10, fill_color=BLACK, stroke_opacity=0).move_to(hud_label.get_center() + (time_text.get_center() - hud_label.get_center())*0.5)
                hud_bg.become(new_bg)
            except Exception:
                pass

        hud_label.add_updater(hud_multi_updater)

        # Trail management - same as song 1 but with song 2 parameters
        if not hasattr(self, '_trail_items'):
            self._trail_items = collections.deque()
        if not hasattr(self, '_trail_pool'):
            self._trail_pool = collections.deque()
        trail_life = 12.0  # Even longer trail life for song 2 with more ships
        trail_spawn_interval = max(0.02, self.trail_spawn_interval)

        perf_state = {'last_perf_sec': -1}

        def _trail_manager(_):
            now = time_tracker.get_value()

            if int(now) % 10 == 0 and int(now) != perf_state['last_perf_sec']:
                perf_state['last_perf_sec'] = int(now)
                logger.info(f"PERF t={now:.1f}s trails={len(self._trail_items)} pool={len(self._trail_pool)} mobjects={len(self.mobjects)}")

            for _ in range(len(self._trail_items)):
                t = self._trail_items[0]
                age = now - getattr(t, '_created_at', now)
                if age >= trail_life:
                    try:
                        t.set_opacity(0.0)
                        t.move_to([0, 0, -9999])
                        self._trail_items.popleft()
                        if len(self._trail_pool) < self.max_trails:
                            self._trail_pool.append(t)
                        else:
                            try:
                                self.remove(t)
                            except Exception:
                                pass
                    except Exception:
                        try:
                            self._trail_items.popleft()
                        except Exception:
                            pass
                else:
                    t.set_opacity(max(0.0, 1.0 - age / trail_life) * 0.9)
                    self._trail_items.rotate(-1)

        self.add_updater(_trail_manager)

        ships_to_create = min(self.max_ships, len(self.midi_events))
        logger.info("Generating %d ships (max_ships=%d) for Song 2 - closer approach with more activity", ships_to_create, self.max_ships)

        orbits = []
        for idx, ev in enumerate(self.midi_events[:ships_to_create]):
            if idx % 10 == 0:
                logger.debug("Generating orbit %d/%d time=%.3f note=%s", idx, ships_to_create, ev.get('time'), ev.get('note'))
            orbit_data = engine.generate_3d_orbit(ev, audio_intensity=0.2)

            orbit_ring = Circle(radius=orbit_data['radius'], color=PHOSPHOR_GREEN, stroke_width=1, stroke_opacity=0.08)  # More subtle rings
            orbit_ring.move_to([0, 0, orbit_data['z_depth']])
            self.add(orbit_ring)

            pw = orbit_data.get('pitch_weight', 0.5)
            vel = ev.get('velocity', 64)

            # Song 2: Different color mapping
            if pw < 0.33:
                base_color = SHIP_COLOR_LOW
            elif pw < 0.66:
                base_color = SHIP_COLOR_MID
            else:
                base_color = SHIP_COLOR_HIGH

            ship_radius_base = max(0.06, 0.05 * (0.9 + vel / 127.0))  # Slightly smaller ships
            ship = Dot(radius=ship_radius_base, color=base_color)

            ship.move_to([0, 0, orbit_data['z_depth']])
            ship.set_opacity(0.0)

            ev_time = ev['time']
            ship._ev_time = ev_time
            ship._orbit_radius = orbit_data['radius']
            ship._z_depth = orbit_data['z_depth']

            base_speed = 0.07  # Slightly slower base speed for song 2
            ship._speed = base_speed * (0.6 + (vel / 127.0) * 0.5) * (1.0 - pw * 0.3)

            ship._initial_phase = ((ev.get('note', 60) % 12) / 12.0) * TAU

            ship._inclination = (pw - 0.5) * np.deg2rad(50.0)  # More varied inclinations
            ship._last_trail = -1.0

            def make_ship_updater(s):
                def updater(mm):
                    cur = time_tracker.get_value()
                    dt = cur - mm._ev_time
                    if dt < 0:
                        mm.set_opacity(0.0)
                        return

                    intensity = self._sample_audio(cur)

                    col = _lerp_color(base_color, "#FFFFFF", min(1.0, 0.3 + 0.7 * intensity))
                    mm.set_color(col)

                    mm.set_width(ship_radius_base * (1.0 + 0.5 * intensity))

                    ship_visible_secs = 20.0  # Longer visibility for song 2 - closer approach
                    ship_fade_secs = 12.0
                    if dt <= ship_visible_secs:
                        ship_op = 1.0
                    elif dt <= ship_visible_secs + ship_fade_secs:
                        ship_op = max(0.0, 1.0 - (dt - ship_visible_secs) / ship_fade_secs)
                    else:
                        ship_op = 0.0
                    mm.set_opacity(ship_op)

                    angle = mm._initial_phase + dt * mm._speed
                    r = mm._orbit_radius
                    incl = mm._inclination

                    x = r * np.cos(angle)
                    y = r * np.sin(angle) * np.cos(incl)
                    z = mm._z_depth + r * np.sin(angle) * np.sin(incl)
                    mm.move_to([x, y, z])

                    if dt - mm._last_trail >= trail_spawn_interval:
                        mm._last_trail = dt
                        if len(self._trail_items) + len(self._trail_pool) >= self.max_trails:
                            if self._trail_items:
                                old = self._trail_items.popleft()
                                old.move_to([x, y, z])
                                old._created_at = cur
                                old.set_opacity(0.9)
                                self._trail_items.append(old)
                            elif self._trail_pool:
                                old = self._trail_pool.popleft()
                                old.move_to([x, y, z])
                                old._created_at = cur
                                old.set_opacity(0.9)
                                self._trail_items.append(old)
                        else:
                            dot = Dot(radius=0.015, color=col)  # Smaller trail dots
                            dot.move_to([x, y, z])
                            dot.set_opacity(0.9)
                            dot._created_at = cur
                            self.add(dot)
                            self._trail_items.append(dot)
                return updater

            ship.add_updater(make_ship_updater(ship))
            ship.set_width(ship_radius_base * 1.8)  # Slightly larger multiplier
            self.add(ship)
            orbits.append(orbit_ring)
            orbits.append(ship)

        # Camera - adjusted for orbital approach view (show more planet surface)
        self.set_camera_orientation(phi=60*DEGREES, theta=30*DEGREES)
        
        self.begin_ambient_camera_rotation(rate=0.002)  # Slightly faster for more dynamic feel
        #self.begin_ambient_camera_rotation(rate=0.008)  # Slightly faster for more dynamic feel

        logger.info("Starting animation run_time=%.3f seconds (absolute: %.3f -> %.3f)", self.duration, self.start_t, self.start_t + self.duration)
        try:
            self.play(time_tracker.animate.set_value(self.start_t + self.duration), run_time=self.duration, rate_func=linear)
            logger.info("Animation finished")
        except Exception:
            logger.exception("Animation failed or timed out; falling back to direct set")
            time_tracker.set_value(self.start_t + self.duration)

        try:
            hud_label.remove_updater(hud_multi_updater)
        except Exception:
            pass
        for o in orbits:
            try:
                if o.updaters:
                    o.remove_updater(o.updaters[0])
            except Exception:
                pass

        logger.info("Scene complete: mobjects=%d", len(self.mobjects))