"""Crop only the empty margins of original CC0 model thumbnail PNGs."""
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from PIL import Image

# Original public thumbnail content IDs, center x, center y and square size
# in a 250px reference frame. No model permissions or credentials required.
frames = [
    ["Fishing Wharf","d6eaa606fb1da5ca9e3929e75d260f6d",129,137,102],
    ["Harbor Bakery","175574be21323e723f041c6bc27db42f",117,133,107],
    ["Pottery Workshop","b45a3a4b53269bf622d357ee3435b653",123,134,83],
    ["Market Garden","a0c0e8431a87a7acb61f491ebe869880",125,130,101],
    ["Cacao Orchard","8486bb75da021d0ec072f17719a9c280",124,137,144],
    ["Cacao Drying Yard","c8e5a448f0a50fc7aa7a5540596ae315",128,139,131],
    ["Maple Sugar Camp","af8d12b78d6d73551e208c83a4623933",127,132,94],
    ["Trained Fruit Orchard","953013c90ab225a8cb9df8420844f020",129,132,148],
    ["Parcel Depot","62a31ff597dbe2dfeabbd0f58e0b546f",135,130,90],
    ["Night Train Dining","22e61da6f4a728caea9b104d7524d49a",120,132,80],
    ["Night Train Sleeper","94cc13cd0f0ab0a76c98cb07a0462ed3",123,127,66],
    ["Clockmaker Toy Shop","cf6d8c71e9a127b5f69010fcc33096cd",121,129,132],
]
out = Path('zoom')
out.mkdir()
sheet = Image.new('RGB', (1000,750), '#202125')
for i,(name,key,x,y,width) in enumerate(frames):
    url = f'https://tr.rbxcdn.com/180DAY-{key}/700/700/Model/Png/noFilter'
    with urlopen(url,timeout=20) as raw:
        original=Image.open(BytesIO(raw.read())).convert('RGBA')
    assert original.size==(700,700)
    left,top,side=[round(v*700/250) for v in (x-width/2,y-width/2,width)]
    assert min(left,top)>=0 and max(left,top)+side<=700
    result=original.crop((left,top,left+side,top+side))
    path=out/(name+'.png')
    result.save(path)
    assert Image.open(path).tobytes()==result.tobytes()
    preview=result.resize((250,250),Image.Resampling.LANCZOS)
    sheet.paste(preview,(i%4*250,i//4*250),preview)
sheet.save(out/'review.png')

