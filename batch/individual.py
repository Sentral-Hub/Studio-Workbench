"""Individual Edit-mode packages. Called after the combined library is verified."""
import json
import shutil
import zipfile
from hashlib import sha256
from pathlib import Path
import xml.etree.ElementTree as ET

dest = Path("build/individual-kits")
archives = Path("build/kit-archives")
dest.mkdir()
archives.mkdir()
work = (HERE/"Workshop.luau").read_text()
selector = (HERE/"Selector.luau").read_text()
seen = set()

def item(parent, name, source, kind="ModuleScript", client=False):
    node = ET.SubElement(parent,"Item",{"class":kind})
    props = ET.SubElement(node,"Properties")
    ET.SubElement(props,"string",name="Name").text = name
    ET.SubElement(props,"ProtectedString",name="Source").text = source
    if kind=="Script":
        ET.SubElement(props,"bool",name="Disabled").text="true"
        if client:
            ET.SubElement(props,"token",name="RunContext").text="2"
    return node

def workshop(path,name,plan):
    xml = ET.Element("roblox",version="4")
    installer = work[work.index("local scale"):work.index("return function(key")]
    installer += '''return function(library)
    assert(game:GetService("RunService"):IsEdit(),"Install in Edit mode")
    assert(library:IsA("Model") and library.Parent==workspace,"Expected imported model")
    local key = script.Name
    local plan = require(script.Plan)
    local meshes = {}
    for _,v in library:GetDescendants() do
        if v:IsA("MeshPart") then
            assert(not meshes[v.Name],"Duplicate "..v.Name)
            meshes[v.Name]=v
        end
    end
    for id in plan.assets do assert(meshes[(id:gsub("%.","_"))],"Missing "..id) end
    assert(not workspace:FindFirstChild(key.." Starter Kit"),"Already installed")
'''
    installer += work[work.index("    local root ="):work.index("    local sessions")]
    installer += work[work.index("    local objects"):work.index("        prompt.Triggered")]
    installer += '''    end
    root.WorldPivot = CFrame.identity
    root.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
    local remote=Instance.new("RemoteEvent")
    remote.Name="Feedback"
    remote.Parent=root
    -- Geometry and collision data belong to the installer only.
    local scripts = Instance.new("Folder")
    scripts.Name = "Scripts"
    scripts.Parent = root
    local function install(name, class)
        local source = assert(script:FindFirstChild(name), name)
        assert(source.ClassName == class and #source:GetChildren() == 0, name)
        local copy = source:Clone()
        copy.Parent = scripts
        return copy
    end
    install("Steps", "ModuleScript")
    install("Route", "ModuleScript")
    install("Orders", "Script").Enabled = true
    install("StationUI", "Script").Enabled = true
    library.Parent=game:GetService("ServerStorage")
    root.Parent=workspace
    return root
end
'''
    server = '''local scripts = script.Parent
local root = scripts.Parent
local Players=game:GetService("Players")
local advance = require(script.Parent.Steps)
local route = require(script.Parent.Route)
local remote=root.Feedback
local sessions={}
Players.PlayerRemoving:Connect(function(player) sessions[player]=nil end)
for _,prompt in root:GetDescendants() do
    if prompt:IsA("ProximityPrompt") and prompt:HasTag("StarterWorkshopStep") then
        local obj=prompt.Parent.Parent
        local i=prompt:GetAttribute("StepIndex")
        local progress=prompt:GetAttribute("ProgressKey")
'''
    server += work[work.index("        prompt.Triggered"):work.index("    root.WorldPivot")]+"end\n"
    server = server.replace("advance(state,plan.steps,i,now)", "advance(state,route,i,now)")
    assert "plan." not in server
    client = '''local root=script.Parent.Parent
local player=game:GetService("Players").LocalPlayer
local remote=root:WaitForChild("Feedback")
local screen=Instance.new("ScreenGui")
screen.Name=root.Name.." Feedback"
screen.ResetOnSpawn=false
screen.Parent=player:WaitForChild("PlayerGui")
root.Destroying:Connect(function() screen:Destroy() end)
for _,prompt in root:GetDescendants() do
    if prompt:IsA("ProximityPrompt") and prompt:HasTag("StarterWorkshopStep") then
        local key=prompt:GetAttribute("ProgressKey")
        local function refresh()
            prompt.Enabled=(player:GetAttribute(key) or 1)==prompt:GetAttribute("StepIndex")
        end
        local connection=player:GetAttributeChangedSignal(key):Connect(refresh)
        prompt.Destroying:Connect(function() connection:Disconnect() end)
        refresh()
    end
end
'''
    client += selector[selector.index("local function control"):selector.index("local toggle")]
    client += selector[selector.index("local info="):selector.index("local list=")]
    client += selector[selector.index("local seq="):].replace("travel.OnClientEvent","remote.OnClientEvent")
    module=item(xml,name,installer)
    item(module,"Plan",'return game:GetService("HttpService"):JSONDecode([==['+json.dumps(plan)+']==])')
    # Keep only human-readable station order, prompt labels and delays at runtime.
    route = ["-- Station ID, action and delay in seconds", "return {"]
    for station,label,delay in plan["steps"]:
        assert isinstance(delay,int) and delay >= 0
        route.append("    {" + ", ".join(json.dumps(x,ensure_ascii=False) for x in (station,label,delay)) + "},")
    item(module,"Route","\n".join(route+["}", ""]))
    item(module,"Steps",(HERE/"Steps.luau").read_text())
    item(module,"Orders",server,"Script")
    item(module,"StationUI",client,"Script",True)
    for i,n in enumerate(xml.iter("Item")): n.set("referent","RBX"+str(i))
    ET.ElementTree(xml).write(path,encoding="utf-8")

