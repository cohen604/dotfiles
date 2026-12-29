-- GW2 changes cursor icons when hovering over controls. Composite the cursor
-- and the game together to avoid switching between XR24 and XR30 on hover.
local saved, focused

local function isGuildWars(window)
    if not window then return false end
    local class = (window.class or ""):lower()
    return class == "steam_app_1284210" or class == "gw2-64.exe"
        or (window.xwayland and window.title == "Guild Wars 2")
end

local function update(window)
    if isGuildWars(window) then
        focused = window.address
        if saved then return end
        saved = {
            render = { direct_scanout = hl.get_config("render:direct_scanout") },
            cursor = { no_hardware_cursors = hl.get_config("cursor:no_hardware_cursors") },
        }
        hl.config({ render = { direct_scanout = 0 }, cursor = { no_hardware_cursors = 1 } })
    elseif saved then
        local restore = saved
        saved, focused = nil, nil
        hl.config(restore)
    end
end

hl.on("window.active", update)
hl.on("window.close", function(window)
    if focused and window.address == focused then update(nil) end
end)
-- Steam may set the class or title after the window receives focus.
local function identify(window)
    if window.active then update(window) end
end
hl.on("window.class", identify)
hl.on("window.title", identify)
hl.on("config.reloaded", function()
    if #hl.get_monitors() > 0 then update(hl.get_active_window()) end
end)
