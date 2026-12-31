

# PRD.MD: Project "51_pegasi_b" Visual Engine (v2.0)

## 1. Executive Summary

**Project Name:** 51_pegasi_b (In Dimidium's Orbit)

**Objective:** A reusable Python/Manim framework that generates high-fidelity 4K visuals directly from human-composed MIDI/WAV assets.

**Core Mantra:** *Human Soul. Digital Craft. No AI. Proven.*

## 2. Artistic Concept: "Digital-Organic"

* **The Blueprint Aesthetic:** 1950s architectural star-charts.
* **Brand Integration:** The **Band Icon** acts as the "North Star"—a fixed central anchor from which all mathematical orbits emerge.
* **Visual Metaphor:** A celestial monitor tracking orbital data. Every geometric shift is a verified reaction to the music's DNA.

## 3. Technical Framework (The Reusable Pipeline)

### A. Dynamic Asset Parser (`data_parser.py`)

* **Dynamic Duration:** Automatically calculates the render length based on the `mido.MidiFile.length` and `librosa.get_duration`. No manual time input required.
* **Reusability:** Accepts any MIDI/WAV pair as input variables, allowing for rapid deployment of new tracks.

### B. The Geometry Engine (`geometry_engine.py`)

* **The Icon Anchor:** Positions the Band Icon at the `(0,0,0)` coordinate.
* **Note Mapping:** Translates MIDI Pitch to `Orbit Radius` and Velocity to `Glow/Thickness`.

### C. The Rendering Engine (`renderer.py`)

* **Framework:** Manim (Community Edition).
* **The Brand Overlay:** * **Band Icon:** Centered in the 3D scene (SVG or ImageMobject).
* **DNA Ticker:** Real-time display of MIDI events (Note/Vel/Time) as a HUD.
* **Proven Watermark:** Persistent "No AI" tagline.



### D. The Director Script (`main.py`)

* **Segmentation Logic:** Automatically breaks the dynamic duration into  segments of 10 minutes for stability.
* **Lossless Stitching:** Uses FFmpeg to merge segments and the original WAV file into a final `.mp4`.

## 4. Operational Requirements (The "Pillars")

1. **Direct Correlation:** Visuals must be a mathematical derivative of the music.
2. **Scalability:** Must handle compositions from 1 minute to 3 hours without code changes.
3. **No AI Proof:** Metadata and visuals must provide a transparent audit trail (the MIDI ticker).

---

## 5. Implementation Roadmap (The "Next Move")

To make this reusable and brand-ready, our next steps are:

1. **Icon Integration:** Adding the `band_icon.svg` (or `.png`) to the central axis.
2. **Duration Logic:** Updating the `main.py` to pull length from the files automatically.
3. **Refined Ticker:** Ensuring the MIDI data stream remains legible regardless of the video length.

**Status Update (implementation progress):**

- **Icon Integration:** Implemented — `assets/band_icon.svg` is used by `src/renderer.py` and added as a fixed element at the origin. ✅
- **Duration Logic:** Implemented — `src/data_parser.MusicDNA.get_duration()` is used by `main.py` to automatically compute segments. ✅
- **Refined Ticker:** Implemented — a multi-line HUD shows recent MIDI events with a readable fixed-frame background; ticker scales to show the last N events. ✅
- **Proven Watermark / Audit:** Implemented — watermark `"No AI — Proven"` is drawn in the scene and `MusicDNA.save_audit()` writes `audit_events.json` with an event fingerprint for provenance. ✅
- **Geometry & Rendering:** Implemented — `src/geometry_engine.py` contains note→radius and velocity→thickness mappings and `src/renderer.py` animates orbiting ships with trails driven by MIDI timestamps. ✅

**Remaining work / optional improvements:**

- Add configurable parameterization (ship sizes, trail density, color maps) exposed on `PegasiBMonitor` constructor. ⚪
- Add batch stitching & adaptive segmenting tests (integration). ⚪
- Improve compositing (glow/blur passes) for production-grade 4K output. ⚪

**Would you like me to continue and implement one of the remaining items (which one)?**