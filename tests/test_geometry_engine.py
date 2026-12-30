from src.geometry_engine import OrbitalGeometry


def test_note_to_radius_and_velocity_mappings():
    g = OrbitalGeometry(base_radius=5.0)

    r_low = g.note_to_radius(0)
    r_mid = g.note_to_radius(60)
    r_high = g.note_to_radius(127)

    assert r_low > 0
    assert r_mid > 0
    assert r_high > 0
    assert r_high >= r_mid

    t_low = g.velocity_to_thickness(0)
    t_mid = g.velocity_to_thickness(64)
    t_high = g.velocity_to_thickness(127)

    assert 0.5 <= t_low <= 8.0
    assert 0.5 <= t_mid <= 8.0
    assert 0.5 <= t_high <= 8.0

    glow = g.velocity_to_glow(127)
    assert glow > 0

    ev = {'note': 72, 'velocity': 100}
    orbit = g.generate_3d_orbit(ev, audio_intensity=0.1)
    assert 'radius' in orbit and orbit['radius'] > 0
    assert 'thickness' in orbit and orbit['thickness'] > 0
    assert 'glow' in orbit and orbit['glow'] >= 0
