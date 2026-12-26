-- Run in edit mode with the imported GLB model as the only argument.
local plan = require(script.Plan)
local scale = 1 / 0.28
local function metres(x, y, z)
    return Vector3.new(x, y, z) * scale
end

local function block(parent, name, size, position, kind)
    local part = Instance.new(kind or "Part")
    part.Name = name
    part.Size = size
    part.CFrame = CFrame.new(position)
    part.Anchored = true
    part.CanTouch = part:IsA("Seat")
    part.Transparency = 1
    part.CastShadow = false
    part.Parent = parent
    return part
end

local function template(key, info, source)
    local model = Instance.new("Model")
    model.Name = info.name
    model:SetAttribute("FoundryId", key)
    local visual = source:Clone()
    visual:ClearAllChildren()
    visual.Name = "Artwork"
    visual.Size = metres(table.unpack(info.dimensions_m))
    local low = metres(table.unpack(info.bounds_m[1]))
    -- Studio's Front/Top GLB import stores artwork facing local -Z.
    -- Restore Foundry +Z while leaving catalog proxies in model axes.
    visual.CFrame = CFrame.new(low + visual.Size / 2) * CFrame.Angles(0,math.pi,0)
    visual.Anchored = true
    visual.CanCollide = false
    visual.CanTouch = false
    visual.CanQuery = false
    visual.Parent = model
    for _, box in ipairs(info.collision_boxes_m) do
        block(model,"Collision",metres(table.unpack(box.size)),metres(table.unpack(box.center)))
    end
    visual.PivotOffset = visual.CFrame:Inverse()
    model.PrimaryPart = visual
    return model
end

local stations = {
    ["brinehook.trap"] = {"Pot","Set / haul pot"},
    ["brinehook.catch"] = {"Market","Sell catch"},
    ["brinebell.counter"] = {"Market","Sell catch"},
    ["brinebell.price"] = {"Prices","Check prices"},
}

return function(library, variant)
    variant = variant or "Market"
    local rows = assert(plan.layouts[variant], "Choose Market or Landing")
    local title = "Fishing Wharf Starter Kit"
    local storage = game:GetService("ServerStorage")
    assert(not workspace:FindFirstChild(title) and not storage:FindFirstChild(title), "Wharf already installed")
    assert(library and library:IsA("Model") and library.Parent == workspace, "Select the imported Library model")
    local sources = {}
    for _,mesh in library:GetDescendants() do
        if mesh:IsA("MeshPart") then
            assert(not sources[mesh.Name], "Duplicate mesh: "..mesh.Name)
            sources[mesh.Name] = mesh
        end
    end
    local archive = Instance.new("Folder")
    archive.Name = title
    local templates = {}
    for key,info in plan.assets do
        local name = key:gsub("%.","_")
        local source = assert(sources[name], "Missing mesh: "..name)
        templates[key] = template(key,info,source)
        templates[key].Parent = archive
    end

    local root = Instance.new("Model")
    root.Name = title
    root:SetAttribute("Layout",variant)
    local deck = Instance.new("Folder",root)
    deck.Name = "Wharf"
    for _,row in rows do
        local key,x,y,z = table.unpack(row)
        local obj = templates[key]:Clone()
        obj:PivotTo(CFrame.new(metres(x,y,z)))
        obj.Parent = deck
        local action = stations[key]
        if action then
            local prompt = Instance.new("ProximityPrompt")
            prompt.ObjectText = obj.Name
            prompt.ActionText = action[2]
            prompt:SetAttribute("Station",action[1])
            prompt.MaxActivationDistance = 9
            prompt.RequiresLineOfSight = false
            prompt.HoldDuration = .25
            prompt.Parent = obj.Artwork
        end
    end

    -- Shore and water are separate so a builder can replace the backdrop.
    local setting = Instance.new("Folder",root)
    setting.Name = "Demo Shore"
    local bank = block(setting,"Landing",metres(12,.9,5),metres(-1,.45,4.5))
    bank.Material = Enum.Material.Sand
    bank.Color = Color3.fromRGB(228,202,146)
    bank.Transparency = 0
    local sea = block(setting,"Decorative water",metres(12,.12,8),metres(-1,.07,-2))
    sea.Material = Enum.Material.SmoothPlastic
    sea.Color = Color3.fromRGB(54,163,175)
    sea.Transparency = .15
    sea.CanCollide = false
    sea.CanQuery = false
    root.WorldPivot = CFrame.identity
    script.Fishing:Clone().Parent = root
    local start = script.Start:Clone()
    start.Parent = root
    start.Enabled = true
    archive.Parent = storage
    library.Parent = archive
    root.Parent = workspace
    return root
end
