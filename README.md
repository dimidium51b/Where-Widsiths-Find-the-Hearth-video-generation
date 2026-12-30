# 51 Pegasi b renderer

## First setup on macOS

Install Homebrew, then run these commands from the repository root.
Use Python 3.13 and install Courier New for matching text.

```sh
brew install python@3.13 ffmpeg cairo pango pkg-config
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

The tests render both scenes briefly using temporary inputs. On later visits,
run `git pull --ff-only`, activate the environment and reinstall requirements
if they changed.

## Render a new track

Put your own matching MIDI and WAV files in the repository root. Choose a
scene and use the exact filenames below, or edit the launcher's `MusicDNA`
arguments. Git ignores music files, videos, logs and generated output.

| Command | MIDI | WAV |
| --- | --- | --- |
| `python main.py` | `Dimidiums_Orbit_1.mid` | `Dimidiums_Orbit_1_v2.wav` |
| `python main_ido_a1_s2.py` | `In_dimidiums_orbit_2.MID` | `In_dimidiums_orbit_2.wav` |

`main_ido_a2_s2.py` currently runs the same second scene. Update the title
and artist in `src/renderer.py` or `src/renderer_song2.py` before rendering.
For a first-scene preview, run `python examples/render_one_chunk_src.py`.

The launchers write silent 4K chunks at 30 fps under `media/videos/`.
Move previous chunks aside before starting another track. To add sound,
create `chunks.txt` in the repository root with one line per chunk in
numeric order, using the paths printed by Manim. For example,

```text
file 'media/videos/2160p30/chunk_0.mp4'
file 'media/videos/2160p30/chunk_1.mp4'
```

Run FFmpeg with the matching WAV file, for example,

```sh
ffmpeg -f concat -safe 0 -i chunks.txt -i In_dimidiums_orbit_2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 384k -movflags +faststart final.mp4
```

The older `ffmpeg_call.sh` uses loudness measurements specific to the first
recording. The optional hourly monitor in `scripts/` uses a fixed log name
and looks for `main.py`. Adjust those settings before using it.
