package.path='../rlua/?.lua;../rlua/?/init.lua;./?.lua;'..package.path
dofile('../boot.lua') dofile('HeadlessWrapper.lua')
newBuild() 
local function js(v) local t=type(v)
 if t=='number' then if v~=v or v==math.huge then return '0' end return (v==math.floor(v)) and string.format('%d',v) or string.format('%.4g',v)
 elseif t=='boolean' then return tostring(v)
 elseif t=='string' then return '"'..v:gsub('[%c"\\]',function(c) return string.format('\\u%04x',c:byte()) end)..'"'
 elseif t=='table' then if v[1]~=nil or next(v)==nil then local o={} for i=1,#v do o[i]=js(v[i]) end return '['..table.concat(o,',')..']' end
  local k={} for a in pairs(v) do k[#k+1]=a end table.sort(k) local o={} for i,a in ipairs(k) do o[i]=js(a)..':'..js(v[a]) end return '{'..table.concat(o,',')..'}' end return 'null' end
local clean=function(s) return (s:gsub('%^x%x%x%x%x%x%x',''):gsub('%^%d','')) end
local lineage3={["Bhatair's Vengeance"]=1,["Lundara's Gale"]=1,["Zarokh's Revolt"]=1}
local out,err={},0
for id,g in pairs(data.gems) do local e=g.grantedEffect
 local sup=g.gemType=='Support'
 local lv=sup and 1 or math.min(20,g.naturalMaxLevel or 20) if not e.levels[lv] then lv=1 end
 local L=e.levels[lv] or {}
 local r={n=g.name,t=g.tagString,d=e.description and clean(e.description) or '',l=lv}
 if sup then r.k='s' r.r=(g.tags.lineage or lineage3[g.name]) and 6 or g.Tier if e.legacy then r.r=-1 end r.f=g.gemFamily or (e.gemFamily and e.gemFamily[1])
 else r.k=(e.fromItem and 'o') or (e.fromTree and 'p') or (L.spiritReservationFlat or g.tags.persistent) and 'e' or 'a' r.r=g.Tier end
 r.c={g.reqStr or 0,g.reqDex or 0,g.reqInt or 0} r.col=e.color
 if L.manaMultiplier and L.manaMultiplier~=0 then r.m=L.manaMultiplier end
 if L.spiritReservationFlat then r.s=L.spiritReservationFlat end
 if L.reservationMultiplier then r.rm=L.reservationMultiplier end
 if L.cost then for k,v in pairs(L.cost) do r.co=r.co or {} r.co[k]=v end end
 if L.cooldown then r.cd=L.cooldown end
 if not sup and e.castTime and e.castTime>0 and g.tags.spell then r.ct=e.castTime end
 local x,seen={}, {}
 for _,ge in ipairs(g.grantedEffectList or {e}) do for si,ss in ipairs(ge.statSets or {}) do
  local ok,m=pcall(function()
   local st=calcLib.buildSkillInstanceStats({level=ge.levels[lv] and lv or 1,quality=0,actorLevel=L.levelRequirement},ge,ss)
   for _,ln in ipairs((data.describeStats(st,ss.statDescriptionScope))) do ln=clean(ln) for p in ln:gmatch('[^\n]+') do if not seen[p] then seen[p]=1 x[#x+1]=p end end end end)
  if not ok then err=err+1 io.stderr:write(g.name,' ',tostring(m),'\n') end
 end end
 r.x=x r.id=e.id out[#out+1]=r end
table.sort(out,function(a,b) if a.n~=b.n then return a.n<b.n end return a.id<b.id end)
local f=io.open('/home/claude/cata/gems_raw.json','w') f:write(js(out)) f:close() print('##',#out,'err',err)
