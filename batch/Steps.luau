-- Each player advances independently. Clock and station come from the server.
return function(state, steps, index, now)
    local current = steps[state.index]
    if index ~= state.index then
        return "Next: "..current[2]
    end
    if now < state.ready then
        return ("Wait %d seconds"):format(math.ceil(state.ready-now))
    end
    local last = state.index == #steps
    state.index = if last then 1 else state.index + 1
    state.ready = now + current[3]
    if last then
        state.finished += 1
        return ("Order complete! Total: %d"):format(state.finished)
    end
    return current[2].." done. Next: "..steps[state.index][2]
end
