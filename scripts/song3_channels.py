"""Plan stable MIDI rows for the Sunnangīemen. Times are absolute seconds."""
from bisect import bisect_right
from collections import Counter
from pathlib import Path

import mido

FADE = 12
HOLD = 60
WINDOW = 90


def read_onsets(path):
    midi = mido.MidiFile(path)
    tempos = {msg.tempo for track in midi.tracks for msg in track
              if msg.type == "set_tempo"}
    if midi.type == 2 or len(tempos) > 1:
        raise ValueError("This planner expects song III's single shared tempo")
    seconds = mido.tick2second(1, midi.ticks_per_beat, next(iter(tempos), 500000))
    onsets = {}
    for track in midi.tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.type == "note_on" and msg.velocity:
                onsets.setdefault(track.name, []).append(tick * seconds)
    return onsets, midi.length


def plan(onsets, duration):
    """Yield (start, row, incoming track), leaving other rows stationary."""
    rows = [None] * 3
    since = [-HOLD] * 3
    next_change = 0
    for t in range(int(duration) + 1):
        if t < next_change:
            continue
        scores = {}
        for name, times in onsets.items():
            # A note just played counts more than one from a minute ago.
            end = bisect_right(times, t)
            scores[name] = sum(end - bisect_right(times, t - age)
                               for age in (30, 60, WINDOW))
        candidates = [name for name in scores if name not in rows and scores[name]]
        if not candidates:
            continue
        incoming = max(candidates, key=scores.get)
        if None in rows:
            row = rows.index(None)
        else:
            eligible = [i for i in range(3) if t - since[i] >= HOLD]
            if not eligible:
                continue
            row = min(eligible, key=lambda i: scores[rows[i]])
            if scores[incoming] <= 1.25 * scores[rows[row]]:
                continue
        replacing = rows[row] is not None
        rows[row], since[row] = incoming, t
        yield t, row, incoming
        if replacing:
            next_change = t + 30


def visible_rows(changes, time):
    """Return three tuples of (track, opacity) layers for a Manim frame."""
    rows = [()] * 3
    for start, row, name in changes:
        if start > time:
            break
        x = min(1.0, (time - start) / FADE)
        alpha = x * x * (3 - 2 * x)
        previous = rows[row]
        rows[row] = ((name, alpha),)
        if previous and alpha < 1:
            rows[row] += ((previous[0][0], 1 - alpha),)
    return rows


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "inputs/song-03/Dimidium_song_3.mid"
    onsets, duration = read_onsets(path)
    changes = list(plan(onsets, duration))
    print(len(changes) - 3, Counter(name for _, _, name in changes))
    print(changes[:8], changes[-3:])
