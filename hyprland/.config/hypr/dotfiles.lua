local d = hl.dsp
local bind = hl.bind

-- Keep Super available for app shortcuts on the remapped K70.
for _, key in ipairs({ "C", "V", "S", "T", "W" }) do
    hl.unbind("SUPER + " .. key)
end

local launcher = "noctalia msg panel-toggle launcher"
local clipboard = "noctalia msg panel-toggle clipboard"
if package.loaded["config.keybinds"] then
    launcher = "qs -c noctalia-shell ipc call launcher toggle"
    clipboard = "qs -c noctalia-shell ipc call launcher clipboard"
end

bind("ALT + Space", d.exec_cmd(launcher))
bind("ALT + SHIFT + V", d.exec_cmd(clipboard))
bind("ALT + C", d.exec_cmd(CALCULATOR or "gnome-calculator"))
bind("ALT + SHIFT + B", d.exec_cmd(BROWSER or "firefox"))
bind("ALT + T", d.exec_cmd("zeditor"))
bind("ALT + Return", d.exec_cmd("wezterm start"))
bind("SUPER + CTRL + S", d.workspace.toggle_special())

for key, direction in pairs({ H = "left", J = "down", K = "up", L = "right" }) do
    bind("ALT + " .. key, d.focus({ direction = direction }))
    bind("ALT + SHIFT + " .. key, d.window.move({ direction = direction }))
end

for workspace = 1, 10 do
    local key = tostring(workspace % 10)
    bind("ALT + " .. key, d.focus({ workspace = workspace }))
    bind("ALT + SHIFT + " .. key, d.window.move({ workspace = workspace, follow = false }))
end
bind("ALT + G", d.focus({ workspace = "name:gaming" }))

hl.config({ dwindle = { preserve_split = true } })
bind("ALT + B", d.layout("preselect r"))
bind("ALT + V", d.layout("preselect d"))
bind("ALT + E", d.layout("togglesplit"))
bind("ALT + W", d.group.toggle())
bind("ALT + F", d.window.fullscreen())
bind("ALT + SHIFT + Space", d.window.float({ action = "toggle" }))
bind("ALT + Q", d.window.close())
bind("ALT + SHIFT + C", d.exec_cmd("hyprctl reload"))

bind("ALT + R", d.submap("resize"))
hl.define_submap("resize", function()
    local function resize(key, x, y)
        bind(key, d.window.resize({ x = x, y = y, relative = true }), { repeating = true })
    end
    resize("H", -50, 0)
    resize("J", 0, 50)
    resize("K", 0, -50)
    resize("L", 50, 0)
    bind("Escape", d.submap("reset"))
    bind("Return", d.submap("reset"))
end)

-- Kanata sends F13 to enter gaming mode and F14 to leave it. Use keycodes
-- because XKB can translate these function keys into media keys.
local function bindMode(code, submap, message)
    bind("SUPER + ALT + code:" .. code, function()
        hl.dispatch(d.submap(submap))
        hl.notification.create({ text = message, timeout = 1200 })
    end, { submap_universal = true, dont_inhibit = true })
end
bindMode(191, "passthrough", "Gaming mode")
bindMode(192, "reset", "Desktop mode")

-- Keep passthrough available on keyboards without Kanata.
local passthrough = "SUPER + ALT + G"
bind(passthrough, d.submap("passthrough"))
hl.define_submap("passthrough", function()
    bind(passthrough, d.submap("reset"))
end)

-- Keep the mode and scale chosen by CachyOS.
hl.monitor({ output = MONITOR1 or "", bitdepth = 10 })
