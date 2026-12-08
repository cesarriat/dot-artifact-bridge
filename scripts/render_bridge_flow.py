"""Generate the bilingual README animation: illustrative Dot avatar and Claude-style spark, independent project."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math
from PIL import ImageFilter

OUT = Path(__file__).resolve().parents[1] / "assets"
OUT.mkdir(exist_ok=True)
FONTS = Path("/usr/share/fonts/truetype/dejavu")
def f(n, bold=False):
    return ImageFont.truetype(str(FONTS / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), n)
def center(d, xy, text, size, fill, bold=False):
    d.text(xy, text, font=f(size,bold), fill=fill, anchor="mm")
def line_arrow(d, a, b, color):
    d.line([a,b], fill=color,width=2)
    x,y=b; q=1 if b[0]>a[0] else -1
    d.polygon([(x,y),(x-q*8,y-5),(x-q*8,y+5)],fill=color)
def dot_icon():
    # Original rendering based on the pearlescent cloud avatar in the author's Dot UI.
    n=160
    mask=Image.new("L",(n,n)); m=ImageDraw.Draw(mask)
    for x,y,r in [(80,37,32),(111,57,29),(118,88,29),(88,113,32),(52,105,30),(36,77,28),(48,49,27),(79,77,44)]:
        m.ellipse((x-r,y-r,x+r,y+r),fill=255)
    layer=Image.new("RGBA",(n,n))
    pix=layer.load()
    for y in range(n):
        for x in range(n):
            a=mask.getpixel((x,y))
            if a:
                light=math.exp(-((x-59)**2+(y-44)**2)/2600)
                rim=(1-math.exp(-((x-80)**2+(y-75)**2)/3400))
                pix[x,y]=(int(213+38*light-15*rim),int(222+30*light-13*rim),int(245+9*light-8*rim),a)
    layer.putalpha(mask.filter(ImageFilter.GaussianBlur(.7)))
    d=ImageDraw.Draw(layer)
    for x in (68,94):
        d.ellipse((x-5,65,x+5,81),fill="#20263a")
        d.ellipse((x-2,66,x+1,70),fill="#8190a2")
    return layer.resize((73,73),Image.Resampling.LANCZOS)

def claude_icon():
    # Recognizable Claude-style irregular terracotta sunburst; not an official logo asset.
    n=160; im=Image.new("RGBA",(n,n));d=ImageDraw.Draw(im)
    cx=80;cy=80
    rays=[(-92,57,9),(-62,54,8),(-35,62,9),(-7,55,8),(22,65,9),(51,57,9),(81,62,8),(110,53,9),(141,65,9),(171,55,8),(202,61,9),(232,54,8)]
    for angle,length,w in rays:
        a=math.radians(angle); ux=math.cos(a);uy=math.sin(a);vx=-uy;vy=ux
        d.polygon([(cx+vx*w,cy+vy*w),(cx+ux*length+vx*w*.65,cy+uy*length+vy*w*.65),(cx+ux*length-vx*w*.65,cy+uy*length-vy*w*.65),(cx-vx*w,cy-vy*w)],fill="#de8c70")
    d.ellipse((65,65,95,95),fill="#de8c70")
    return im.resize((70,70),Image.Resampling.LANCZOS)

DOT_ICON=dot_icon()
CLAUDE_ICON=claude_icon()

def render(lang):
    es=lang=="es"
    W,H=1000,370; bg="#0c1324"; panel="#18243a"; border="#364663"; muted="#9aacc6"; white="#f3f6fc"; aqua="#64e9c5"; amber="#ffb987"; lilac="#b4abff"
    title="DOT  ·  ARTIFACT BRIDGE"
    sub="Un agente investiga. Un bridge gobierna. Tu aplicación responde." if es else "An agent researches. A bridge governs. Your application responds."
    labs=[("DOT","Investiga" if es else "Research"),("BRIDGE","Valida y conserva" if es else "Validate + store"),("CLAUDE ARTIFACT","Aplica y presenta" if es else "Apply + present")]
    stages=[("01","El Dot propone datos" if es else "Dot proposes data",0),("02","El Bridge registra y revisa" if es else "Bridge records + reviews",1),("03","El Artifact consulta datos aprobados" if es else "Artifact reads approved data",2),("04","Feedback / nueva solicitud" if es else "Feedback / new request",3)]
    centers=[(170,183),(500,183),(830,183)]
    cards=[(48,109,292,257),(378,109,622,257),(708,109,952,257)]
    frames=[]
    for stage,(num,caption,_) in enumerate(stages):
        for step in range(9):
            im=Image.new("RGB",(W,H),bg);d=ImageDraw.Draw(im)
            # soft background grid
            for gx in range(25,W,35):
                for gy in range(100,280,35): d.point((gx,gy),fill="#263650")
            d.rounded_rectangle((20,18,980,88),radius=17,fill="#121d31",outline="#2a3953")
            center(d,(500,41),title,25,white,True);center(d,(500,69),sub,15,muted)
            for i,(box,(cx,cy),(name,desc)) in enumerate(zip(cards,centers,labs)):
                active=(stage==i or (stage==3 and i in (0,2)))
                col=[lilac,aqua,amber][i];d.rounded_rectangle(box,radius=18,fill=panel,outline=col if active else border,width=3 if active else 1)
                # Brand-recognizable illustrative icons, composited on softly lit cards.
                if i==0:
                    im.paste(DOT_ICON,(cx-36,113),DOT_ICON)
                elif i==1:
                    for y in (126,144,162):
                        d.rounded_rectangle((cx-34,y,cx+34,y+13),radius=5,outline=aqua,width=2,fill="#102a32")
                        d.ellipse((cx-25,y+4,cx-19,y+10),fill=aqua)
                        d.line((cx+4,y+6,cx+23,y+6),fill=aqua,width=2)
                else:
                    im.paste(CLAUDE_ICON,(cx-35,115),CLAUDE_ICON)
                center(d,(cx,204),name,19 if i==2 else 23,white,True);center(d,(cx,233),desc,15,muted)
            for i,(a,b) in enumerate([((296,166),(373,166)),((627,166),(703,166))]):
                line_arrow(d,a,b,aqua if stage in (i*2,1) else border)
                center(d,((a[0]+b[0])//2,146),"MCP / API",10,muted,True)
            # review gate and explicit return path
            center(d,(500,270),"REVIEW / APPROVAL" if not es else "REVISIÓN / APROBACIÓN",11,aqua,True)
            for a,b in [((703,215),(627,215)),((373,215),(296,215))]:line_arrow(d,a,b,lilac if stage==3 else border)
            center(d,(335,236),"job / task" if not es else "tarea",10,muted)
            center(d,(665,236),"feedback",10,muted)
            t=step/8
            if stage==0: x=296+(373-296)*t;y=166;color=aqua
            elif stage==1: x=500;y=270;color=aqua
            elif stage==2: x=627+(703-627)*t;y=166;color=aqua
            else:
                x=703-76*(t*2) if t<=.5 else 373-77*((t-.5)*2);y=215;color=lilac
            rr=5+int(2*math.sin(math.pi*t));d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=color,outline=white,width=1)
            d.rounded_rectangle((48,295,952,348),radius=14,fill="#121d31",outline=border)
            d.rounded_rectangle((62,307,108,335),radius=9,fill="#24384d")
            center(d,(85,321),num,13,aqua,True);d.text((124,321),caption,font=f(18,True),fill=white,anchor="lm")
            center(d,(830,321),"DESIGN / PoC" if not es else "DISEÑO / PoC",11,muted,True)
            frames.append(im.quantize(colors=96,dither=Image.Dither.NONE))
    out=OUT/f"bridge-flow-{lang}.gif"
    frames[0].save(out,save_all=True,append_images=frames[1:],duration=[110]*len(frames),loop=0,optimize=True,disposal=1)
    frames[18].convert("RGB").save(OUT/f"bridge-flow-{lang}-preview.png")
    print(out,out.stat().st_size)
for lang in ("en","es"): render(lang)
