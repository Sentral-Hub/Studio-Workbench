local Players = game:GetService("Players")
local use = require(script.Parent.Fishing)
local root = script.Parent
local sessions = {}
local rng = Random.new()
Players.PlayerRemoving:Connect(function(p) sessions[p] = nil end)

local function feedback(player, message)
    local gui = player:FindFirstChildOfClass("PlayerGui")
    if not gui or not message then return end
    local prior = gui:FindFirstChild("WharfNotice")
    if prior then prior:Destroy() end
    local panel = Instance.new("ScreenGui")
    panel.Name = "WharfNotice"
    local text = Instance.new("TextLabel")
    text.Text = message
    text.Font = Enum.Font.GothamMedium
    text.TextWrapped = true
    text.TextSize = 17
    text.Size = UDim2.new(.84,0,0,66)
    text.AnchorPoint = Vector2.new(.5,0)
    text.Position = UDim2.fromScale(.5,.08)
    text.BackgroundColor3 = Color3.fromRGB(39,78,73)
    text.TextColor3 = Color3.fromRGB(255,231,180)
    Instance.new("UICorner",text)
    text.Parent = panel
    panel.Parent = gui
    game:GetService("Debris"):AddItem(panel,4)
end

local function bind(prompt)
    local art = prompt.Parent
    local action = prompt:GetAttribute("Station")
    prompt.Triggered:Connect(function(player)
        local char = player.Character
        local h = char and char:FindFirstChildOfClass("Humanoid")
        local p = char and char:FindFirstChild("HumanoidRootPart")
        if not p or not h or h.Health <= 0 or not prompt.Enabled or not art.Anchored
            or not prompt:IsDescendantOf(root) or not root:IsDescendantOf(workspace)
            or (p.Position-art.Position).Magnitude > 9 then return end
        local now = os.clock()
        local state = sessions[player] or {coins=0, nextUse=0}
        if now < state.nextUse then return end
        local ray = RaycastParams.new()
        ray.FilterType = Enum.RaycastFilterType.Exclude
        ray.FilterDescendantsInstances = {char,art.Parent}
        if workspace:Raycast(p.Position,art.Position-p.Position,ray) then return end
        sessions[player] = state
        state.nextUse = now + .5
        local message = use(state,action,now,rng:NextInteger(1,4))
        feedback(player,message)
    end)
end

for _,obj in root:GetDescendants() do
    if obj:IsA("ProximityPrompt") and obj:GetAttribute("Station") then bind(obj) end
end
