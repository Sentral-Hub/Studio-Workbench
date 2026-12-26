"""Build a two-file, Studio-only test session on the hosted runner."""
import ast
import json
import shutil
import struct
import xml.etree.ElementTree as ET
from hashlib import sha256
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
OUT = Path("build/StarterTests")
OUT.mkdir(parents=True)
previews = OUT/"previews"
previews.mkdir()
village = Path("../village-src/build/village")
wharf = Path("build/Fishing-Wharf")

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
        doc["nodes"].append(dict(mesh=i,name=obj["name"],translation=[(i%10)*6,0,(i//10)*7]))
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




import runpy
renderer = runpy.run_path("engines/roblox/wharf/fit.py")
assets = {}
for base in (village,wharf):
    data = json.loads((base/"manifest.json").read_text())["assets"]
    for key,entry in data.items():
        assets[key] = dict(entry,individual=str((base/entry["individual"]).resolve()))

specs = {
    "Harbor Bakery": ("crusthaven",[205,155,98],[
        ("cart","Collect flour",0),("oven","Bake rolls",4),
        ("rack","Cool rolls",2),("counter","Serve rolls",0)]),
    "Pottery Workshop": ("claywick",[185,133,98],[
        ("clay","Take clay",0),("wheel","Shape bowl",0),("glaze","Apply glaze",0),
        ("kiln","Fire bowl",4),("drying","Shelve bowl",0)]),
    "Market Garden": ("fernwick",[132,177,100],[
        ("tools","Take tools",0),("compost","Gather compost",0),
        ("watercart","Fill can",0),("terrace","Water crops",3),("cloche","Harvest",0)]),
}
plans = {}
menu = [["Cozy Village",[0,1,-130],[0,5,0],"Village"],
        ["Wharf Market",[95,1,0],[0,8,13],"Wharf","Market"],
        ["Wharf Landing",[-95,1,0],[0,8,13],"Wharf","Landing"]]
for i,(name,(pack,color,steps)) in enumerate(specs.items()):
    catalog = json.loads(Path("catalog",pack+".json").read_text())
    tree = ast.parse(Path("source",pack+".py").read_text())
    items = next(n.value for n in tree.body if isinstance(n,ast.Assign)
                 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="items")
    poses = []
    rows = []
    info = {}
    for key,values in zip(items.keys,items.values):
        ident = pack+"."+key.id
        row = catalog[ident]
        x,depth,h,yaw = ast.literal_eval(values.elts[-1])
        rows.append([ident,x,h,-depth,yaw])
        poses.append((ident,x,h,-depth,yaw,"",""))
        file = Path(row["file"])
        assets[ident] = dict(row,individual=str(file.resolve()))
        info[ident] = {field:row[field] for field in ("name","dimensions_m","bounds_m","collision_boxes_m")}
        renderer["meshes"][ident] = renderer["geometry"](file)
    assert len(rows)==6 and all(pack+"."+s[0] in info for s in steps)
    plans[name] = dict(rows=rows,color=color,assets=info,
                       steps=[[pack+"."+k,label,delay] for k,label,delay in steps])
    menu.append([name,[(i-1)*75,1,95],[0,4,10],"Workshop"])
    img = renderer["render"](poses,1280,1280,24,31,True)
    img = ImageEnhance.Color(img).enhance(1.12).resize((1024,1024),Image.Resampling.LANCZOS)
    img.filter(ImageFilter.UnsharpMask(1.4,70,3)).save(previews/(name+".png"))

for name in ("Landing","Market"):
    shutil.copyfile(wharf/"previews"/(name+"-thumbnail.png"),previews/("Wharf "+name+".png"))
shutil.copyfile(village/"thumbnails/01-bakery.png",previews/"Cozy Village.png")
assert len(assets)==95 and len({k.replace(".","_") for k in assets})==95
for key,r in assets.items():
    assert r["license"]=="CC0-1.0" and sha256(Path(r["individual"]).read_bytes()).hexdigest()==r["sha256"],key
combine(assets)
verify_library(assets)
(OUT/"Library.glb").rename(OUT/"StarterMeshes.glb")
print("Verified",len(assets),"catalog meshes and combined streams")

root = ET.Element("roblox",version="4")
def add(kind,name,src):
    obj = ET.Element("Item",{"class":kind})
    props = ET.SubElement(obj,"Properties")
    ET.SubElement(props,"string",name="Name").text=name
    ET.SubElement(props,"ProtectedString",name="Source").text=src
    runner.append(obj)
    return obj

runner = root
runner = add("Script","StarterTests",(HERE/"StarterTests.luau").read_text())
for name in ("Workshop","Steps","Selector"):
    add("LocalScript" if name=="Selector" else "ModuleScript",name,(HERE/(name+".luau")).read_text())
for name,data in (("Menu",menu),("WorkshopPlan",plans)):
    add("ModuleScript",name,'return game:GetService("HttpService"):JSONDecode([==['+json.dumps(data)+']==])')
for f in (village/"Village.rbxmx",wharf/"Wharf.rbxmx"):
    runner.append(ET.parse(f).getroot().find("Item"))
for i,obj in enumerate(root.iter("Item")):
    obj.set("referent","RBX"+str(i))
target = OUT/"StarterTests.rbxmx"
ET.ElementTree(root).write(target,encoding="utf-8")
scripts = Path("build/batch-scripts")
scripts.mkdir()
for i,obj in enumerate(ET.parse(target).iter("Item")):
    p = obj.find("Properties")
    if i and obj.get("class")=="Script":
        assert p.find("bool").text=="true"
    (scripts/(str(i)+"_"+p.find("string").text+".luau")).write_text(p.find("ProtectedString").text)
assert i+1==15
shutil.copyfile(HERE/"Steps.luau",scripts/"Steps.luau")
shutil.copyfile(HERE/"test.luau",scripts/"test.luau")
(scripts/"orders.luau").write_text("return {"+",".join("{"+",".join(
    '{"id","step",'+str(step[2])+'}' for step in plan["steps"])+"}" for plan in plans.values())+"}")
shutil.copyfile(HERE.parent/"README.md",OUT/"START-HERE.md")
shutil.copyfile(HERE.parent/"LICENSE",OUT/"LICENSE")
(OUT/"sources.json").write_text(json.dumps({k:{p:r[p] for p in ("file","sha256","source","license","version")} for k,r in assets.items()},indent=2))
print("Packaged six menu destinations and",i+1,"script objects")
