"""Render bilingual architecture GIFs. Optional dependency: Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "assets"
OUT.mkdir(exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(size, bold=False): return ImageFont.truetype(BOLD if bold else FONT, size)
def make(lang):
    en = lang == "en"
    labels = [
        ("01  SOURCES", "Rights-cleared material") if en else ("01  FUENTES", "Material autorizado"),
        ("02  WORKER", "Check changes + REST") if en else ("02  WORKER", "Cambios + REST"),
        ("03  BRIDGE", "Pending candidates") if en else ("03  BRIDGE", "Candidatos pendientes"),
        ("04  DOT", "Semantic curation · MCP") if en else ("04  DOT", "Curación semántica · MCP"),
        ("05  REVIEW", "Rights + quality") if en else ("05  REVISIÓN", "Derechos + calidad"),
        ("06  ARTIFACT", "Original exercises · MCP") if en else ("06  ARTIFACT", "Ejercicios propios · MCP"),
    ]
    explanations = [
        "Allowlisted sources: APIs, RSS, permitted downloads." if en else "Fuentes permitidas: API, RSS y descargas autorizadas.",
        "Deterministic collection avoids unnecessary model calls." if en else "La recolección determinista evita llamadas innecesarias al LLM.",
        "REST batches feed one shared, review-gated corpus." if en else "Los lotes REST alimentan un corpus con revisión.",
        "The Dot investigates exceptions and submits evidence." if en else "El Dot investiga excepciones y propone evidencia.",
        "An independent reviewer checks rights and quality." if en else "Una persona verifica derechos y calidad.",
        "The tutor reads only approved evidence and creates practice." if en else "El tutor lee evidencia aprobada y crea ejercicios.",
    ]
    boxes=[(32,112,290,220),(321,112,579,220),(610,112,868,220),
           (610,280,868,388),(321,280,579,388),(32,280,290,388)]
    links=[((290,166),(321,166)),((579,166),(610,166)),((739,220),(739,280)),((610,334),(579,334)),((321,334),(290,334))]
    def arrow(d,a,b,color, width=3):
        d.line((a,b),fill=color,width=width)
        x,y=b; dx=(b[0]-a[0]); dy=(b[1]-a[1]); s=8
        if abs(dx)>abs(dy):
            v=1 if dx>0 else -1
            d.polygon([(x,y),(x-v*s,y-s//2),(x-v*s,y+s//2)],fill=color)
        else:
            v=1 if dy>0 else -1
            d.polygon([(x,y),(x-s//2,y-v*s),(x+s//2,y-v*s)],fill=color)
    frames=[]
    for stage in range(6):
        im=Image.new("RGB",(900,500),"#101b2c")
        d=ImageDraw.Draw(im)
        d.text((32,21),"DOT  /  ARTIFACT BRIDGE",font=font(30,True),fill="#f1f5f9")
        d.text((32,62),"REST-first  ·  MCP at the edge" if en else "REST primero  ·  MCP en los extremos",font=font(18),fill="#a0b7cf")
        for i,(a,b) in enumerate(links): arrow(d,a,b,"#52e3b6" if stage in (i,i+1) else "#546478",3)
        for i,(box, (title,sub)) in enumerate(zip(boxes,labels)):
            active=i==stage
            d.rounded_rectangle(box, radius=13, fill="#1c3a42" if active else "#1c293c",outline="#52e3b6" if active else "#475a73",width=3 if active else 1)
            x,y,_,_=box
            d.text((x+14,y+25),title,font=font(18,True),fill="#52e3b6" if active else "#c6d4e6")
            d.text((x+14,y+59),sub,font=font(15),fill="#f1f5f9")
        d.text((32,412),explanations[stage],font=font(18,True),fill="#f1f5f9")
        d.text((32,450),"PROPOSED WORKFLOW  •  v0.2 local PoC  •  cesarriat.com" if en else "FLUJO PROPUESTO  •  PoC local v0.2  •  cesarriat.com",font=font(14),fill="#a0b7cf")
        for i in range(6): d.rounded_rectangle((740+i*21,450,753+i*21,457), radius=3,fill="#52e3b6" if i==stage else "#475a73")
        frames.append(im.quantize(colors=48))
    frames[0].save(OUT/f"bridge-{lang}.gif",save_all=True,append_images=frames[1:],duration=[1600]*5+[2500],loop=0,optimize=True,disposal=2)
for lang in ("en","es"): make(lang)
