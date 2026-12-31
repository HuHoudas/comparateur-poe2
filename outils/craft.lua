package.path='../rlua/?.lua;../rlua/?/init.lua;./?.lua;'..package.path
dofile('../boot.lua') dofile('HeadlessWrapper.lua')
local json={} function json.encode(v) local t=type(v) if v==nil then return 'null' end
 if t=='string' then return '"'..v:gsub('[%c"\\]',function(c) return string.format('\\u%04x',c:byte()) end)..'"' elseif t=='number' then return string.format('%.10g',v) elseif t~='table' then return tostring(v) end
 local r={} local n=0 local str=false for k in pairs(v) do n=n+1 if type(k)~='number' then str=true end end if n==#v then for i=1,n do r[i]=json.encode(v[i]) end return '['..table.concat(r,',')..']' end
 if not str then local m=0 for k in pairs(v) do if k>m then m=k end end for i=1,m do r[i]=v[i]==nil and 'null' or json.encode(v[i]) end return '['..table.concat(r,',')..']' end
 for k,x in pairs(v) do r[#r+1]=json.encode(tostring(k))..':'..json.encode(x) end return '{'..table.concat(r,',')..'}' end
local out={B={},M={},E={},L={},R={},U={}}
local function keys(t) local r={} for k,v in pairs(t or {}) do if v then r[#r+1]=k end end table.sort(r) return r end
for name,b in pairs(data.itemBases) do
  local L={} if b.implicit then for l in (b.implicit..'\n'):gmatch('([^\n]*)\n') do L[#L+1]=l end end
  local w=b.weapon local a=b.armour
  out.B[#out.B+1]={n=name,t=b.type,s=b.subType,g=keys(b.tags),i=L,it=b.implicitModTypes,r={b.req.level or 1,b.req.str or 0,b.req.dex or 0,b.req.int or 0},w=w,a=a,k=b.socketLimit,q=b.quality,j=b.jewelSocketLimit,cl=b.charmLimit,f=b.flask,c=b.charm,sp=b.spirit,vl=b.variantList,h=b.hidden} end
local function mod(id,m,pool) local L={} for i,l in ipairs(m) do L[i]=l end
  local W={} for i,k in ipairs(m.weightKey or {}) do W[i]=(m.weightVal[i]>0 and '' or '!')..k end
  out.M[pool..':'..id]={m.type or '',m.affix or '',L,m.level or 1,m.group or '',W,m.modTags or {},m.tags} end
for _,p in ipairs{'Item','Flask','Charm',"Prospero's Coin",'Jewel','Corruption','Desecrated','Bloodmarked'} do for id,m in pairs(data.itemMods[p]) do mod(id,m,p) end end
for k,e in pairs(data.essences) do out.E[#out.E+1]={k=k,n=e.name,y=e.type,l=e.tierLevel,m=e.mods} for _,id in pairs(e.mods) do if not data.itemMods.Item[id] and data.itemMods.Exclusive[id] then mod(id,data.itemMods.Exclusive[id],'Exclusive') end end end
for k,e in pairs(data.emotions) do out.L[#out.L+1]={n=e.name,l=e.tierLevel,j=e.radiusJewel,m=e.mods} end
for n,r in pairs(data.itemMods.Runes) do local x={} for s,m in pairs(r) do local L={} for i,l in ipairs(m) do L[i]=l end x[s]={L,m.localMod,m.bonded,m.limit,m.levelReq,m.canSocketInUniqueItems,m.canSocketInJewellery,m.type,m.canSocketInCorruptedSanctified} end out.R[n]=x end
local bad=0
for ty,list in pairs(data.uniques) do if type(list)=='table' then for _,raw in pairs(list) do if type(raw)=='string' then
  local ok,it=pcall(function() return new('Item'):Item('Rarity: UNIQUE\n'..raw) end)
  if not ok or not it.base then bad=bad+1 print('bad',ty,raw:sub(1,60):gsub('\n','|'))
  else local function g(ls) local R={} for _,l in ipairs(ls or {}) do if it:CheckModLineVariant(l) then R[#R+1]={l.line,l.modTags} end end return R end
    out.U[#out.U+1]={n=it.title,b=it.baseName,i=g(it.implicitModLines),x=g(it.explicitModLines),e=g(it.enchantModLines),l=it.requirements and it.requirements.level,v=it.variantList and it.variantList[it.variant],lg=it.league,src=it.source,ty=ty,s=it.itemSocketCount} end end end end end
print('bases',#out.B,'uniques',#out.U,'bad',bad)
local f=io.open('/home/claude/cata/craft_raw.json','w') f:write(json.encode(out)) f:close()
