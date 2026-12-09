local UIWorkspaceSettings = require("scripts/settings/ui/ui_workspace_settings")
local UIWidget = require("scripts/managers/ui/ui_widget")

local MINIMUM_HEIGHT = 112
local LINE_HEIGHT = 26
local VERTICAL_PADDING = 8

local function status_height(line_count)
	return math.max(MINIMUM_HEIGHT, VERTICAL_PADDING + math.max(0, tonumber(line_count) or 0) * LINE_HEIGHT)
end

local definitions = {
	scenegraph_definition = {
		screen = UIWorkspaceSettings.screen,
		status = {
			parent = "screen",
			horizontal_alignment = "center",
			vertical_alignment = "top",
			size = { 760, MINIMUM_HEIGHT },
			position = { 0, 42, 80 },
		},
	},
	widget_definitions = {
		status = UIWidget.create_definition({
			{
				pass_type = "rect",
				style = { color = { 150, 14, 25, 20 }, offset = { 0, 0, 0 } },
			},
			{
				pass_type = "rect",
				style = { color = { 220, 164, 139, 69 }, size = { 4, nil }, offset = { 0, 0, 1 } },
			},
			{
				pass_type = "text",
				style_id = "text",
				value = "",
				value_id = "text",
				style = {
					font_size = 21,
					font_type = "proxima_nova_bold",
					horizontal_alignment = "center",
					text_color = { 255, 225, 225, 210 },
					vertical_alignment = "top",
					offset = { 12, 4, 2 },
					size = { 736, MINIMUM_HEIGHT - VERTICAL_PADDING },
				},
			},
		}, "status"),
	},
}

local HudElementBetterInventoryAutoCrafter = class("HudElementBetterInventoryAutoCrafter", "HudElementBase")

local function noop() end
local function not_matchmaking() return false end

local function visible_context()
	local managers = rawget(_G, "Managers")
	local state = managers and managers.state
	local game_mode = state and state.game_mode
	local ok, mode = pcall(game_mode and game_mode.game_mode_name or noop, game_mode)

	if not ok or mode ~= "hub" and mode ~= "hub_singleplay" then
		return false
	end

	local party = managers and managers.party_immaterium
	local matchmaking_ok, matchmaking = pcall(party and party.is_in_matchmaking or not_matchmaking, party)

	return not matchmaking_ok or matchmaking ~= true
end

HudElementBetterInventoryAutoCrafter.init = function (self, parent, draw_layer, start_scale)
	HudElementBetterInventoryAutoCrafter.super.init(self, parent, draw_layer, start_scale, definitions)
	self._visible = false
	self._better_inventory_presentation_revision = nil
end

HudElementBetterInventoryAutoCrafter.update = function (self, dt, t, ui_renderer, render_settings, input_service)
	local bridge = rawget(_G, "AutoCrafterHelperHudState")
	-- The HUD stays drawn under hub views; where the in-view overlay already
	-- shows this status, step aside so it isn't displayed twice.
	local overlay_shown = bridge and bridge.view_overlay_drawn == true

	if overlay_shown then
		bridge.view_overlay_drawn = false
	end

	local enabled = bridge and not overlay_shown and type(bridge.enabled) == "function" and bridge.enabled() == true and visible_context()
	local widget = self._widgets_by_name.status
	local text, line_count, revision = "", 0, false

	if enabled and type(bridge.presentation) == "function" then
		text, line_count, revision = bridge.presentation()
	end

	text = type(text) == "string" and text or ""
	line_count = tonumber(line_count) or 0
	self._visible = text ~= ""

	if revision ~= self._better_inventory_presentation_revision then
		local height = status_height(line_count)
		local scenegraph = self._ui_scenegraph and self._ui_scenegraph.status

		if scenegraph and scenegraph.size then
			scenegraph.size[2] = height
		end
		widget.style.text.size[2] = height - VERTICAL_PADDING
		widget.content.text = text
		self._better_inventory_presentation_revision = revision
	end

	widget.visible = self._visible
	HudElementBetterInventoryAutoCrafter.super.update(self, dt, t, ui_renderer, render_settings, input_service)
end

HudElementBetterInventoryAutoCrafter.draw = function (self, dt, t, ui_renderer, render_settings, input_service)
	if self._visible then
		HudElementBetterInventoryAutoCrafter.super.draw(self, dt, t, ui_renderer, render_settings, input_service)
	end
end

return HudElementBetterInventoryAutoCrafter
