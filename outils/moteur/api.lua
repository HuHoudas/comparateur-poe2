-- qualité choisie pour un sort donné par un objet : portée par l'étiquette du groupe (__q20)
local function itemq() local g=build.skillsTab.socketGroupList[build.mainSocketGroup] local v=g and g.source and (g.label or ''):match('^__q(%d+)') if not v then return end
  local s=g.gemList[1] for _,it in pairs(build.itemsTab.items) do for _,z in ipairs(it.grantedSkills or {}) do if z.skillId==s.skillId then z.quality=tonumber(v) end end end build.buildFlag=true runCallback('OnFrame') end
local function q(s) return '"'..s:gsub('[%c"\\]',function(c) return string.format('\\u%04x',c:byte()) end)..'"' end
-- calcule un build : xml, nom de la compétence à mesurer (ou nil) -> toutes les stats
function __calc(xml,skill,which)
  loadBuildFromXML(xml,'calc')
  if __mainObject__.promptMsg then local m=__mainObject__.promptMsg __mainObject__.promptMsg=nil error(tostring(m)) end
  local L=build.skillsTab.socketGroupList local list,found={},nil
  local function nm(g) for _,a in ipairs(g.displaySkillList or {}) do local e=a.activeEffect and a.activeEffect.grantedEffect if e then return e.name end end end
  for i,g in ipairs(L) do for j,a in ipairs(g.displaySkillList or {}) do local e=a.activeEffect.grantedEffect
      if e and e.name and not a.disableReason then list[#list+1]=e.name if skill and e.name==skill and (not found or (which and #g.gemList==which and not found[3])) then found={i,j,not which or #g.gemList==which} end end end end
  if skill and found then if build.mainSocketGroup~=found[1] or (L[found[1]].mainActiveSkill or 1)~=found[2] then build.mainSocketGroup=found[1] L[found[1]].mainActiveSkill=found[2] build.buildFlag=true runCallback('OnFrame') end end
  local o,r=build.calcsTab.mainOutput,{} local ms=build.calcsTab.mainEnv and build.calcsTab.mainEnv.player.mainSkill local mg=L[build.mainSocketGroup]
  for k,v in pairs(o) do if type(v)=='number' then if v~=v then v=0 elseif v==math.huge then v=1e300 elseif v==-math.huge then v=-1e300 end r[k]=v end end
  local t,u={},{} for k,v in pairs(r) do t[#t+1]=q(tostring(k))..':'..string.format('%.17g',v) end for _,n in ipairs(list) do u[#u+1]=q(n) end
  if (r.CombinedDPS or 0)==0 and type(o.Minion)=='table' and type(o.Minion.CombinedDPS)=='number' and o.Minion.CombinedDPS==o.Minion.CombinedDPS then r.CombinedDPS=o.Minion.CombinedDPS end
  collectgarbage()
  return '{"out":{'..table.concat(t,',')..'},"skills":['..table.concat(u,',')..'],"found":'..tostring(not skill or found~=nil)..',"main":'..q(ms and ms.activeEffect.grantedEffect.name or '')..',"n":'..(mg and #mg.gemList or 0)..'}'
end
-- DPS de chaque compétence active du build, en ne le chargeant qu'une fois (mêmes règles de choix que __calc).
-- Une compétence par appel : un autre calcul peut passer entre deux, l'appel suivant répond alors « null ».
local TA,TO,TS
function __ctopo(xml,main,which)
  loadBuildFromXML(xml,'calc')
  if __mainObject__.promptMsg then local m=__mainObject__.promptMsg __mainObject__.promptMsg=nil error(tostring(m)) end
  local L=build.skillsTab.socketGroupList local at,ord={},{}
  for i,g in ipairs(L) do for j,a in ipairs(g.displaySkillList or {}) do local e=a.activeEffect.grantedEffect
    if e and e.name and not a.disableReason then local ok=not (which and e.name==main) or #g.gemList==which
      if not at[e.name] then at[e.name]={i,j,ok} ord[#ord+1]=e.name elseif ok and not at[e.name][3] then at[e.name]={i,j,ok} end end end end
  TA,TO,TS=at,ord,build.skillsTab return tostring(#ord)
end
function __ctopn(k)
  if not TO or build.skillsTab~=TS then return 'null' end
  local n=TO[k] local f=TA[n] local g=TS.socketGroupList[f[1]]
  if build.mainSocketGroup~=f[1] or (g.mainActiveSkill or 1)~=f[2] then build.mainSocketGroup=f[1] g.mainActiveSkill=f[2] build.buildFlag=true runCallback('OnFrame') end
  -- le plus grand des trois totaux : même règle que dps() dans la page (sorts canalisés ou à charge)
  local o=build.calcsTab.mainOutput local v=o.CombinedDPS or 0 if v==0 and type(o.Minion)=='table' then v=o.Minion.CombinedDPS or 0 end if v~=v then v=0 end
  for _,z in ipairs{'TotalDotDPS','TotalDPS'} do local w=o[z] if type(w)=='number' and w==w and w>v then v=w end end
  collectgarbage() return '['..q(n)..','..string.format('%.10g',math.min(v,1e300))..']'
end
-- conditions de combat que PoB propose pour ce build (mêmes règles d'affichage que son onglet Config)
function __cconds(xml)
  loadBuildFromXML(xml,'calc')
  if __mainObject__.promptMsg then local m=__mainObject__.promptMsg __mainObject__.promptMsg=nil error(tostring(m)) end
  local T,sec,out=build.configTab,'',{}
  for _,v in ipairs(LoadModule('Modules/ConfigOptions')) do
    if v.section then sec=v.section elseif v.var and (v.type=='check' or v.type=='count' or v.type=='countAllowZero' or v.type=='integer') and (sec=='When In Combat' or sec=='For Effective DPS') then
      local c=T.varControls[v.var] local ok,sh=pcall(function() if type(c.shown)=='function' then return c.shown() end return c.shown end)
      if ok and sh then local cur=T.input[v.var] if cur==nil then cur=v.defaultState end
        out[#out+1]='['..q(v.var)..','..q(StripEscapes((v.label or ''):gsub(':$','')))..','..q(v.type=='check' and 'c' or 'n')..','..q(sec)..','..(cur==nil and 'null' or type(cur)=='string' and q(cur) or tostring(cur))..','..q(type(v.tooltip)=='string' and StripEscapes(v.tooltip) or '')..']' end
    end end
  return '['..table.concat(out,',')..']'
end
-- builder : mesure chaque partie de la compétence principale du XML
function __bcalc(xml)
  loadBuildFromXML(xml,'calc')
  if __mainObject__.promptMsg then local m=__mainObject__.promptMsg __mainObject__.promptMsg=nil error(tostring(m)) end
  for i,x in ipairs(build.skillsTab.socketGroupList) do if x.label=='__b' and build.mainSocketGroup~=i then build.mainSocketGroup=i build.buildFlag=true runCallback('OnFrame') end end
  itemq() local g=build.skillsTab.socketGroupList[build.mainSocketGroup] local P,n={},0
  local function f(v) if type(v)~='number' or v~=v then return '0' elseif v>1e300 then return '1e300' elseif v<-1e300 then return '-1e300' end return string.format('%.10g',v) end
  local K={'CombinedDPS','TotalDPS','TotalDotDPS','AverageHit','AverageDamage','CritChance','CritMultiplier','Speed','HitChance','ManaCost','LifeCost','ESCost','ManaPerSecondCost','LifePerSecondCost','Cooldown','AreaOfEffectRadiusMetres','Duration','IgniteDPS','PoisonDPS','BleedDPS','TotalEHP','Spirit','SpiritUnreserved','ManaUnreserved','ManaPercentPerSecondCost','ProjectileCount'}
  local cnt=#(g and g.displaySkillList or {})
  for i=1,cnt do
    local a=g.displaySkillList[i] local e=a and a.activeEffect.grantedEffect
    for s=1,(e and #e.statSets or 0) do if n<8 then
      if n>0 or s>1 then
        a=g.displaySkillList[i] local src=a.activeEffect.srcInstance g.mainActiveSkill=i src.statSet=src.statSet or {} src.statSet[e.id]=s build.buildFlag=true runCallback('OnFrame')
      end
      n=n+1 local env=build.calcsTab.mainEnv local ms=env.player.mainSkill local o=build.calcsTab.mainOutput local m=o.Minion local r={}
      for _,k in ipairs(K) do local v=o[k] if type(v)=='number' and v~=0 then r[#r+1]=q(k)..':'..f(v) end end
      if m then for _,k in ipairs{'CombinedDPS','TotalDPS','TotalDotDPS','AverageHit','CritChance','CritMultiplier','Speed'} do if type(m[k])=='number' then r[#r+1]=q('m'..k)..':'..f(m[k]) end end end
      local ef={} for _,x in ipairs(ms.effectList) do if x.grantedEffect.support then ef[#ef+1]=q(x.grantedEffect.id) end end
      local lb=e.statSets[s] and e.statSets[s].label or ''
      P[#P+1]='{"id":'..q(e.id)..',"ss":'..s..',"n":'..q(e.name or '')..',"p":'..q(tostring(lb))..',"lv":'..f(ms.activeEffect.level)..',"why":'..q(tostring(ms.disableReason or ''))..',"off":'..tostring(ms.activeEffect.statSet and ms.activeEffect.statSet.skillFlags and ms.activeEffect.statSet.skillFlags.disable and true or false)..',"sup":['..table.concat(ef,',')..'],"o":{'..table.concat(r,',')..'}}'
    end end
  end
  collectgarbage() return '{"parts":['..table.concat(P,',')..']}'
end
-- recherche de supports : le build reste chargé, on ne change que les gemmes du groupe mesuré
local BG,BM
local function setSup(ids)
  local L=BG.gemList for i=#L,1,-1 do if L[i].__t then table.remove(L,i) end end
  for id in ids:gmatch('[^,]+') do local gd for _,g in pairs(data.gems) do if g.grantedEffectId==id then gd=g break end end
    if gd then L[#L+1]={__t=true,nameSpec=gd.name,gemId=gd.id,skillId=id,level=1,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,statSet={},statSetCalcs={}} end end
  build.skillsTab:ProcessSocketGroup(BG)
end
function __bopen(xml)
  loadBuildFromXML(xml,'calc')
  if __mainObject__.promptMsg then local m=__mainObject__.promptMsg __mainObject__.promptMsg=nil error(tostring(m)) end
  for i,x in ipairs(build.skillsTab.socketGroupList) do if x.label=='__b' then build.mainSocketGroup=i end end
  itemq() BG=build.skillsTab.socketGroupList[build.mainSocketGroup] BM=build.skillsTab return '1'
end
-- lots : 'id,id;id,id' ; eid et ss = partie mesurée
function __btry(lots,eid,ss)
  if not BG or build.skillsTab~=BM then return 'null' end -- un autre calcul a rechargé un build
  local R={} for set in (lots..';'):gmatch('([^;]*);') do
    setSup(set)
    for pass=1,2 do build.buildFlag=true runCallback('OnFrame') local ok=true
      for i,a in ipairs(BG.displaySkillList or {}) do local e=a.activeEffect.grantedEffect if e.id==eid then local src=a.activeEffect.srcInstance src.statSet=src.statSet or {}
        if BG.mainActiveSkill~=i or (src.statSet[e.id] or 1)~=ss then BG.mainActiveSkill=i src.statSet[e.id]=ss ok=false end break end end
      if ok then break end end
    local o=build.calcsTab.mainOutput local m=o.Minion or {} local r={}
    for _,k in ipairs{'CombinedDPS','TotalDPS','TotalDotDPS','AverageDamage','TotalEHP','Life','EnergyShield','Armour','Evasion','Ward','LifeRegenRecovery','EnergyShieldRegenRecovery','NetLifeRegen','LifeLeechGainRate','EnergyShieldLeechGainRate','LifeOnHitRate','PhysicalMaximumHitTaken','FireMaximumHitTaken','ColdMaximumHitTaken','LightningMaximumHitTaken','ChaosMaximumHitTaken','ManaPerSecondCost'} do local v=o[k] if type(v)=='number' and v==v and v~=0 then if v>1e300 then v=1e300 end r[#r+1]=q(k)..':'..string.format('%.10g',v) end end
    if m.CombinedDPS then r[#r+1]='"mCombinedDPS":'..string.format('%.10g',m.CombinedDPS) end
    r[#r+1]='"lv":'..string.format('%d',build.calcsTab.mainEnv.player.mainSkill.activeEffect.level or 0)
    R[#R+1]='{'..table.concat(r,',')..'}' end
  collectgarbage() return '['..table.concat(R,',')..']'
end
-- tableau par niveau : le build chargé par __bopen, seul le niveau de la gemme change
function __blvl(lo,hi,eid,ss)
  if not BG or build.skillsTab~=BM then return 'null' end
  local ge,sk=nil,nil for _,x in ipairs(BG.gemList) do local e=x.gemData and x.gemData.grantedEffect or x.grantedEffect if e and not e.support then sk=x break end end
  if not sk then return '{"rows":[]}' end
  -- skill donné par un objet : son niveau est relu sur l'objet à chaque calcul, on le change donc là
  local GS={} if BG.source then for _,it in pairs(build.itemsTab.items) do for _,z in ipairs(it.grantedSkills or {}) do if z.skillId==sk.skillId then GS[#GS+1]={z,z.level} end end end end
  local function put(l) sk.level=l for _,z in ipairs(GS) do z[1].level=l end end
  local function run()
    for pass=1,2 do build.buildFlag=true runCallback('OnFrame') local ok=true
      for i,a in ipairs(BG.displaySkillList or {}) do local e=a.activeEffect.grantedEffect if e.id==eid then ge=e local src=a.activeEffect.srcInstance src.statSet=src.statSet or {}
        if BG.mainActiveSkill~=i or (src.statSet[e.id] or 1)~=ss then BG.mainActiveSkill=i src.statSet[e.id]=ss ok=false end break end end
      if ok then break end end
    return build.calcsTab.mainEnv.player.mainSkill.activeEffect.level end
  local g0=sk.level local cur=run() local bonus=cur-g0 local R={}
  local max=0 for l in pairs(ge.levels) do if l>max then max=l end end
  for lv=lo,math.min(hi,max) do if lv-bonus>=1 then put(lv-bonus) local real=run()
    if real==lv then
      local o=build.calcsTab.mainOutput local m=o.Minion or {} local r={} local set=ge.statSets[ss] or ge.statSets[1]
      for _,k in ipairs{'CombinedDPS','TotalDPS','TotalDotDPS','AverageDamage','ManaCost','ManaPerSecondCost','LifeCost','CritChance'} do local v=o[k] if type(v)=='number' and v==v and v~=0 and v<1e300 then r[#r+1]=q(k)..':'..string.format('%.10g',v) end end
      if m.CombinedDPS then r[#r+1]='"mCombinedDPS":'..string.format('%.10g',m.CombinedDPS) end
      local t='' local L=(set.levels[lv] or {}).baseMultiplier or (ge.levels[lv] or {}).baseMultiplier if L then t=math.floor(L*100+.5)..' % de l’arme' end
      pcall(function() local st=calcLib.buildSkillInstanceStats({level=lv,quality=0,actorLevel=(ge.levels[lv] or {}).levelRequirement},ge,set)
        local seen={} for _,ln in ipairs((data.describeStats(st,set.statDescriptionScope))) do if not seen[ln] then seen[ln]=1 ln=ln:gsub('%^x%x%x%x%x%x%x',''):gsub('%^%d','') local a,b=ln:match('Deals ([%d%.]+) to ([%d%.]+)') if a then local v=a..' à '..b if not t:find(v,1,true) then t=(t~='' and t..' + ' or '')..v end else a=ln:match('Deals ([%d%.]+)[^\n]* per second') or ln:match('Deals ([%d%.]+) Base') if a then t=(t~='' and t..' + ' or '')..a..' par s' end end end end end)
      R[#R+1]='{"l":'..lv..',"g":'..(lv-bonus)..',"b":'..q(t)..',"o":{'..table.concat(r,',')..'}}' end end end
  for _,z in ipairs(GS) do z[1].level=z[2] end sk.level=g0 run() collectgarbage()
  return '{"cur":'..cur..',"bonus":'..bonus..',"max":'..max..',"rows":['..table.concat(R,',')..']}'
end
