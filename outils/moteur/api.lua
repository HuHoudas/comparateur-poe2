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
