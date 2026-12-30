local kits={
 ["01"]={"SpawnInventoryFullOf Military_Backpack_02_03 1 Wushu_Spear_Metal Canteen MRE_Cheeseburger MRE_Cheeseburger Vitamins_01 Emergency_bandage 1H_Military_Survival_Knife Tactical_Jacket_01_03 MilitaryPants_02 CombatBoots","SpawnItem Cash 10 StackCount 10000"},
 ["02"]={"SpawnInventoryFullOf Hiking_Backpack_01_03 1 Wushu_Spear_Metal Canteen MRE_Cheeseburger MRE_Cheeseburger Vitamins_01 Emergency_bandage 1H_Military_Survival_Knife Tactical_Jacket_01_09 MilitaryPants_09 CombatBoots","SpawnItem Cash 10 StackCount 10000"},
 ["03"]={"SpawnInventoryFullOf Military_Backpack_02_02 1 Wushu_Spear_Metal Canteen MRE_Cheeseburger MRE_Cheeseburger Vitamins_01 Emergency_bandage 1H_Military_Survival_Knife Tactical_Jacket_01_02 MilitaryPants_10 CombatBoots","SpawnItem Cash 10 StackCount 10000"},
 ["04"]={"SpawnInventoryFullOf Military_Backpack_02_04 1 Wushu_Spear_Metal Canteen MRE_Cheeseburger MRE_Cheeseburger Vitamins_01 Emergency_bandage 1H_Military_Survival_Knife Tactical_Jacket_01_04 MilitaryPants_03 CombatBoots","SpawnItem Cash 10 StackCount 10000"},
}
-- RECLAMATION admin staging only. Checks the real SCUM admin list in the server working directory.
-- Does not promote a user or send a command through another player's channel.
local function listed(id)
 if not id or not id:match("^%d+$") or #id~=17 then return false end
 local f=io.open("../../Saved/Config/WindowsServer/AdminUsers.ini","r")
 if not f then return false end
 local ok=false
 for line in f:lines() do
  local entry=line:gsub("^\239\187\191",""):match("^%s*(%d+)%s*.*$")
  if entry==id then ok=true break end
 end
 f:close()
 return ok
end
local last={}
local function valid(obj) return obj and obj:IsValid() end
local function dispatch(ctx,msg)
 local number=msg:get():ToString():lower():match("^!starter%s+(0[1234])%s*$")
 if not number then return end
 local rpc=ctx:get()
 for _,method in ipairs({"GetOuter","GetOwner"}) do
  local ok,pc=pcall(function()return rpc[method](rpc)end)
  if ok and valid(pc) then
   local success,p=pcall(function()return pc:K2_GetPawn()end)
   if success and valid(p) then
    local id=p._userId:ToString()
    if not listed(id) then return end
    local now=os.time()
    if last[id] and now-last[id]<15 then return end
    last[id]=now
    local kit=kits[number]
    for _,command in ipairs(kit) do
     rpc:Chat_Server_ProcessAdminCommand(FString(command))
    end
    print("[StarterPacks] Requested staging "..number..". Check inventory, cash and water before release.\n")
    return
   end
  end
 end
end
RegisterHook("/Script/SCUM.PlayerRpcChannel:Chat_Server_BroadcastChatMessage",function(ctx,msg)
 local ok,err=pcall(dispatch,ctx,msg)
 if not ok then print("[StarterPacks] Staging interrupted. Inspect for partial output before retrying. "..tostring(err).."\n") end
end)