for name in ["Cozy Village","Fishing Wharf",*plans]:
    slug=name.replace(" ","-")
    folder=dest/slug
    folder.mkdir()
    special=name not in plans
    module={"Cozy Village":"Village","Fishing Wharf":"Wharf"}.get(name,name)
    model=folder/(slug+".rbxmx")
    if special:
        base=village if module=="Village" else wharf
        ids=json.loads((base/"manifest.json").read_text())["assets"]
        shutil.copyfile(base/(module+".rbxmx"),model)
        route=("Collect mail → deliver at Orchard Post → spend a stamp" if module=="Village"
               else "Set pot → wait four seconds → haul → sell at the counter")
    else:
        plan=plans[name]
        ids=plan["assets"]
        assert set(ids)=={r[0] for r in plan["rows"]}
        workshop(model,name,plan)
        route=" → ".join(s[1] for s in plan["steps"])
    assert seen.isdisjoint(ids)
    seen.update(ids)
    records={k:assets[k] for k in ids}
    combine(records)
    verify_library(records)
    (OUT/"Library.glb").rename(folder/(slug+".glb"))
    tree=ET.parse(model)
    assert tree.find("Item/Properties/string").text==module
    for j,n in enumerate(tree.iter("Item")):
        src=n.find("Properties/ProtectedString").text
        assert "StarterKitTravel" not in src and "StarterMeshes" not in src
        (scripts/f"{slug}-{j}.luau").write_text(src)
    for view in (["Wharf Market","Wharf Landing"] if module=="Wharf" else [name]):
        pic=previews/(view+".png")
        Image.open(pic).verify()
        shutil.copyfile(pic,folder/pic.name)
    sources=json.loads((OUT/"sources.json").read_text())
    (folder/"sources.json").write_text(json.dumps({k:sources[k] for k in ids},indent=2))
    shutil.copyfile(OUT/"LICENSE",folder/"LICENSE")
    command=f'local kit=require(game.ServerStorage["{module}"])(workspace["{slug}"]'+(', "Market"' if module=="Wharf" else '')+'); game:GetService("Selection"):Set({kit})'
    note={"Wharf":'Replace "Market" with "Landing" for the alternate layout in a fresh place. Water is decorative and the boat is moored.',"Parcel Depot":"The two courier figures are static."}.get(module,"")
    (folder/"Listing.txt").write_text(f"{name} Starter Kit\n\n{len(ids)} distinct low-poly meshes with a scripted demo. {route}. {note}\nOriginal geometry CC0 1.0. Code MIT.\n")
    (folder/"START-HERE.md").write_text(f"""# {name} Starter Kit

1. In a fresh unpublished place move the SpawnLocation clear of the origin. Import {slug}.glb with Meter, Front, Top, Anchored, one Model, Merge Meshes off. Keep {len(ids)} named MeshParts. Name the Workspace model {slug}. Leave cloud uploads off for rehearsal.
2. Under ServerStorage use Insert → Import Roblox Model for {model.name}. Check for the ModuleScript named {module}. Review its source before running.
3. In Edit mode run this once in the Command Bar.

```luau
{command}
```

{note}

4. Play and test {route}. Stop and inspect the assembled Workspace model, including door clearance where applicable.
5. For a private Roblox upload, repeat in a clean place using the desired creator for mesh uploads. Check mesh permissions and moderation. Select only the assembled {name} Starter Kit in Workspace and use Save to Roblox under the same creator. Keep distribution off. Never upload the installer, source grid or test place. Verify the private model by reinserting it into a blank place.

This package contains a Studio assembly step. Previews show original geometry. Hosted validation does not verify Roblox asset permissions or live multiplayer.
""")
    (folder/"SHA256SUMS").write_text("".join(sha256(f.read_bytes()).hexdigest()+"  "+f.name+"\n" for f in sorted(folder.iterdir())))
    archive=shutil.make_archive(str(archives/slug),"zip",folder)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist())=={f.name for f in folder.iterdir()}
    print("Standalone",slug,len(ids))
assert seen==set(assets) and len(list(archives.glob("*.zip")))==13
