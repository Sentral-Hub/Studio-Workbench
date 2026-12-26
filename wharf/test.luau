local use = require("./Fishing")
for roll,price in {3,3,5,8} do
    local a,b = {coins=0},{coins=0}
    assert(use(a,"Market",0,roll) and a.coins==0)
    assert(not use(a,"Other",0,roll))
    use(a,"Pot",0,roll)
    use(a,"Pot",3.99,roll)
    assert(not a.catch and a.ready==4)
    use(a,"Pot",4,roll)
    local fish = a.catch
    assert(fish and not a.ready)
    use(a,"Pot",5,roll)
    assert(a.catch==fish and not a.ready)
    use(b,"Market",5,roll)
    assert(b.coins==0)
    use(a,"Prices",6,roll)
    use(a,"Market",7,roll)
    use(a,"Market",8,roll)
    assert(a.coins==price and not a.catch)
    use(a,"Pot",9,roll)
    assert(a.ready==13)
end
print("Four rolls, early haul, cooldown boundary, full basket, isolated players and duplicate sale passed")
