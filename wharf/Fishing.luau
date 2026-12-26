-- Session-only catch ledger. The server supplies time and station identity.
local prices = {Mackerel=3, SeaBass=5, Lobster=8}
local kinds = {"Mackerel","Mackerel","SeaBass","Lobster"}

return function(state, action, now, roll)
    if action == "Market" then
        if not state.catch then return "Bring a catch from the lobster pot." end
        local value = prices[state.catch]
        state.coins += value
        state.catch = nil
        return ("Sold for %d coins. Balance: %d"):format(value,state.coins)
    elseif action == "Prices" then
        return "Mackerel 3 | Sea bass 5 | Lobster 8"
    elseif action ~= "Pot" then
        return nil
    end
    if state.catch then return "Take your catch to the fish counter." end
    if not state.ready then
        state.ready = now + 4
        return "Pot set. Check it again in 4 seconds."
    end
    if now < state.ready then
        return ("Haul in %d seconds."):format(math.ceil(state.ready-now))
    end
    state.ready = nil
    state.catch = kinds[roll]
    local name = if state.catch == "SeaBass" then "Sea bass" else state.catch
    return name .. " caught! Sell at the counter."
end
