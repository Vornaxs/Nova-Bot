"""Generate a crisp Windows ICO for NOVA VISION using Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path("build")
OUT.mkdir(exist_ok=True)
SIZE = 512
im = Image.new("RGBA", (SIZE, SIZE), (12, 18, 16, 255))
d = ImageDraw.Draw(im)

# Rounded dark tile with a restrained green edge.
d.rounded_rectangle((18, 18, 494, 494), radius=112, fill=(17, 27, 23, 255), outline=(36, 220, 111, 255), width=13)
d.rounded_rectangle((34, 34, 478, 478), radius=96, outline=(20, 92, 55, 255), width=5)

# Angular N mark.
green = (42, 235, 119, 255)
highlight = (151, 255, 188, 255)
d.polygon([(104, 365), (154, 365), (218, 185), (307, 302), (365, 110), (416, 110), (339, 390), (218, 270), (155, 365)], fill=green)
d.polygon([(104, 365), (154, 365), (218, 185), (239, 213), (170, 365)], fill=highlight)
# Upward directional tip.
d.polygon([(345, 133), (420, 82), (402, 170)], fill=highlight)

im.save(OUT / "nova-vision.png")
im.save(OUT / "nova-vision.ico", format="ICO", sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])
print("Created build/nova-vision.ico")
