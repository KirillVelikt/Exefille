-- FRONTLINE server systems: modes, server-authoritative weapon, progression, and safe profile saves.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Teams = game:GetService("Teams")
local DataStoreService = game:GetService("DataStoreService")
local ServerStorage = game:GetService("ServerStorage")
local Debris = game:GetService("Debris")

local root = ReplicatedStorage:FindFirstChild("FRONTLINE") or Instance.new("Folder")
root.Name = "FRONTLINE"
root.Parent = ReplicatedStorage
local function remote(name)
	local event = root:FindFirstChild(name) or Instance.new("RemoteEvent")
	event.Name = name
	event.Parent = root
	return event
end
local actionEvent = remote("Action")
local stateEvent = remote("State")

local config
pcall(function()
	config = game:GetService("ConfigService"):GetConfigAsync()
end)
local function tuned(key, fallback)
	if config then
		local ok, value = pcall(function() return config:GetValue(key) end)
		if ok and typeof(value) == "number" then return value end
	end
	return fallback
end
local DAMAGE = tuned("WeaponDamage", 26)
local RANGE = tuned("WeaponRange", 550)
local MAG_SIZE = 30
local RESERVE_SIZE = 120
local RELOAD_SECONDS = tuned("ReloadSeconds", 1.8)
local FIRE_INTERVAL = tuned("FireInterval", 0.12)
local MAX_HEALTH = 100

local profileStore
pcall(function()
	profileStore = DataStoreService:GetDataStore("FRONTLINE_Player_v1")
end)
local mode = nil
local teamScoreA, teamScoreB = 0, 0
local ammo, reserve, lastShot, reloading = {}, {}, {}, {}
local active = {}
local teamA = Teams:FindFirstChild("ALPHA") or Instance.new("Team")
teamA.Name = "ALPHA"
teamA.TeamColor = BrickColor.new("Bright blue")
teamA.AutoAssignable = false
teamA.Parent = Teams
local teamB = Teams:FindFirstChild("BRAVO") or Instance.new("Team")
teamB.Name = "BRAVO"
teamB.TeamColor = BrickColor.new("Bright red")
teamB.AutoAssignable = false
teamB.Parent = Teams

local function pushAmmo(player)
	stateEvent:FireClient(player, "Ammo", ammo[player] or MAG_SIZE, reserve[player] or RESERVE_SIZE)
end
local function award(player, xp, coins, kill)
	local stats = player:FindFirstChild("leaderstats")
	if not stats then return end
	stats.XP.Value += xp
	stats.Coins.Value += coins
	if kill then stats.Kills.Value += 1 end
	local level = stats.Level
	while stats.XP.Value >= level.Value * 250 do
		stats.XP.Value -= level.Value * 250
		level.Value += 1
	end
end
local function loadProfile(player)
	local stats = player:FindFirstChild("leaderstats")
	if not stats or not profileStore then return end
	local ok, data = pcall(function() return profileStore:GetAsync("u_" .. player.UserId) end)
	if ok and type(data) == "table" then
		stats.XP.Value = math.max(0, tonumber(data.XP) or 0)
		stats.Coins.Value = math.max(0, tonumber(data.Coins) or 0)
		stats.Level.Value = math.max(1, tonumber(data.Level) or 1)
		stats.Kills.Value = math.max(0, tonumber(data.Kills) or 0)
		stats.Deaths.Value = math.max(0, tonumber(data.Deaths) or 0)
	elseif not ok then
		warn("FRONTLINE profile load unavailable for " .. player.Name)
	end
end
local function saveProfile(player)
	local stats = player:FindFirstChild("leaderstats")
	if not stats or not profileStore then return end
	local data = {
		XP = stats.XP.Value, Coins = stats.Coins.Value, Level = stats.Level.Value,
		Kills = stats.Kills.Value, Deaths = stats.Deaths.Value,
	}
	local ok, err = pcall(function()
		profileStore:UpdateAsync("u_" .. player.UserId, function() return data end)
	end)
	if not ok then warn("FRONTLINE profile save failed: " .. tostring(err)) end
end
local function makeStats(player)
	local folder = Instance.new("Folder")
	folder.Name = "leaderstats"
	folder.Parent = player
	for _, item in ipairs({{"Level",1},{"XP",0},{"Coins",0},{"Kills",0},{"Deaths",0}}) do
		local value = Instance.new("IntValue")
		value.Name, value.Value = item[1], item[2]
		value.Parent = folder
	end
	loadProfile(player)
end
local function activeCount(team)
	local count = 0
	for _, p in ipairs(Players:GetPlayers()) do
		if active[p] and p.Team == team then count += 1 end
	end
	return count
end
local function assignTeam(player)
	if mode == "TDM" then
		player.Team = activeCount(teamA) <= activeCount(teamB) and teamA or teamB
		player.Neutral = false
	else
		player.Team = nil
		player.Neutral = true
	end
