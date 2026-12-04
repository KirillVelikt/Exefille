-- Run once in Studio's Command Bar in Edit mode before adding Toolbox assets.
local Workspace=game:GetService("Workspace")
for _,name in ipairs({"FRONTLINE_Arena","Baseplate","SpawnLocation"}) do local old=Workspace:FindFirstChild(name); if old then old:Destroy() end end
local arena=Instance.new("Folder"); arena.Name="FRONTLINE_Arena"; arena.Parent=Workspace
local function part(name,size,pos,color,material,parent)
	local p=Instance.new("Part"); p.Name,p.Size,p.Position=name,size,pos; p.Anchored=true; p.Color,p.Material=color,material
	p.TopSurface,p.BottomSurface=Enum.SurfaceType.Smooth,Enum.SurfaceType.Smooth; p.Parent=parent or arena; return p
end
local concrete=Color3.fromRGB(115,119,112); local dark=Color3.fromRGB(64,72,66); local sand=Color3.fromRGB(141,128,101); local metal=Enum.Material.Metal
part("Roadbed",Vector3.new(320,2,320),Vector3.new(0,-1,0),Color3.fromRGB(54,60,61),Enum.Material.Asphalt)
part("North boundary",Vector3.new(320,22,6),Vector3.new(0,10,-157),dark,Enum.Material.Concrete)
part("South boundary",Vector3.new(320,22,6),Vector3.new(0,10,157),dark,Enum.Material.Concrete)
part("East boundary",Vector3.new(6,22,308),Vector3.new(157,10,0),dark,Enum.Material.Concrete)
part("West boundary",Vector3.new(6,22,308),Vector3.new(-157,10,0),dark,Enum.Material.Concrete)
for z=-130,130,26 do part("Lane stripe",Vector3.new(1,0.08,12),Vector3.new(0,0.06,z),Color3.fromRGB(194,183,142),Enum.Material.SmoothPlastic) end
part("Central boulevard",Vector3.new(46,0.15,320),Vector3.new(0,0.05,0),Color3.fromRGB(69,73,71),Enum.Material.Asphalt)
for _,x in ipairs({-118,-84,84,118}) do for _,z in ipairs({-72,-24,24,72}) do part("Concrete barricade",Vector3.new(18,5,5),Vector3.new(x,2.5,z),concrete,Enum.Material.Concrete) end end
for _,pos in ipairs({Vector3.new(-90,2,-112),Vector3.new(90,2,112),Vector3.new(-98,2,104),Vector3.new(98,2,-104),Vector3.new(-28,2,106),Vector3.new(28,2,-106)}) do part("Sandbag wall",Vector3.new(24,4,8),pos,sand,Enum.Material.Sand) end
local function spawn(name,pos,color,neutral,teamColor)
	local p=Instance.new("SpawnLocation"); p.Name,p.Size,p.Position=name,Vector3.new(12,1,12),pos; p.Anchored,p.Neutral,p.Duration=true,neutral,2
	p.Color,p.Material,p.Transparency=color,metal,0.12; if teamColor then p.TeamColor=teamColor end; p.Parent=arena
end
spawn("Spawn_Alpha",Vector3.new(-125,1,0),Color3.fromRGB(83,142,184),false,BrickColor.new("Bright blue"))
spawn("Spawn_Bravo",Vector3.new(125,1,0),Color3.fromRGB(181,91,73),false,BrickColor.new("Bright red"))
spawn("Spawn_North",Vector3.new(0,1,-130),Color3.fromRGB(130,133,116),true)
spawn("Spawn_South",Vector3.new(0,1,130),Color3.fromRGB(130,133,116),true)
for _,pos in ipairs({Vector3.new(-138,0,-80),Vector3.new(-138,0,80),Vector3.new(138,0,-80),Vector3.new(138,0,80)}) do
	part("Lamp post",Vector3.new(1,22,1),pos+Vector3.new(0,11,0),Color3.fromRGB(43,47,45),metal)
	local lamp=part("Lamp head",Vector3.new(6,1,2),pos+Vector3.new(2,22,0),Color3.fromRGB(209,191,139),Enum.Material.Neon)
	local light=Instance.new("PointLight"); light.Color,light.Brightness,light.Range=Color3.fromRGB(255,215,155),1.2,26; light.Parent=lamp
end
local Lighting=game:GetService("Lighting")
Lighting.ClockTime,Lighting.Brightness,Lighting.ExposureCompensation=14.8,3.2,0.1
Lighting.Ambient,Lighting.OutdoorAmbient=Color3.fromRGB(143,149,139),Color3.fromRGB(158,164,154)
Lighting.EnvironmentDiffuseScale,Lighting.EnvironmentSpecularScale=0.62,0.42
Lighting.FogColor,Lighting.FogStart,Lighting.FogEnd=Color3.fromRGB(158,166,158),320,900; Lighting.GlobalShadows=true
pcall(function() Lighting.Technology=Enum.Technology.Future end)
local atmosphere=Instance.new("Atmosphere"); atmosphere.Name,atmosphere.Density,atmosphere.Offset="FRONTLINE_Atmosphere",0.2,0.12
atmosphere.Color,atmosphere.Decay=Color3.fromRGB(192,198,181),Color3.fromRGB(107,121,119); atmosphere.Glare,atmosphere.Haze=0.12,0.7; atmosphere.Parent=Lighting
local grade=Instance.new("ColorCorrectionEffect"); grade.Name,grade.Brightness,grade.Contrast="FRONTLINE_ColorGrade",0.02,0.08
grade.Saturation,grade.TintColor=-0.08,Color3.fromRGB(237,236,218); grade.Parent=Lighting
return "FRONTLINE arena base is ready. Add the Toolbox models, then run ToolboxPolish.lua."
