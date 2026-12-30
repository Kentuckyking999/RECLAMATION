local hook,cmds,admin,clock=nil,{},true,500
function RegisterHook(name,cb) assert(name:match("Chat_Server_BroadcastChatMessage$")) hook=cb end
function FString(x)return x end
local function yes()return true end
local pawn={IsValid=yes,_userId={ToString=function()return "12345678901234567" end}}
local pc={IsValid=yes,K2_GetPawn=function()return pawn end}
local rpc={GetOuter=function()return pc end,Chat_Server_ProcessAdminCommand=function(_,s)table.insert(cmds,s)end}
local ctx={get=function()return rpc end}
local function send(s)hook(ctx,{get=function()return {ToString=function()return s end}end})end
local open=io.open
os.time=function()return clock end
io.open=function(path,mode)
 assert(mode=="r")
 local f=io.tmpfile()
 f:write(admin and "12345678901234567[godmode]\n" or "00000000000000000\n")
 f:seek('set',0)
 return f
end
dofile('StarterPacks/Scripts/main.lua')
admin=false send('!starter 01')
admin=true send('!starter 01 extra') send('!starter 00') send('!starter 05')
assert(#cmds==0)
for i=1,4 do
 local key='0'..i
 send('!starter '..key)
 send('!starter '..key)
 assert(#cmds==2*i)
 local f=assert(open('packs/'..key..'-admin.txt'))
 assert(f:read('l')=='#'..cmds[2*i-1])
 assert(f:read('l')=='#'..cmds[2*i])
 f:close()
 clock=clock+16
end
print('PASS mocked admin channel, all four packs, denied non-admin, invalid input, duplicate throttle')
