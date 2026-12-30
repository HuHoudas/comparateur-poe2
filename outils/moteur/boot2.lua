print=function(...) local t={...} for i=1,select('#',...) do t[i]=tostring(t[i]) end __print(table.concat(t,'\t')) end
local function norm(p) p=p:gsub('\\','/'):gsub('/+','/') local n repeat p,n=p:gsub('^%./','') until n==0 return p end
function loadfile(p) local s=__read(norm(p)) if not s then return nil,'cannot open '..p end s=s:gsub('^#[^\n]*','') return load(s,'@'..p) end
function dofile(p) local f,e=loadfile(p) if not f then error(e,2) end return f() end
io={open=function(p,m)
  if m and m:find'[wa]' then return {write=function(s) return s end,close=function() return true end,seek=function()return 0 end,flush=function()end} end
  local s=__read(norm(p)) if not s then return nil,p..': No such file or directory' end
  local h={pos=1}
  function h:read(f) f=f or '*l' if type(f)=='number' then local r=s:sub(h.pos,h.pos+f-1) h.pos=h.pos+f if r=='' then return nil end return r end
    f=f:gsub('^%*','') if f:sub(1,1)=='a' then local r=s:sub(h.pos) h.pos=#s+1 return r end
    if h.pos>#s then return nil end local e=s:find('\n',h.pos,true) or #s+1 local r=s:sub(h.pos,e-1) h.pos=e+1 return r end
  function h:lines() return function() return h:read('*l') end end
  function h:close() return true end function h:seek() return #s end return h end,
  lines=function(p) local h=assert(io.open(p)) return h:lines() end,read=function()end,write=function()end,stdout={write=function()end},stderr={write=function()end}}
os={time=function() return math.floor(__now()/1000) end,clock=function() return __now()/1000 end,date=function(f) if f and f:find'%*t' then return {year=2026,month=1,day=1,hour=0,min=0,sec=0} end return '2026-01-01' end,getenv=function() end,remove=function()end,rename=function()end,execute=function()end,exit=function() error'exit' end,tmpname=function() return 'x' end,difftime=function(a,b) return a-b end}
package={loaded={io=io,os=os,string=string,table=table,math=math,debug=debug,coroutine=coroutine},preload={},path=''}
function require(n) local L=package.loaded if L[n]~=nil then return L[n] end local P=package.preload[n] if P then L[n]=P(n) if L[n]==nil then L[n]=true end return L[n]~=true and L[n] or nil end
  local p=n:gsub('%.','/') for _,q in ipairs{p..'.lua','rlua/'..p..'.lua','rlua/'..p..'/init.lua'} do local s=__read(q) if s then local r=assert(load(s,'@'..q))(n) if r==nil then r=true end if L[n]==nil then L[n]=r end return L[n] end end error("module '"..n.."' not found",2) end
