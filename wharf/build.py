"""Run inside the pinned Foundry checkout on GitHub Actions."""
import json
import runpy
import struct
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from hashlib import sha256

HERE = Path(__file__).resolve().parent
OUT = Path("build/Fishing-Wharf")
OUT.mkdir(parents=True)
study = runpy.run_path("engines/roblox/wharf/fit.py")
previews = OUT/"previews"
previews.mkdir()
for image in Path("build/wharf-fit").glob("*.png"):
    shutil.copyfile(image,previews/image.name)
assert len(list(previews.glob("*.png"))) == 4
report = previews/"fit.json"
report.write_text(json.dumps(study["report"],indent=2)+chr(10))
assert json.loads(report.read_text()) == study["report"]
(OUT/"individual").mkdir()


def chunk(kind,data):
    data += (b" " if kind == b"JSON" else bytes(1)) * (-len(data)%4)
    return struct.pack("<I",len(data))+kind+data


def combine(records):
    # Single import with unique mesh names. Rebuild every accessor index.
    binary = bytearray()
    doc = dict(asset=dict(version="2.0"),scene=0,scenes=[dict(nodes=[])],
               nodes=[],meshes=[],bufferViews=[],accessors=[])
    for i,(key,row) in enumerate(records.items()):
        raw = (OUT/row["individual"]).read_bytes()
        n = struct.unpack_from("<I",raw,12)[0]
        src = json.loads(raw[20:20+n])
        assert len(src["meshes"]) == 1 and len(src["meshes"][0]["primitives"]) == 1
        assert "indices" not in src["meshes"][0]["primitives"][0]
        assert doc.setdefault("materials",src["materials"]) == src["materials"]
        for view in src["bufferViews"]:
            view["byteOffset"] += len(binary)
        for acc in src["accessors"]:
            acc["bufferView"] += len(doc["bufferViews"])
        obj = src["meshes"][0]
        attr = obj["primitives"][0]["attributes"]
        for field in attr:
            attr[field] += len(doc["accessors"])
        doc["accessors"].extend(src["accessors"])
        doc["bufferViews"].extend(src["bufferViews"])
        obj["name"] = key.replace(".","_")
        doc["meshes"].append(obj)
        doc["nodes"].append(dict(mesh=i,name=obj["name"],translation=[(i%4)*4,0,(i//4)*4]))
        doc["scenes"][0]["nodes"].append(i)
        binary.extend(raw[28+n:])
    doc["buffers"] = [dict(byteLength=len(binary))]
    payload = chunk(b"JSON",json.dumps(doc).encode())+chunk(b"BIN\0",binary)
    (OUT/"Library.glb").write_bytes(struct.pack("<4sII",b"glTF",2,len(payload)+12)+payload)


def verify_library(records):
    """Resolve emitted accessor slices independently, including offsets after merging."""
    raw = (OUT/"Library.glb").read_bytes()
    magic,version,total,n,kind = struct.unpack_from("<4sIII4s", raw)
    assert (magic,version,total,kind) == (b"glTF",2,len(raw),b"JSON")
    doc = json.loads(raw[20:20+n])
    assert len(doc["nodes"]) == len(records) == len(doc["meshes"])
    assert len(raw)-28-n == doc["buffers"][0]["byteLength"]
    for i,(key,record) in enumerate(records.items()):
        node = doc["nodes"][i]
        assert node["name"] == key.replace(".","_") and node["mesh"] == i
        original = (OUT/record["individual"]).read_bytes()
        m = struct.unpack_from("<I",original,12)[0]
        src = json.loads(original[20:20+m])
        for field,index in doc["meshes"][i]["primitives"][0]["attributes"].items():
            acc = doc["accessors"][index]
            view = doc["bufferViews"][acc["bufferView"]]
            offset = 28+n+view["byteOffset"]
            old_index = src["meshes"][0]["primitives"][0]["attributes"][field]
            old = src["bufferViews"][src["accessors"][old_index]["bufferView"]]
            start = 28+m+old["byteOffset"]
            assert raw[offset:offset+view["byteLength"]] == original[start:start+old["byteLength"]], key



def package(records, rows):
    root = ET.Element("roblox",version="4")
    def item(parent, kind, name, source=None):
        child = ET.SubElement(parent,"Item",{"class":kind,"referent":"RBX"+name})
        props = ET.SubElement(child,"Properties")
        ET.SubElement(props,"string",name="Name").text = name
        if source:
            ET.SubElement(props,"ProtectedString",name="Source").text = source
        return child

    installer = item(root,"ModuleScript","Wharf",(HERE/"Install.luau").read_text())
    item(installer,"ModuleScript","Fishing",(HERE/"Fishing.luau").read_text())
    start = item(installer,"Script","Start",(HERE/"Start.luau").read_text())
    ET.SubElement(start.find("Properties"),"bool",name="Disabled").text = "true"
    fields = ("name","bounds_m","dimensions_m","collision_boxes_m")
    data = {k:{p:r[p] for p in fields} for k,r in records.items()}
    payload = json.dumps(dict(assets=data,layouts=rows),separators=(",",":"))
    assert "]==]" not in payload
    item(installer,"ModuleScript","Plan",'return game:GetService("HttpService"):JSONDecode([==['+payload+']==])')
    target = OUT/"Wharf.rbxmx"
    ET.ElementTree(root).write(target,encoding="utf-8")
    scripts = OUT/"scripts"
    scripts.mkdir()
    for obj in ET.parse(target).iter("Item"):
        props = obj.find("Properties")
        name = props.find("string").text
        source = props.find("ProtectedString").text
        if name == "Plan":
            assert json.loads(source.split("[==[",1)[1].split("]==]",1)[0]) == dict(assets=data,layouts=rows)
        if name == "Start":
            assert props.find("bool").text == "true"
        (scripts/(name+".luau")).write_text(source)
    assert len(list(scripts.glob("*.luau"))) == 4


assets = {}
keys = {}
for key,row in study["records"].items():
    full = Path(row["file"]).parent.name+"."+key
    keys[key] = full
    dst = "individual/"+full+".glb"
    shutil.copyfile(row["file"],OUT/dst)
    assert sha256((OUT/dst).read_bytes()).hexdigest()==row["sha256"]
    assets[full] = dict(row,individual=dst, tested=[])
assert len(assets)==8
layouts = {}
for name,wide in [("Landing",False),("Market",True)]:
    rows = [[keys[key],x,y,z] for key,x,y,z,angle,*_ in study["study"](wide)]
    ids = [r[0] for r in rows]
    assert ids.count("brinehook.trap")==1
    assert ids.count("brinebell.counter")+ids.count("brinehook.catch")==1
    assert ["brinehook.boat",1.8,.178,0] in rows
    assert len(rows)==(12 if wide else 9)
    layouts[name] = rows
    from PIL import ImageEnhance, ImageFilter
    camera = 32 if wide else 28
    hero = study["render"](study["study"](wide), 1536,1536,camera,36,True)
    hero = ImageEnhance.Contrast(hero).enhance(1.09)
    hero = ImageEnhance.Color(hero).enhance(1.12)
    hero = hero.resize((1024,1024),study["Image"].Resampling.LANCZOS)
    hero.filter(ImageFilter.UnsharpMask(1.3,65,3)).save(previews/(name+"-thumbnail.png"))
assert set(assets)=={r[0] for rows in layouts.values() for r in rows}
combine(assets)
verify_library(assets)
package(assets,layouts)
for f in ("README.md","LICENSE"):
    shutil.copyfile(HERE.parent/f,OUT/f)
(OUT/"manifest.json").write_text(json.dumps(dict(version="0.1.0",assets=assets,layouts=layouts,
    studio="untested",units="metres",foundry="7bdb2dd75810f22dd7c710936b46ee0b2e8850f9"),indent=2))
print("Verified eight GLB streams, both station layouts and packaged XML")
