-- Keep SDR by default and switch when fullscreen content requests HDR.
hl.config({ render = { cm_auto_hdr = 1 } })

-- Match both HDMI and DisplayPort. Some Wine games don't set a content type,
-- so enable VRR for all fullscreen windows on the UltraGear.
hl.monitor({
    output   = "desc:LG Electronics LG ULTRAGEAR",
    mode     = "highres", -- Fastest rate at full resolution, even with two preferred modes.
    position = "auto",
    scale    = "auto",
    vrr      = 2,
    bitdepth = 10,
    cm       = "srgb",
})

require("config.game-performance")
require("config.gw2-cursor")
