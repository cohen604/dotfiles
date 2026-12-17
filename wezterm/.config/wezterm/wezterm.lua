local wezterm = require("wezterm")
local act = wezterm.action
local config = wezterm.config_builder()

-- Do not depend on the environment inherited by a GUI-launched WezTerm.
config.set_environment_variables = {
	SHELL = "/bin/zsh",
	STARSHIP_CONFIG = wezterm.home_dir .. "/.config/starship.toml",
}

-- WezTerm owns the native window; Zellij owns sessions, tabs, and panes.
-- Start through a login shell so .zprofile initializes Homebrew's PATH before
-- the Zellij server is created. Interactive pane shells then inherit it.
config.default_prog = {
	"/bin/zsh",
	"-l",
	"-c",
	"exec zellij attach --create main",
}

-- Keep familiar macOS tab shortcuts, but forward them to Zellij instead of
-- creating a second layer of WezTerm tabs. These send the same Alt-q leader
-- sequence used interactively below.
local function zellij_command(key)
	return act.Multiple({
		act.SendKey({ key = "q", mods = "ALT" }),
		act.SendString(key),
	})
end

config.keys = {
	{ key = "t", mods = "CMD", action = zellij_command("tn") },
	{ key = "[", mods = "CMD|SHIFT", action = act.SendKey({ key = "h", mods = "ALT" }) },
	{ key = "]", mods = "CMD|SHIFT", action = act.SendKey({ key = "l", mods = "ALT" }) },
	{ key = "0", mods = "CMD", action = zellij_command("0") },
	{ key = "1", mods = "CMD", action = zellij_command("1") },
	{ key = "2", mods = "CMD", action = zellij_command("2") },
	{ key = "3", mods = "CMD", action = zellij_command("3") },
}

config.initial_cols = 120
config.initial_rows = 28
config.font_size = 18
config.font = wezterm.font("IosevkaTerm Nerd Font Mono")
config.color_scheme = "Gruvbox Dark (Gogh)"
config.window_decorations = "RESIZE"
config.hide_tab_bar_if_only_one_tab = true
config.window_close_confirmation = "NeverPrompt"

return config
