package.path='../rlua/?.lua;../rlua/?/init.lua;./?.lua;'..package.path
dofile('../boot.lua') dofile('HeadlessWrapper.lua')
local function q(s) return '"'..tostring(s):gsub('[%c"\\]',function(c) return string.format('\\u%04x',c:byte()) end)..'"' end
local types={}
for id,b in pairs(data.itemBases) do if b.tags and b.type then local t=b.type
  if t=='Jewel' then t=(b.tags.radius_jewel and 'Time-Lost ' or '')..b.name:gsub('^Time%-Lost ','') end
  types[t]=types[t] or {} types[t][#types[t]+1]=b end end
local names={} for t,l in pairs(types) do names[#names+1]=t..'='..#l end table.sort(names) io.stderr:write(table.concat(names,' | ')..'\n')
local out={}
for _,src in ipairs{'Item','Jewel','Desecrated'} do for id,m in pairs(data.itemMods[src]) do if m.type=='Prefix' or m.type=='Suffix' then
  local its={}
  for t,l in pairs(types) do local isJ=t:find('Ruby') or t:find('Emerald') or t:find('Sapphire') or t:find('Diamond')
    if (src=='Item' and not isJ) or (src=='Jewel' and isJ) or src=='Desecrated' then
    for _,b in ipairs(l) do if not (b.tags.armour and b.tags.ring) then for i,k in ipairs(m.weightKey) do if b.tags[k] then if m.weightVal[i]>0 then local g=k:find('^genesis_tree') and 'g' or '' if its[t]==nil or its[t]=='g' then its[t]=g end end break end end end end end end
  if next(its) then
    local L={} for i,l in ipairs(m) do local e={}
      for _,s in ipairs{1,1.2,1.4,1.45,1.5} do e[#e+1]=q(itemLib.applyRange(l,0,s)) e[#e+1]=q(itemLib.applyRange(l,1,s)) end
      L[#L+1]='['..q(l)..','..table.concat(e,',')..']' end
    local T,I={},{} for _,t in ipairs(m.modTags) do T[#T+1]=q(t) end for t,g in pairs(its) do I[#I+1]=q(t)..':'..q(g) end
    out[#out+1]=string.format('{"id":%s,"src":%s,"p":%s,"a":%s,"g":%s,"lv":%d,"T":[%s],"I":{%s},"L":[%s]}',q(id),q(src),q(m.type:sub(1,1)),q(m.affix),q(m.group),m.level,table.concat(T,','),table.concat(I,','),table.concat(L,','))
  end end end end
local f=io.open('/home/claude/cata/raw.json','w') f:write('['..table.concat(out,',\n')..']') f:close()