end
local function onCharacter(player, character)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not humanoid then return end
	humanoid.MaxHealth = MAX_HEALTH
	humanoid.Health = MAX_HEALTH
	local rootPart = character:FindFirstChild("HumanoidRootPart")
	if rootPart then
		local center = Vector3.new(0, rootPart.Position.Y, 0)
		if (center - rootPart.Position).Magnitude > 1 then
			rootPart.CFrame = CFrame.lookAt(rootPart.Position, center)
		end
	end
	humanoid.Died:Connect(function()
		local stats = player:FindFirstChild("leaderstats")
		if stats then stats.Deaths.Value += 1 end
		local creator = humanoid:FindFirstChild("creator")
		local killer = creator and creator.Value
		if killer and killer:IsA("Player") and killer ~= player then
			award(killer, 100, 25, true)
			if mode == "TDM" then
				if killer.Team == teamA then teamScoreA += 1 else teamScoreB += 1 end
				stateEvent:FireAllClients("Score", teamScoreA, teamScoreB)
			end
		end
	end)
	task.delay(0.35, function()
		if active[player] and player.Parent then
			local tool = ServerStorage:FindFirstChild("FRONTLINE_Rifle")
			local backpack = player:FindFirstChildOfClass("Backpack")
			if tool and backpack then
				local owned = character:FindFirstChild(tool.Name) or backpack:FindFirstChild(tool.Name)
				if not owned then owned = tool:Clone(); owned.Parent = backpack end
				humanoid:EquipTool(owned)
			end
		end
	end)
end
local function setupPlayer(player)
	if not player:FindFirstChild("leaderstats") then makeStats(player) end
	player.CharacterAdded:Connect(function(character) onCharacter(player, character) end)
	if player.Character then onCharacter(player, player.Character) end
	if mode then stateEvent:FireClient(player, "ModeAvailable", mode) end
end
Players.PlayerAdded:Connect(setupPlayer)
for _, player in ipairs(Players:GetPlayers()) do task.spawn(setupPlayer, player) end
Players.PlayerRemoving:Connect(function(player)
	saveProfile(player)
	active[player], ammo[player], reserve[player], lastShot[player], reloading[player] = nil, nil, nil, nil, nil
end)

local function beginReload(player)
	if not active[player] or reloading[player] then return end
	local missing = MAG_SIZE - (ammo[player] or MAG_SIZE)
	if missing <= 0 or (reserve[player] or 0) <= 0 then return end
	reloading[player] = true
	stateEvent:FireClient(player, "Reloading")
	task.delay(RELOAD_SECONDS, function()
		if not player.Parent then return end
		local amount = math.min(MAG_SIZE - (ammo[player] or 0), reserve[player] or 0)
		ammo[player] = (ammo[player] or 0) + amount
		reserve[player] = (reserve[player] or 0) - amount
		reloading[player] = nil
		pushAmmo(player)
	end)
end
local function fire(player, direction)
	if not active[player] or typeof(direction) ~= "Vector3" or direction.Magnitude < 0.9 then return end
	local character = player.Character
	if not character or not character:FindFirstChild("FRONTLINE_Rifle") then return end
	if reloading[player] or (ammo[player] or 0) <= 0 then pushAmmo(player) return end
	local now = os.clock()
	if now - (lastShot[player] or 0) < FIRE_INTERVAL then return end
	lastShot[player] = now
	ammo[player] -= 1
	pushAmmo(player)
	local head = character:FindFirstChild("Head")
	if not head then return end
	local origin = head.Position
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = {character}
	params.IgnoreWater = true
	local result = workspace:Raycast(origin, direction.Unit * RANGE, params)
	if not result then return end
	local hitModel = result.Instance:FindFirstAncestorOfClass("Model")
	local target = hitModel and Players:GetPlayerFromCharacter(hitModel)
	local humanoid = hitModel and hitModel:FindFirstChildOfClass("Humanoid")
	if not target or target == player or not humanoid or humanoid.Health <= 0 then return end
	if mode == "TDM" and target.Team == player.Team then return end
	local tag = Instance.new("ObjectValue")
	tag.Name, tag.Value = "creator", player
	tag.Parent = humanoid
	Debris:AddItem(tag, 2)
	humanoid:TakeDamage(DAMAGE)
end
actionEvent.OnServerEvent:Connect(function(player, action, value)
	if action == "ChooseMode" then
		if value ~= "TDM" and value ~= "FFA" then return end
		if mode and mode ~= value then
			stateEvent:FireClient(player, "Notice", "Раунд уже идёт: " .. (mode == "TDM" and "Team Deathmatch" or "Free For All"))
			return
		end
		mode = value
		active[player] = true
		ammo[player], reserve[player] = MAG_SIZE, RESERVE_SIZE
		assignTeam(player)
		stateEvent:FireAllClients("ModeAvailable", mode)
		stateEvent:FireClient(player, "Mode", mode)
		player:LoadCharacter()
	elseif action == "Fire" then
		fire(player, value)
	elseif action == "Reload" then
		beginReload(player)
	end
end)
game:BindToClose(function()
	for _, player in ipairs(Players:GetPlayers()) do saveProfile(player) end
end)
