local screen = script.Parent
local travel = game:GetService("ReplicatedStorage"):WaitForChild("StarterKitTravel")
local menu = require(screen.Menu)
-- Display only this player's current station, including on streamed re-entry.
local player = game:GetService("Players").LocalPlayer
local tags = game:GetService("CollectionService")
local watchers = {}
local function bind(prompt)
    if watchers[prompt] then return end
    local key = prompt:GetAttribute("ProgressKey")
    if not key then return end
    local function refresh()
        prompt.Enabled = (player:GetAttribute(key) or 1)==prompt:GetAttribute("StepIndex")
    end
    watchers[prompt] = player:GetAttributeChangedSignal(key):Connect(refresh)
    refresh()
end
tags:GetInstanceRemovedSignal("StarterWorkshopStep"):Connect(function(prompt)
    if watchers[prompt] then watchers[prompt]:Disconnect() watchers[prompt]=nil end
end)
tags:GetInstanceAddedSignal("StarterWorkshopStep"):Connect(bind)
for _,prompt in tags:GetTagged("StarterWorkshopStep") do bind(prompt) end

local function control(class,text,y)
    local v = Instance.new(class)
    v.BackgroundColor3 = Color3.fromRGB(23,51,60)
    v.TextColor3 = Color3.fromRGB(255,243,210)
    v.Font = Enum.Font.GothamMedium
    v.TextSize = 14
    v.TextWrapped = true
    v.Size = UDim2.fromOffset(184,34)
    v.Position = UDim2.fromOffset(12,y)
    v.Text = text
    Instance.new("UICorner",v).CornerRadius=UDim.new(0,7)
    v.Parent=screen
    return v
end
local toggle=control("TextButton","Starter kits   -",8)
toggle.BackgroundColor3=Color3.fromRGB(21,106,102)
local info=control("TextLabel","",8)
info.AnchorPoint=Vector2.new(.5,1)
info.Position=UDim2.new(.5,0,1,-12)
info.Size=UDim2.new(.7,0,0,48)
info.Visible=false
local list=Instance.new("ScrollingFrame")
list.Name="Destinations"
list.BackgroundTransparency=1
list.BorderSizePixel=0
list.Position=UDim2.fromOffset(0,46)
list.Size=UDim2.new(0,210,1,-116)
list.CanvasSize=UDim2.fromOffset(0,#menu*38)
list.ScrollBarThickness=6
list.ScrollingDirection=Enum.ScrollingDirection.Y
list.Parent=screen
local buttons={}
local function show(open)
    list.Visible=open
    toggle.Text=if open then "Starter kits   -" else "Starter kits   +"
end
for i,row in menu do
    local button=control("TextButton",row[1],(i-1)*38)
    button.Parent=list
    buttons[i]=button
    button.Activated:Connect(function()
        travel:FireServer(i)
        show(false)
    end)
end
toggle.Activated:Connect(function() show(not list.Visible) end)
local seq=0
travel.OnClientEvent:Connect(function(message)
    seq+=1
    local token=seq
    info.Text=message
    info.Visible=true
    task.delay(5,function() if token==seq then info.Visible=false end end)
end)
