-- Run once in Studio's Command Bar in Edit mode.
local storage=game:GetService("ServerStorage"); local old=storage:FindFirstChild("FRONTLINE_Rifle"); if old then old:Destroy() end
local tool=Instance.new("Tool"); tool.Name,tool.ToolTip="FRONTLINE_Rifle","M4A1  |  Click / tap to fire   ·   R to reload"
tool.RequiresHandle,tool.CanBeDropped=true,false; tool.Grip=CFrame.new(0,-0.1,-0.55)
local handle=Instance.new("Part"); handle.Name,handle.Size="Handle",Vector3.new(0.55,0.65,1.3)
handle.Color,handle.Material=Color3.fromRGB(54,60,55),Enum.Material.Metal; handle.Anchored,handle.CanCollide,handle.CanTouch,handle.Massless=false,false,false,true; handle.Parent=tool
local function piece(name,size,offset,color,material)
	local p=Instance.new("Part"); p.Name,p.Size,p.CFrame=name,size,CFrame.new(offset); p.Color,p.Material=color,material
	p.Anchored,p.CanCollide,p.CanTouch,p.Massless=false,false,false,true; p.TopSurface,p.BottomSurface=Enum.SurfaceType.Smooth,Enum.SurfaceType.Smooth
	local weld=Instance.new("WeldConstraint"); weld.Part0,weld.Part1,weld.Parent=handle,p,p; p.Parent=tool
end
piece("Receiver",Vector3.new(0.48,0.48,1.25),Vector3.new(0,-0.02,-0.08),Color3.fromRGB(48,54,51),Enum.Material.Metal)
piece("Barrel",Vector3.new(0.16,0.16,1.3),Vector3.new(0,0.04,-1.28),Color3.fromRGB(35,39,37),Enum.Material.Metal)
piece("Muzzle",Vector3.new(0.23,0.23,0.24),Vector3.new(0,0.04,-1.98),Color3.fromRGB(27,30,29),Enum.Material.Metal)
piece("Stock",Vector3.new(0.4,0.46,0.76),Vector3.new(0,-0.02,0.9),Color3.fromRGB(67,74,67),Enum.Material.Metal)
piece("Grip",Vector3.new(0.32,0.62,0.34),Vector3.new(0,-0.48,0.15),Color3.fromRGB(42,47,44),Enum.Material.Metal)
piece("Magazine",Vector3.new(0.38,0.68,0.42),Vector3.new(0,-0.48,-0.23),Color3.fromRGB(58,64,59),Enum.Material.Metal)
piece("Optic",Vector3.new(0.28,0.27,0.42),Vector3.new(0,0.34,-0.12),Color3.fromRGB(34,40,38),Enum.Material.Metal)
tool.Parent=storage; return "FRONTLINE_Rifle is ready in ServerStorage."
