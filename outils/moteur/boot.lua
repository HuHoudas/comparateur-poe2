unpack=table.unpack; loadstring=load
local function s(x) if x>=2147483648 then return x-4294967296 end return x end
bit={}
for _,n in ipairs{'band','bor','bxor','bnot','lshift','rshift'} do local f=bit32[n]; bit[n]=function(...) return s(f(...)) end end
bit.arshift=function(a,b) return s(bit32.arshift(a,b)) end
bit.rol=function(a,b) return s(bit32.lrotate(a,b)) end bit.ror=function(a,b) return s(bit32.rrotate(a,b)) end
bit.tobit=function(a) return s(bit32.band(a)) end
bit.tohex=function(a,n) return string.format('%08x',a%4294967296) end
jit={opt={start=function()end},off=function()end,on=function()end,version='',arch='x64',os='Linux',status=function()end}
package.preload.jit=function() return jit end
package.loaded.bit=bit
local u=setmetatable({next=function(s,i,d) local n=(i or 0)+(d or 1); if n>=1 and n<=#s then return n end end},{__index=string})
package.preload['lua-utf8']=function() return u end
package.preload['lcurl.safe']=function() return nil end
package.preload['lzip']=function() return {} end
package.preload['socket']=function() return {gettime=os.clock} end
package.preload['lua-profiler']=function() return {} end
arg=arg or {}
local E={} function __o(x) if x==nil then return E end return x end
