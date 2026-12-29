-- Use one temporary power profile hold, even with multiple games or workspaces.
local service = "hyprland-game-performance.service"
local requested, pending

local function gameOpen()
    for _, window in ipairs(hl.get_windows({ mapped = true })) do
        local class = (window.class or ""):lower()
        if window.content_type == "game" or class:match("^steam_app_%d+$")
            or class == "gamescope" or class == "gw2-64.exe"
            or class == "wow.exe" or class == "wowclassic.exe" then
            return true
        end
    end
    return false
end

-- Wait for window rules and unmapping to settle before checking all windows.
local function reconcile()
    if pending then return end
    pending = hl.timer(function()
        pending = nil
        local needed = gameOpen()
        if needed == requested then return end
        requested = needed
        local action = needed and "start" or "stop"
        hl.exec_cmd("systemctl --user " .. action .. " " .. service)
    end, { timeout = 250, type = "oneshot" })
end

-- During offline config verification there are no monitors or event loop.
hl.on("config.reloaded", function()
    if #hl.get_monitors() > 0 then reconcile() end
end)

for _, event in ipairs({
    "hyprland.start", "window.open", "window.close",
    "window.class", "window.fullscreen", "window.update_rules",
}) do
    hl.on(event, reconcile)
end
