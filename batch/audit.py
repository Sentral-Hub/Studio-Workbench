"""Run from foundry on GitHub Actions. Compare actual packaged XML, not live assets."""
from pathlib import Path
from xml.etree import ElementTree as ET
import hashlib
import json
import re
import runpy
import shutil

root = Path(__file__).resolve().parent
build = Path("build")
kits = build/"individual-kits"
archives = build/"kit-archives"
controls = {"Cozy-Village": {"Start","Controller","Errands"}, "Fishing-Wharf":{"Start","Fishing"}}
# Generate the baseline from the exact original installer builder with the same GLBs.
context = runpy.run_path(str(root/"build.py"))
kits.rename(build/"candidate")
archives.rename(build/"candidate-zips")
context["scripts"] = build/"baseline-luau"
context["scripts"].mkdir()
runpy.run_path("../baseline/batch/individual.py",init_globals=context)
kits.rename(build/"baseline")
archives.rename(build/"baseline-zips")
(build/"candidate").rename(kits)
(build/"candidate-zips").rename(archives)
assert len(list(kits.iterdir())) == 13
out = build/"workshop-review"
out.mkdir()
tests = build/"runtime-tests"
tests.mkdir()
report = []
def read(folder):
    doc = ET.parse(folder/(folder.name+".rbxmx"))
    def name(n): return n.find("Properties/string[@name='Name']").text
    def src(n): return n.find("Properties/ProtectedString").text
    installer = doc.find("Item")
    children = installer.findall("Item")
    scripts = {name(n):src(n) for n in children}
    assert len(children)==len(scripts)
    for n in children:
        assert n.get("class") in {"ModuleScript","Script"} and not n.findall("Item")
        if n.get("class")=="Script":
            assert n.find("Properties/bool[@name='Disabled']").text=="true"
    return src(installer),scripts
def payload(s):
    return json.loads(s.split("[==[",1)[1].split("]==]",1)[0])
def stats(files):
    return sum(len(s.encode()) for s in files.values()),max(len(line) for s in files.values() for line in s.splitlines())
for folder in sorted(kits.iterdir()):
    slug = folder.name
    old = build/"baseline"/slug
    installer,files = read(folder)
    previous,before = read(old)
    for p in old.iterdir():
        if slug in controls or p.suffix not in {".rbxmx"} and p.name!="SHA256SUMS":
            assert p.read_bytes()==(folder/p.name).read_bytes(),p
    if slug in controls:
        targets = controls[slug]
        assert set(files)==targets|{"Plan"} and "script.Plan:Clone()" not in installer
        assert all("script."+k+":Clone()" in installer for k in targets)
        del before["Plan"]
    else:
        assert "script:GetChildren()" in previous and "script:GetChildren()" not in installer
        targets = set(re.findall(r'install\("(\w+)", "',installer))
        assert targets=={"Orders","StationUI","Steps","Route"}
        assert set(files)==targets|{"Plan"} and before["Plan"]==files["Plan"]
        assert before["Steps"]==files["Steps"]
        assert before["StationUI"].replace("local root=script.Parent\n","local root=script.Parent.Parent\n")==files["StationUI"]
        steps=payload(before["Plan"])["steps"]
        rows=[json.loads(line.strip().rstrip(",").replace("{","[").replace("}","]")) for line in files["Route"].splitlines() if line.strip().startswith("{")]
        assert rows==steps
        assert 'require(script.Parent.Route)' in files["Orders"] and "advance(state,route,i,now)" in files["Orders"]
        shutil.copyfile(archives/(slug+".zip"),out/(slug+".zip"))
        (tests/(slug+".luau")).write_text(files["Route"])
    runtime={k:files[k] for k in targets}
    for k,s in runtime.items():
        assert not re.search(r'JSONDecode|HttpService|\b(?:getfenv|setfenv|loadstring|LoadAsset(?:Async)?|LinkedSource)\b|require\s*\(\s*\d',s),(slug,k)
        for arg in re.findall(r'\brequire\s*\(([^)]+)\)',s):
            assert arg.startswith("script.Parent.") and arg.split(".")[-1] in targets,(slug,k,arg)
    print("REVIEW",slug,stats(before),stats(runtime),sorted(targets),flush=True)
    report.append(dict(kit=slug,control=slug in controls,original_bytes_and_max_line=stats(before),
        new_bytes_and_max_line=stats(runtime),runtime=sorted(targets),
        package_sha256=hashlib.sha256((folder/(slug+".rbxmx")).read_bytes()).hexdigest()))
assert len(list(out.glob("*.zip")))==11
(out/"comparison.json").write_text(json.dumps(report,indent=2))
shutil.copyfile(root/"Steps.luau",tests/"Steps.luau")
route_tests = ['local advance = require("./Steps")']
for file in sorted(tests.glob("*-*.luau")):
    route_tests.append('local route = require("./'+file.stem+'")')
    route_tests.append("""
do
    local state = {index=1,ready=0,finished=0}
    advance(state,route,2,0)
    assert(state.index==1)
    for i,row in route do
        local now = state.ready
        advance(state,route,i,now)
        assert(state.ready==now+row[3])
        if row[3]>0 then
            local index=state.index
            advance(state,route,index,now)
            assert(state.index==index)
        end
    end
    assert(state.finished==1 and state.index==1)
end
""")
(tests/"verify.luau").write_text("\n".join(route_tests))
