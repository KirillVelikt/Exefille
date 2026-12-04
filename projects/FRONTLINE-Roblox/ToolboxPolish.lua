-- Run once after inserting both Toolbox models into Workspace.FRONTLINE_Arena.
local arena=workspace:FindFirstChild("FRONTLINE_Arena"); assert(arena,"Run ArenaBuilder.lua first.")
local function bounds(root)
	local lo=Vector3.new(math.huge,math.huge,math.huge); local hi=Vector3.new(-math.huge,-math.huge,-math.huge); local n=0
	for _,d in ipairs(root:GetDescendants()) do if d:IsA("BasePart") then
		n+=1; local half=d.Size/2; local a=d.Position-half; local b=d.Position+half
		lo=Vector3.new(math.min(lo.X,a.X),math.min(lo.Y,a.Y),math.min(lo.Z,a.Z)); hi=Vector3.new(math.max(hi.X,b.X),math.max(hi.Y,b.Y),math.max(hi.Z,b.Z))
	end end
	return (lo+hi)/2,hi-lo,n
end
local function moveTo(root,target)
	local center,size,n=bounds(root); local delta=target-center
	for _,d in ipairs(root:GetDescendants()) do if d:IsA("BasePart") then d.CFrame=CFrame.new(delta)*d.CFrame; d.Anchored=true end end
	return center,size,n
end
local camp=arena:FindFirstChild("Military Base"); assert(camp,"Insert Military Base asset 122068288103245 first.")
local removed=0
for _,d in ipairs(camp:GetDescendants()) do if d:IsA("BaseScript") or d.Name=="Flare" or d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") then d:Destroy(); removed+=1 end end
local _,size,campParts=bounds(camp); moveTo(camp,Vector3.new(0,size.Y/2,0))
local city=arena:FindFirstChild("City Buildings"); assert(city,"Insert City Buildings asset 18408766607 first.")
local _,citySize,cityParts=bounds(city); moveTo(city,Vector3.new(100,citySize.Y/2,0))
local names={["Central warehouse"]=true,["Warehouse roof"]=true,["Warehouse north doorway"]=true,["Warehouse south doorway"]=true,["Warehouse interior crate"]=true,["Warehouse interior cover"]=true,["Flank building"]=true,["Flank roof"]=true,["Flank doorway"]=true}
local removedBlocks=0; for _,d in ipairs(arena:GetChildren()) do if names[d.Name] then d:Destroy(); removedBlocks+=1 end end
local recolored=0
for _,d in ipairs(city:GetDescendants()) do if d:IsA("BasePart") then
	local c=d.Color; local hi=math.max(c.R,c.G,c.B); local lo=math.min(c.R,c.G,c.B)
	if hi>0 and (hi-lo)/hi>0.22 then local lum=0.2126*c.R+0.7152*c.G+0.0722*c.B; d.Color=Color3.new(0.30+lum*0.12,0.32+lum*0.12,0.30+lum*0.10); recolored+=1 end
end end
return {campParts=campParts,cityParts=cityParts,removedScriptsAndEffects=removed,recoloredCityParts=recolored,removedPlaceholderBuildings=removedBlocks}
