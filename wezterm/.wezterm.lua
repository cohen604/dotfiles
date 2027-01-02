-- Pull in the wezterm API
local wezterm = require("wezterm")

-- This will hold the configuration.
local config = wezterm.config_builder()

-- This is where you actually apply your config choices

-- For example, changing the color scheme:
config.color_scheme = "Gruvbox Dark (Gogh)"

-- Font
config.font = wezterm.font("Iosevka Nerd Font Mono")
config.font_size = 16

-- Display Hebrew correctly, keeping lines left-to-right (so dates stay on the left)
config.bidi_enabled = true
config.bidi_direction = "LeftToRight"

-- and finally, return the configuration to wezterm
return config
