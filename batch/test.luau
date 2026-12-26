local advance = require("./Steps")
local orders = require("./orders")
assert(#orders == 11)
for _,route in orders do
    local state={index=1,ready=0,finished=0}
    assert(advance(state,route,2,0)=="Next: step" and state.index==1)
    local now=0
    for i,step in route do
        if state.ready > now then
            assert(string.find(advance(state,route,i,now),"Wait") and state.index==i)
        end
        now=state.ready
        advance(state,route,i,now)
        assert(state.ready==now+step[3])
    end
    assert(state.index==1 and state.finished==1)
    advance(state,route,#route,now+10)
    assert(state.finished==1)
end
print("Eleven routes passed order, wait, reset and repeated completion checks")
