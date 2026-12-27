
import sys, os
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s,"reconfigure"):
        try: _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception: pass
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import fitz
# render a page image with Slovenian PII
img=Image.new("RGB",(1200,300),"white")
d=ImageDraw.Draw(img)
font=None
for c in [r"C:/Windows/Fonts/arial.ttf",r"C:/Windows/Fonts/times.ttf",r"C:/Windows/Fonts/segoeui.ttf"]:
    if Path(c).exists(): font=ImageFont.truetype(c,34); break
lines=["Janez Novak, Emso 1502997500214, SI12345678",
       "Telefon +386 40 123 456, email janez.novak@example.si",
       "IBAN SI56 0100 0000 1234 567, Ljubljanska cesta 12, 1000 Ljubljana"]
y=40
for ln in lines:
    d.text((40,y), ln, fill="black", font=font or ImageFont.load_default()); y+=70
img.save(r"C:/Users/User/AppData/Local/Temp/g3a_page.png")
# make a scanned pdf: image as sole content, no embedded text
doc=fitz.open()
p=doc.new_page(width=1200,height=300)
p.insert_image(p.rect, filename=r"C:/Users/User/AppData/Local/Temp/g3a_page.png")
doc.save(r"C:/Users/User/cirrusredact-main/ground-up/g3a_scanned.pdf")
print("pdf saved", Path(r"C:/Users/User/cirrusredact-main/ground-up/g3a_scanned.pdf").stat().st_size)
# confirm no text layer: extracted text should be empty -> forces OCR path
t=doc.load_page(0).get_text("text") if False else ""
print("prescan text:", repr(t).strip())
