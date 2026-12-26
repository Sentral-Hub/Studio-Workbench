local Players = game:GetService("Players")
local advance = require(script.Parent.Steps)
local plans = require(script.Parent.WorkshopPlan)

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


return function(key, meshes, offset, remote)
    local plan = plans[key]
    local root = Instance.new("Model")
    root.Name = key.." Starter Kit"
    local pad = block(root,"Floor",metres(12,.24,11),metres(0,-.12,0))
    pad.Material = if table.find({"Market Garden","Cacao Orchard","Trained Fruit Orchard","Maple Sugar Camp"},key) then Enum.Material.Grass else Enum.Material.WoodPlanks
    pad.Color = Color3.fromRGB(table.unpack(plan.color))
    pad.Transparency = 0
    local sessions = {}
    Players.PlayerRemoving:Connect(function(player) sessions[player]=nil end)
    local objects = {}
    for _, row in plan.rows do
        local id,x,y,z,yaw = table.unpack(row)
        local obj = template(id,plan.assets[id],meshes[(id:gsub("%.","_"))])
        obj:PivotTo(CFrame.new(metres(x,y,z))*CFrame.Angles(0,math.rad(yaw),0))
        obj.Parent = root
        objects[id] = objects[id] or obj
    end
    local progress = "Workshop_"..key:gsub(" ","_")
    for i,step in plan.steps do
        local obj = objects[step[1]]
        local prompt = Instance.new("ProximityPrompt")
        prompt.ActionText = step[2]
        prompt.ObjectText = obj.Name
        prompt.MaxActivationDistance = 8
        prompt.HoldDuration = .3
        prompt.RequiresLineOfSight = false
        prompt:SetAttribute("ProgressKey",progress)
        prompt:SetAttribute("StepIndex",i)
        prompt:AddTag("StarterWorkshopStep")
        prompt.Parent = obj.Artwork
        prompt.Triggered:Connect(function(player)
            local char = player.Character
            local human = char and char:FindFirstChildOfClass("Humanoid")
            local pivot = char and char:FindFirstChild("HumanoidRootPart")
            if not human or human.Health<=0 or not pivot or not prompt.Enabled then return end
            local delta = obj.Artwork.Position - pivot.Position
            if delta.Magnitude > 8 or not obj:IsDescendantOf(workspace) then return end
            local now = os.clock()
            local state = sessions[player] or {index=1, ready=0, finished=0, cooldown=0}
            if now < state.cooldown then return end
            local filter = RaycastParams.new()
            filter.FilterType = Enum.RaycastFilterType.Exclude
            filter.FilterDescendantsInstances = {char,obj}
            if workspace:Raycast(pivot.Position,delta,filter) then return end
            sessions[player] = state
            state.cooldown = now+.45
            local message = advance(state,plan.steps,i,now)
            player:SetAttribute(progress,state.index)
            remote:FireClient(player,message)
        end)
    end
    root.WorldPivot = CFrame.identity
    root:PivotTo(CFrame.new(offset))
    root.Parent = workspace
    return plan.steps[1][2]
end
