-- FRONTLINE: responsive tactical menu, first-person camera and combat HUD.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContextActionService = game:GetService("ContextActionService")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("FRONTLINE")
local actionEvent = remotes:WaitForChild("Action")
local stateEvent = remotes:WaitForChild("State")
local gui = Instance.new("ScreenGui")
gui.Name = "FRONTLINE_UI"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = 20
gui.Parent = player:WaitForChild("PlayerGui")

local palette = {
	bg = Color3.fromRGB(13,17,17), panel = Color3.fromRGB(22,28,27),
	panel2 = Color3.fromRGB(31,39,37), accent = Color3.fromRGB(199,166,91),
	text = Color3.fromRGB(233,235,226), muted = Color3.fromRGB(143,153,146),
	blue = Color3.fromRGB(94,151,188), red = Color3.fromRGB(187,103,82),
}
local function corner(obj, radius)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius or 8)
	c.Parent = obj
end
local function stroke(obj, color, transparency)
	local s = Instance.new("UIStroke")
	s.Color = color
	s.Transparency = transparency or 0
	s.Thickness = 1
	s.Parent = obj
end
local function text(parent, value, size, color, font)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Text = value
	t.TextColor3 = color or palette.text
	t.TextSize = size or 16
	t.Font = font or Enum.Font.Gotham
	t.TextXAlignment = Enum.TextXAlignment.Left
	t.TextWrapped = true
	t.Parent = parent
	return t
end
local function button(parent, title, size, position, color)
	local b = Instance.new("TextButton")
	b.Size, b.Position = size, position
	b.BackgroundColor3 = color or palette.panel2
	b.AutoButtonColor = true
	b.Text = title
	b.TextColor3 = palette.text
	b.TextSize = 17
	b.Font = Enum.Font.GothamBold
	b.Parent = parent
	corner(b, 7)
	stroke(b, color or palette.accent, 0.45)
	return b
end

-- Full-screen atmospheric overlay; game camera remains visible behind the menu.
local shade = Instance.new("Frame")
shade.Size = UDim2.fromScale(1,1)
shade.BackgroundColor3 = palette.bg
shade.BackgroundTransparency = 0.52
shade.Parent = gui
local gradient = Instance.new("UIGradient")
gradient.Color = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(13,19,18)),
	ColorSequenceKeypoint.new(0.52, Color3.fromRGB(22,27,25)),
	ColorSequenceKeypoint.new(1, Color3.fromRGB(10,14,14)),
})
gradient.Rotation = 18
gradient.Parent = shade

local menu = Instance.new("Frame")
menu.AnchorPoint = Vector2.new(0.5,0.5)
menu.Position = UDim2.fromScale(0.5,0.52)
menu.Size = UDim2.new(0.82,0,0.84,0)
menu.BackgroundColor3 = palette.bg
menu.BackgroundTransparency = 0.12
menu.Parent = shade
corner(menu, 12)
stroke(menu, palette.accent, 0.28)
local sizeConstraint = Instance.new("UISizeConstraint")
sizeConstraint.MaxSize = Vector2.new(760,560)
sizeConstraint.MinSize = Vector2.new(300,300)
sizeConstraint.Parent = menu

local kicker = text(menu, "TACTICAL COMBAT  /  SEASON 01", 11, palette.accent, Enum.Font.GothamBold)
kicker.Position = UDim2.new(0.08,0,0.07,0)
kicker.Size = UDim2.new(0.84,0,0.06,0)
local logo = text(menu, "FRONTLINE", 44, palette.text, Enum.Font.GothamBlack)
logo.Position = UDim2.new(0.075,0,0.13,0)
logo.Size = UDim2.new(0.85,0,0.16,0)
local subtitle = text(menu, "DEPLOY  /  CHOOSE YOUR OPERATION", 12, palette.muted, Enum.Font.GothamMedium)
subtitle.Position = UDim2.new(0.08,0,0.30,0)
subtitle.Size = UDim2.new(0.84,0,0.06,0)

