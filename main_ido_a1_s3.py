"""Chapter III. Run without arguments for a short preview, --full for 4K.
The crew continues its work. The music continues. The sun is magnificent.
"""
import argparse
from bisect import bisect_right
from functools import lru_cache
from math import cos, sin, pi
from pathlib import Path
import subprocess
import wave

import mido
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scripts.song3_channels import plan, read_onsets, visible_rows

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "inputs/song-03/Dimidium_song_3"
WAV = BASE.with_suffix(".wav")
OUT = ROOT / "media/song-03"
TITLE = "Skim the Sunnanblǣd mid unmǣtre hrædnesse"
NAMES = {
    "Undertow": "Grundtōg", "Undertow Var1": "Wiðertōg", "Clouds": "Sunnanmist",
    "Budumdada": "Ofostmicelnes", "Ripple": "Ȳðung", "Beacon": "Lanthorn",
    "Stillwater - C2 drone": "Stillnes", "Berlin - Pulse 16": "Sunnanblǣd",
    "Berlin - Orbit 15": "Hrædnes", "Bed A - 4 beats": "Rūmweg",
    "Bed B - 7 beats": "Hēahweg", "Bed C - 5 beats": "Būgweg",
}


def ease(x):
    x = min(1., max(0., x))
    return x*x*(3-2*x)


