local screen = script.Parent
local travel = game:GetService("ReplicatedStorage"):WaitForChild("StarterKitTravel")
local menu = require(screen.Menu)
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
local buttons={}
local function show(open)
    for _,v in buttons do v.Visible=open end
    toggle.Text=if open then "Starter kits   -" else "Starter kits   +"
end
for i,row in menu do
    local button=control("TextButton",row[1],8+i*38)
    buttons[i]=button
    button.Activated:Connect(function()
        travel:FireServer(i)
        show(false)
    end)
end
toggle.Activated:Connect(function() show(not buttons[1].Visible) end)
local seq=0
travel.OnClientEvent:Connect(function(message)
    seq+=1
    local token=seq
    info.Text=message
    info.Visible=true
    task.delay(5,function() if token==seq then info.Visible=false end end)
end)