local modeTitle = text(menu, "SELECT MODE", 12, palette.accent, Enum.Font.GothamBold)
modeTitle.Position = UDim2.new(0.08,0,0.42,0)
modeTitle.Size = UDim2.new(0.84,0,0.06,0)
local tdm = button(menu, "TEAM DEATHMATCH\n\nTwo squads · team score", UDim2.new(0.40,0,0.23,0), UDim2.new(0.08,0,0.51,0), palette.panel2)
local ffa = button(menu, "FREE FOR ALL\n\nEvery operator for themselves", UDim2.new(0.40,0,0.23,0), UDim2.new(0.52,0,0.51,0), palette.panel2)
tdm.Name, ffa.Name = "Mode_TDM", "Mode_FFA"
tdm.TextSize, ffa.TextSize = 14, 14
local profile = text(menu, "LEVEL 01     XP 0 / 250     CREDITS 0", 12, palette.muted, Enum.Font.GothamMedium)
profile.Position = UDim2.new(0.08,0,0.82,0)
profile.Size = UDim2.new(0.84,0,0.08,0)
local notice = text(menu, "FIELD REPORT  /  Urban training sector", 11, palette.muted)
notice.Position = UDim2.new(0.08,0,0.91,0)
notice.Size = UDim2.new(0.84,0,0.05,0)

local hud = Instance.new("Frame")
hud.BackgroundTransparency = 1
hud.Size = UDim2.fromScale(1,1)
hud.Visible = false
hud.Parent = gui
local top = Instance.new("Frame")
top.Size = UDim2.new(0,280,0,54)
top.Position = UDim2.new(0.5,-140,0,18)
top.BackgroundColor3 = palette.bg
top.BackgroundTransparency = 0.18
top.Parent = hud
corner(top, 8)
stroke(top, palette.accent, 0.55)
local modeLabel = text(top, "FRONTLINE  /  DEPLOYED", 13, palette.accent, Enum.Font.GothamBold)
modeLabel.Position = UDim2.new(0,14,0,7)
modeLabel.Size = UDim2.new(1,-28,0,18)
local scoreLabel = text(top, "ALPHA  0     —     0  BRAVO", 13, palette.text, Enum.Font.GothamMedium)
scoreLabel.Position = UDim2.new(0,14,0,28)
scoreLabel.Size = UDim2.new(1,-28,0,18)

local ammoLabel = text(hud, "30  /  120", 23, palette.text, Enum.Font.GothamBold)
ammoLabel.AnchorPoint = Vector2.new(1,1)
ammoLabel.Position = UDim2.new(1,-32,1,-28)
ammoLabel.Size = UDim2.new(0,190,0,38)
ammoLabel.TextXAlignment = Enum.TextXAlignment.Right
local weaponLabel = text(hud, "RIFLE  /  5.56", 11, palette.muted, Enum.Font.GothamMedium)
weaponLabel.AnchorPoint = Vector2.new(1,1)
weaponLabel.Position = UDim2.new(1,-34,1,-66)
weaponLabel.Size = UDim2.new(0,190,0,22)
weaponLabel.TextXAlignment = Enum.TextXAlignment.Right

local cross = Instance.new("Frame")
cross.BackgroundTransparency = 1
cross.AnchorPoint = Vector2.new(0.5,0.5)
cross.Position = UDim2.fromScale(0.5,0.5)
cross.Size = UDim2.fromOffset(28,28)
cross.Parent = hud
for _, spec in ipairs({
	{UDim2.fromOffset(2,8), UDim2.new(0.5,-1,0,0)},
	{UDim2.fromOffset(2,8), UDim2.new(0.5,-1,1,-8)},
	{UDim2.fromOffset(8,2), UDim2.new(0,0,0.5,-1)},
	{UDim2.fromOffset(8,2), UDim2.new(1,-8,0.5,-1)},
}) do
	local tick = Instance.new("Frame")
	tick.Size, tick.Position = spec[1], spec[2]
	tick.BackgroundColor3 = palette.text
	tick.BorderSizePixel = 0
	tick.Parent = cross
end
local toast = text(hud, "", 14, palette.text, Enum.Font.GothamBold)
toast.AnchorPoint = Vector2.new(0.5,0.5)
toast.Position = UDim2.new(0.5,0,0.64,0)
toast.Size = UDim2.new(0.7,0,0,34)
toast.TextXAlignment = Enum.TextXAlignment.Center

