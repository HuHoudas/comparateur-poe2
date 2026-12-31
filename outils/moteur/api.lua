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
  collectgarbage()
  return '{"out":{'..table.concat(t,',')..'},"skills":['..table.concat(u,',')..'],"found":'..tostring(not skill or found~=nil)..',"main":'..q(ms and ms.activeEffect.grantedEffect.name or '')..',"n":'..(mg and #mg.gemList or 0)..'}'
end
-- builder : mesure chaque partie de la compétence principale du XML
function __bcalc(xml)
  loadBuildFromXML(xml,'calc')
  if __mainObject__.promptMsg then local m=__mainObject__.promptMsg __mainObject__.promptMsg=nil error(tostring(m)) end
  for i,x in ipairs(build.skillsTab.socketGroupList) do if x.label=='__b' and build.mainSocketGroup~=i then build.mainSocketGroup=i build.buildFlag=true runCallback('OnFrame') end end
  local g=build.skillsTab.socketGroupList[build.mainSocketGroup] local P,n={},0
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
      P[#P+1]='{"id":'..q(e.id)..',"n":'..q(e.name or '')..',"p":'..q(tostring(lb))..',"lv":'..f(ms.activeEffect.level)..',"why":'..q(tostring(ms.disableReason or ''))..',"off":'..tostring(ms.activeEffect.statSet and ms.activeEffect.statSet.skillFlags and ms.activeEffect.statSet.skillFlags.disable and true or false)..',"sup":['..table.concat(ef,',')..'],"o":{'..table.concat(r,',')..'}}'
    end end
  end
  collectgarbage() return '{"parts":['..table.concat(P,',')..']}'
end