@lru_cache(None)
def font(size):
    for name in ("/System/Library/Fonts/Menlo.ttc", "DejaVuSansMono.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise RuntimeError("Install Menlo or DejaVu Sans Mono")


class Instrument:
    def __init__(self, width):
        self.w, self.h = width, width*9//16
        self.unit = width/1920
        with wave.open(str(WAV)) as f:
            self.duration = f.getnframes()/f.getframerate()
        path = BASE.with_suffix(".mid")
        self.onsets, length = read_onsets(path)
        self.changes = list(plan(self.onsets, length))
        self.notes = {tr.name: [(e.note, e.velocity) for e in tr
                                if e.type == "note_on" and e.velocity]
                      for tr in mido.MidiFile(path).tracks}
        size = round(width*.103)
        self.logo = Image.open(ROOT/"assets/band_icon.png").convert("RGBA").resize(
            (size, size), Image.Resampling.LANCZOS)
        mask = Image.new("L",(1920,1080))
        shade = ImageDraw.Draw(mask)
        for rect in [(0,850,490,1080),(1110,905,1920,1080),(0,0,1920,120)]:
            shade.rectangle(rect,fill=235)
        self.shade = mask.filter(ImageFilter.GaussianBlur(34)).resize((self.w,self.h))
        # Precompute the engraved photosphere with seeded, multiscale granulation.
        r = round(width*.113)
        y,x = np.mgrid[-r:r+1,-r:r+1]/r
        d = np.hypot(x,y)
        z = np.sqrt(np.maximum(0,1-d*d))
        rng = np.random.default_rng(51)
        grain = sum(np.asarray(Image.fromarray(rng.normal(size=(n,n)).astype("f"))
                    .resize((2*r+1,)*2, Image.Resampling.BICUBIC))
                    for n in (10,34,90,240))
        light = .39+.38*z+.065*grain+.39*np.exp(-abs(d-.984)*90)
        light += .035*np.sin(180*y+4*grain)
        self.sun = self.disc(light, (242,149,58), d)
        self.planet = self.disc(.58+.33*z-.29*y+.014*np.sin(34*y), (145,195,69), d)

    @staticmethod
    def disc(light, color, d):
        rgb = light[:,:,None]*np.array(color)
        return Image.fromarray(np.dstack((rgb,255*(d<=1))).clip(0,255).astype('uint8'))

    def activity(self, track, t):
        times = self.onsets[track]
        recent = times[bisect_right(times,t-90):bisect_right(times,t)]
        return 1-np.exp(-sum(sin(pi*(t-s)/90)**2 for s in recent)/40)

    def frame(self, t):
        u = self.unit
        change = ease((t-120)/180)
        climb = ease((t-516)/1500)
        passage = sin(pi*ease((t-1008)/1910))**2
        tilt = .43+.84*climb-.76*ease((t-2160)/970)
        az = .0018*t
        pulse = self.activity("Berlin - Pulse 16",t)
        orbit = self.activity("Berlin - Orbit 15",t)
        radius = (163+54*change+225*passage)*u
        cx,cy = self.w*(.5-.16*passage), self.h*(.47+.18*passage)
        image = Image.new("RGB",(self.w,self.h),"#070a0d")
        draw = ImageDraw.Draw(image,"RGBA")

        def line(x,y,color,weight=1):
            points = np.column_stack((x,y)).astype(np.int32)
            draw.line(points.flatten().tolist(),color,max(1,round(weight*u)))

        def project(x,y,z):
            a,b = x*cos(az)-y*sin(az), x*sin(az)+y*cos(az)
            return cx+u*a, cy+u*(b*sin(tilt)-z*cos(tilt))

        def dot(x,y,r,color):
            draw.ellipse((x-r*u,y-r*u,x+r*u,y+r*u),fill=color)

        theta = np.linspace(0,2*pi,500)
        teal = (85,172,175)
        for k in range(3):
            axis = np.eye(3)[k,:,None]*np.array([-725,725] if k!=2 else [-410,410])
            line(*project(*axis),(82,135,166,110),1.3)
        for i in range(8):
            a = theta+.0005*t
            r = 470+i*35
            line(*project(r*np.cos(a),r*np.sin(a),0),(*teal,70 if i%3==0 else 26))
        # The three beds braid a slowly precessing spatial rosette.
        for k,n in enumerate((4,7,5)):
            strength = self.activity(("Bed A - 4 beats","Bed B - 7 beats","Bed C - 5 beats")[k],t)
            for j in range(8):
                phase = t*.003+k*2+j*.065
                r = 545+80*np.sin(n*theta+phase)
                z = climb*(125+strength*120)*np.sin((n-1)*theta-phase)
                line(*project(r*np.cos(theta),r*np.sin(theta),z),
                     (*teal,int(change*(13+25*strength))))
        # The vessel and its perpendicular projection share a single 3D course.
        def course(q):
            a = 4.7*q-1.6
            return 720*np.cos(a), 625*np.sin(a), 445*np.sin(pi*q)**2
        q = t/self.duration
        line(*project(*course(np.linspace(0,1,400))), (153,213,218,int(140*change)),2)
        x,y,z = course(q)
        ship = project(x,y,z)
        foot = project(x,y,0)
        line([foot[0],ship[0]],[foot[1],ship[1]],(109,188,198,int(145*change)))
        dot(*foot,3,(*teal,165))
        dot(*ship,5,(208,241,232,230))

        # Build coronal loops in local radial, tangent and depth coordinates.
        # Perspective varies across each arch as the star turns.
        corona = Image.new("RGB",image.size)
        pen = draw
        draw = ImageDraw.Draw(corona,"RGBA")
        a = np.linspace(0,pi,160)
        for k in range(13):
            angle = k*2.39996+.00044*t-1.43
            growth = (.5+.5*cos(t*.008+k*1.7))**2
            height = .08+growth*(.62+.26*pulse)
            if k==0:
                height += 1.18*passage
            for j in range(28):
                p = j/27
                arch = np.sin(a)
                radial = .92+height*arch*(.68+.32*p)
                side = (.19+.16*p)*np.cos(a)+.11*arch*np.sin(3*a+p*4+t*.005)
                depth = .33*arch*np.cos(2*a+p*5+t*.003)
                scale = radius/(1-.19*depth)
                line(cx+scale*(radial*cos(angle)-side*sin(angle)),
                     cy+scale*(radial*sin(angle)+side*cos(angle)),
                     (255,157+int(60*p),75,int(change*(25+75*p))),1.3)
        draw = pen
        from PIL import ImageChops
        glow = corona.resize((self.w//4,self.h//4)).filter(ImageFilter.GaussianBlur(4))
        image = ImageChops.add(image,ImageChops.add(corona,glow.resize(image.size)))
        draw = ImageDraw.Draw(image,"RGBA")
        size = 2*round(radius)+1
        disc = Image.blend(self.planet,self.sun,change).resize((size,size))
        image.paste(disc,(round(cx-radius),round(cy-radius)),disc)
        for j in range(3):
            r = radius+(5+j*8)*u
            draw.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(252,194,109,int(change*90/(j+1))))
        # A small travelling fix on the projected orbit.
        a = t*.003
        dot(*project(680*cos(a),680*sin(a),0),2+3*orbit,(*teal,210))
        image.paste((7,10,13),(0,0,self.w,self.h),self.shade)
        self.overlay(image,t,change)
        return image

    def overlay(self,image,t,change):
        u = self.unit
        draw = ImageDraw.Draw(image,"RGBA")
        def label(x,y,s,size=21,alpha=1,color=(184,198,195),anchor="la"):
            if alpha <= 0:
                return
            draw.text((round(x*u),round(y*u)),s,font=font(max(8,round(size*u))),
                      fill=(*color,int(255*alpha)),anchor=anchor)
        image.paste(self.logo,(round(65*u),round(54*u)),self.logo)
        label(1848,66,"Human Soul. Digital Craft. No AI Music. Proven.",20,.78,anchor="ra")
        # Fade through blank frames. Only one heading occupies this position.
        if t < 135:
            label(960,65,"NOCTURNAL",23,1-ease((t-120)/15),anchor="ma")
        elif t < 285:
            opacity = ease((t-135)/15) * ease((285-t)/15)
            label(960,65,"TRANSITION FROM NOCTURNAL TO SUNNANGĪEMEN",
                  19,opacity,(207,191,156),"ma")
        else:
            label(960,65,"SUNNANGĪEMEN",23,ease((t-285)/15),(222,179,112),"ma")
        label(1848,952,TITLE,25,.94,anchor="ra")
        label(1848,997,"In Dimidium’s Orbit",19,.72,anchor="ra")
        label(74,892,f"MIDI DNA     {int(t)//3600:02}:{int(t)//60%60:02}:{int(t)%60:02}",19,.83)
        for i,row in enumerate(visible_rows(self.changes,t)):
            for name,alpha in row:
                times = self.onsets[name]
                idx = bisect_right(times,t)-1
                if idx<0:
                    continue
                note,vel = self.notes[name][idx]
                # Dip through black so two different note values never overlap.
                opacity = ease(2*alpha-1)*(.52+.48*np.exp(-(t-times[idx])/8))
                label(74,930+34*i,f"{NAMES[name]:15} N{note:03}  V{vel:03}",
                      21,opacity,(101,197,188))


def render_chunk(instrument, start, seconds, fps):
    from manim import Scene, ImageMobject, UpdateFromAlphaFunc, linear, tempconfig

    class Sunnangiemen(Scene):
        def construct(self):
            panel = ImageMobject(np.asarray(instrument.frame(start)))
            panel.height = 8

            def update(mob, alpha):
                index = min(round(alpha*seconds*fps), seconds*fps-1)
                mob.pixel_array[:,:,:3] = instrument.frame(start+index/fps)

            self.play(UpdateFromAlphaFunc(panel, update, rate_func=linear), run_time=seconds)

    with tempconfig(dict(pixel_width=instrument.w, pixel_height=instrument.h,
                         frame_rate=fps, media_dir=str(OUT), renderer="cairo",
                         output_file=f"sun_{start}_{seconds}", disable_caching=True,
                         progress_bar="none", write_to_movie=True)):
        scene = Sunnangiemen()
        scene.render()
        return Path(scene.renderer.file_writer.movie_file_path).resolve()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Render all 53:48 at 4K30")
    parser.add_argument("--start", type=int, default=1950, help="preview offset in seconds")
    parser.add_argument("--seconds", type=int, default=12)
    parser.add_argument("--still", type=int, help="save a single 4K frame at this second")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    s = Instrument(3840 if args.full or args.still is not None else 1280)
    if args.still is not None:
        if not 0 <= args.still < s.duration:
            parser.error("still outside recording")
        s.frame(args.still).save(OUT/f"frame_{args.still}.png")
        return
    start, length, fps = (0,round(s.duration),30) if args.full else (args.start,args.seconds,15)
    if start < 0 or length <= 0 or start+length > s.duration:
        parser.error("choose an interval within the WAV")
    name = "song_03" if args.full else f"preview_{start}_{length}"
    parts = []
    for offset in range(0,length,300):
        parts.append(render_chunk(s,start+offset,min(300,length-offset),fps))
    manifest = OUT/f"{name}.txt"
    manifest.write_text("".join(f"file '{p.relative_to(OUT)}'\n" for p in parts))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(manifest),
                    "-ss",str(start),"-t",str(length),"-i",str(WAV),"-map","0:v","-map","1:a",
                    "-c:v","copy","-c:a","aac","-b:a","320k","-movflags","+faststart",
                    str(OUT/f"{name}.mp4")],check=True)


if __name__ == "__main__":
    main()
