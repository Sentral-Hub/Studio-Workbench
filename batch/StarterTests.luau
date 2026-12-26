-- Test harness only. Drag into ServerScriptService in an unpublished baseplate.
local RunService = game:GetService("RunService")
if not RunService:IsStudio() or not RunService:IsServer() then return end
local Players = game:GetService("Players")
local storage = game:GetService("ServerStorage")
local replicated = game:GetService("ReplicatedStorage")
assert(not replicated:FindFirstChild("StarterKitTravel"),"Insert the test runner only once")
local remote = Instance.new("RemoteEvent")
remote.Name = "StarterKitTravel"
local menu = require(script.Menu)
local library = workspace:FindFirstChild("StarterMeshes")
local meshes = {}
local issue
if library and library:IsA("Model") then
    for _,obj in library:GetDescendants() do
        if obj:IsA("MeshPart") then
            if meshes[obj.Name] then issue="Duplicate mesh: "..obj.Name end
            meshes[obj.Name] = obj
        end
    end
    local count=0
    for _ in meshes do count+=1 end
    if not issue and count~=151 then
        issue=("Expected 151 meshes, found %d. Import StarterMeshes without merging."):format(count)
    end
    library.Parent = storage
else
    issue = "Import StarterMeshes.glb as one model named StarterMeshes in Workspace."
end

local loaded, busy, last = {}, {}, {}
local function mount(entry)
    local name,coords = entry[1],entry[2]
    local offset = Vector3.new(table.unpack(coords))
    local hint
    if entry[4] == "Village" or entry[4] == "Wharf" then
        local module = script[entry[4]]
        local plan = require(module.Plan)
        local pieces = Instance.new("Model")
        pieces.Name = "Library"
        for id in (plan.assets or plan[1]) do
            local mesh = assert(meshes[(id:gsub("%.","_"))],"Missing mesh "..id)
            local copy = mesh:Clone()
            copy.Anchored = true
            copy.Parent = pieces
        end
        pieces.Parent = workspace
        local root = require(module)(pieces,entry[5])
        local archive = storage:FindFirstChild(root.Name)
        if archive then archive.Name = name.." Templates" end
        root.Name = name
        root:PivotTo(CFrame.new(offset)*root:GetPivot())
        hint = if entry[4]=="Village" then "Collect mail at the letter pillar" else "Set the lobster pot"
    else
        hint = require(script.Workshop)(name,meshes,offset,remote)
    end
    return {offset+Vector3.new(table.unpack(entry[3])),hint}
end

remote.OnServerEvent:Connect(function(player,index)
    if type(index)~="number" or index%1~=0 or not menu[index] then return end
    local now = os.clock()
    if now-(last[player] or -5)<.6 then return end
    last[player]=now
    if issue then remote:FireClient(player,issue) return end
    if busy[index] then remote:FireClient(player,"Loading, select again shortly") return end
    if not loaded[index] then
        busy[index]=true
        local ok,result = pcall(mount,menu[index])
        busy[index]=nil
        if not ok then
            warn(result)
            remote:FireClient(player,"Check Studio Output: "..tostring(result))
            return
        end
        loaded[index]=result
    end
    local character = player.Character
    local h = character and character:FindFirstChildOfClass("Humanoid")
    if not h or h.Health<=0 then return end
    if h.Sit then h.Sit=false task.wait(.15) end
    local target = loaded[index][1]
    character:PivotTo(CFrame.new(target))
    local part = character:FindFirstChild("HumanoidRootPart")
    if part then part.AssemblyLinearVelocity=Vector3.zero end
    remote:FireClient(player,menu[index][1].."  /  "..loaded[index][2])
end)
Players.PlayerRemoving:Connect(function(player) last[player]=nil end)
remote.Parent = replicated
local function join(player)
    local gui = player:WaitForChild("PlayerGui",15)
    if not gui or gui:FindFirstChild("StarterKitMenu") then return end
    local screen = Instance.new("ScreenGui")
    screen.Name = "StarterKitMenu"
    screen.ResetOnSpawn = false
    script.Menu:Clone().Parent = screen
    script.Selector:Clone().Parent = screen
    if issue then warn(issue) end
    screen.Parent = gui
end
Players.PlayerAdded:Connect(join)
for _,player in Players:GetPlayers() do task.spawn(join,player) end
