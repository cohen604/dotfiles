local wezterm = require("wezterm")
local act = wezterm.action
local config = wezterm.config_builder()

config.default_prog = { "/bin/zsh", "-l" }
config.set_environment_variables = { SHELL = "/bin/zsh" }

config.font = wezterm.font("Iosevka Nerd Font Mono")
config.font_size = 16
config.color_scheme = "Gruvbox Dark (Gogh)"
config.initial_cols = 120
config.initial_rows = 28
config.window_decorations = "RESIZE"
config.hide_tab_bar_if_only_one_tab = true

config.keys = {
    { key = "c", mods = "SUPER", action = act.CopyTo("Clipboard") },
    { key = "v", mods = "SUPER", action = act.PasteFrom("Clipboard") },
}

-- WezTerm normally copies on release, including double and triple clicks.
local function left_release(mods, clicks, action)
    return {
        event = { Up = { streak = clicks, button = "Left" } },
        mods = mods,
        action = action,
    }
end

config.mouse_bindings = {
    left_release("NONE", 1, act.OpenLinkAtMouseCursor),
    left_release("NONE", 2, act.Nop),
    left_release("NONE", 3, act.Nop),
    left_release("SHIFT", 1, act.Nop),
    left_release("ALT", 1, act.Nop),
    left_release("SHIFT|ALT", 1, act.Nop),
    {
        event = { Down = { streak = 1, button = "Middle" } },
        mods = "NONE",
        action = act.Nop,
    },
}

return config
