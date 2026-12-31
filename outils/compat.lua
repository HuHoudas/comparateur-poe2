package.path='../rlua/?.lua;../rlua/?/init.lua;./?.lua;'..package.path
dofile('../boot.lua') dofile('HeadlessWrapper.lua')
local function q(s) return '"'..tostring(s):gsub('[%c"\\]',function(c) return string.format('\\u%04x',c:byte()) end)..'"' end
local function L(t) local o={} for i,v in ipairs(t or {}) do o[i]=type(v)=='number' and v or q(v) end return '['..table.concat(o,',')..']' end
local function K(t) local o={} for k,v in pairs(t or {}) do if v then o[#o+1]=k end end table.sort(o) return L(o) end
local G={}
for id,g in pairs(data.gems) do local E,F={}, {}
 for _,e in ipairs(g.grantedEffectList) do
  if e.support then F[#F+1]='{"i":'..q(e.id)..',"r":'..L(e.requireSkillTypes)..',"e":'..L(e.excludeSkillTypes)..',"a":'..L(e.addSkillTypes)..',"f":'..L(e.gemFamily)..(e.ignoreMinionTypes and ',"im":1' or '')..(e.plusVersionOf and ',"pv":'..q(e.plusVersionOf) or '')..(e.isTrigger and ',"tr":1' or '')..'}'
  else E[#E+1]='{"i":'..q(e.id)..',"t":'..K(e.skillTypes)..',"m":'..K(e.minionSkillTypes)..(e.cannotBeSupported and ',"x":1' or '')..(e.hidden and ',"h":1' or '')..'}' end end
 G[#G+1]=q(g.grantedEffect.id)..':{"g":'..q(id)..',"E":['..table.concat(E,',')..'],"F":['..table.concat(F,',')..']}' end
local T={} for k,v in pairs(SkillType) do if type(v)=='number' then T[#T+1]='"'..v..'":'..q(k) end end
local f=io.open('/home/claude/cata/compat_raw.json','w') f:write('{"T":{'..table.concat(T,',')..'},"G":{'..table.concat(G,',')..'}}') f:close()
