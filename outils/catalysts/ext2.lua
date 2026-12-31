package.path='../rlua/?.lua;../rlua/?/init.lua;./?.lua;'..package.path
dofile('../boot.lua') dofile('HeadlessWrapper.lua')
local function q(s) return '"'..tostring(s):gsub('[%c"\\]',function(c) return string.format('\\u%04x',c:byte()) end)..'"' end
local out={}
local function add(l,tags,src,core,nl) for line in l:gmatch('[^\n]+') do line=line:gsub('{[^}]*}','')
  local n=line:gsub('%(%-?[%d%.]+%-+[%d%.]+%)','100'):gsub('%d+%.?%d*','100')
  local ok,r=pcall(itemLib.applyRange,n,1,1.2)
  local T={} for _,t in ipairs(tags or {}) do T[#T+1]=q(t) end
  out[#out+1]='['..q(line)..','..q(ok and r or n)..','..q(src)..','..tostring(core)..',['..table.concat(T,',')..'],'..(nl or 1)..']' end end
for _,src in ipairs{'Jewel','Item','Desecrated','Corruption','Exclusive'} do for id,m in pairs(data.itemMods[src]) do
  local core=src=='Jewel' for i,k in ipairs(m.weightKey or {}) do if (k=='ring' or k=='amulet' or k:find('jewel')) and m.weightVal[i]>0 then core=true end end
  for i,l in ipairs(m) do add(l,m.modTags,src,core,#m) end end end
for _,b in pairs(data.itemBases) do if (b.type=='Ring' or b.type=='Amulet' or b.type=='Jewel') and b.implicit then local i=0 for l in b.implicit:gmatch('[^\n]+') do i=i+1 add(l,b.implicitModTypes and b.implicitModTypes[i],'Implicit',true) end end end
local f=io.open('/home/claude/cata/raw2.json','w') f:write('['..table.concat(out,',\n')..']') f:close()