local function refreshProfile()
	local stats = player:FindFirstChild("leaderstats")
	if not stats then return end
	local xp, coins, level = stats:FindFirstChild("XP"), stats:FindFirstChild("Coins"), stats:FindFirstChild("Level")
	if xp and coins and level then
		profile.Text = string.format("LEVEL %02d     XP %d / %d     CREDITS %d", level.Value, xp.Value, level.Value*250, coins.Value)
	end
end
task.spawn(function()
	local stats = player:WaitForChild("leaderstats", 15)
	if stats then
		for _, v in ipairs(stats:GetChildren()) do
			if v:IsA("ValueBase") then v.Changed:Connect(refreshProfile) end
		end
		stats.ChildAdded:Connect(function(v)
			if v:IsA("ValueBase") then v.Changed:Connect(refreshProfile); refreshProfile() end
		end)
		refreshProfile()
	end
end)
local function deploy(selected)
	actionEvent:FireServer("ChooseMode", selected)
end
tdm.Activated:Connect(function() deploy("TDM") end)
ffa.Activated:Connect(function() deploy("FFA") end)

local toastId = 0
local function showToast(message)
	toastId += 1
	local id = toastId
	toast.Text = message
	task.delay(2.4, function() if toastId == id then toast.Text = "" end end)
end
stateEvent.OnClientEvent:Connect(function(kind, a, b)
	if kind == "Mode" then
		shade.Visible, hud.Visible = false, true
		modeLabel.Text = a == "TDM" and "FRONTLINE  /  TEAM DEATHMATCH" or "FRONTLINE  /  FREE FOR ALL"
		player.CameraMode = Enum.CameraMode.LockFirstPerson
		if UserInputService.TouchEnabled then
			top.Position = UDim2.new(0.5,-140,0,52)
			ammoLabel.AnchorPoint = Vector2.new(1,0)
			ammoLabel.Position = UDim2.new(1,-24,0,76)
			weaponLabel.AnchorPoint = Vector2.new(1,0)
			weaponLabel.Position = UDim2.new(1,-26,0,106)
		end
		if not reloadBound then
			ContextActionService:BindAction("FRONTLINE_Reload", reloadAction, true, Enum.KeyCode.R)
			ContextActionService:SetTitle("FRONTLINE_Reload", "RELOAD")
			ContextActionService:SetPosition("FRONTLINE_Reload", UDim2.new(0.76,0,0.45,0))
			reloadBound = true
		end
	elseif kind == "ModeAvailable" then
		notice.Text = "MATCH ACTIVE  /  " .. (a == "TDM" and "Team Deathmatch" or "Free For All")
	elseif kind == "Score" then
		scoreLabel.Text = string.format("ALPHA  %d     —     %d  BRAVO", a, b)
	elseif kind == "Ammo" then
		ammoLabel.Text = string.format("%02d  /  %03d", a, b)
	elseif kind == "Reloading" then
		showToast("RELOADING")
	elseif kind == "Notice" then
		showToast(a)
	end
end)
local function reloadAction(_, inputState)
	if inputState == Enum.UserInputState.Begin then actionEvent:FireServer("Reload") end
	return Enum.ContextActionResult.Sink
end
local reloadBound = false

local hooked = {}
local function connectTool(tool)
	if not tool:IsA("Tool") or tool.Name ~= "FRONTLINE_Rifle" or hooked[tool] then return end
	hooked[tool] = true
	tool.Activated:Connect(function()
		if not hud.Visible then return end
		local camera = workspace.CurrentCamera
		if not camera then return end
		local ray = camera:ViewportPointToRay(camera.ViewportSize.X/2, camera.ViewportSize.Y/2)
		actionEvent:FireServer("Fire", ray.Direction)
		camera.CFrame = camera.CFrame * CFrame.Angles(math.rad(-0.7), math.rad(math.random(-5,5)/100), 0)
	end)
end
local function watch(container)
	for _, item in ipairs(container:GetChildren()) do connectTool(item) end
	container.ChildAdded:Connect(connectTool)
end
watch(player:WaitForChild("Backpack"))
player.CharacterAdded:Connect(function(character)
	watch(character)
	task.delay(0.5, function() refreshProfile() end)
end)
if player.Character then watch(player.Character) end

player.CameraMode = Enum.CameraMode.Classic
