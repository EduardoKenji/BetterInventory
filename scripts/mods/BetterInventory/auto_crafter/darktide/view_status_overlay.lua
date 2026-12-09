local UIRenderer = require("scripts/managers/ui/ui_renderer")
local UIWidget = require("scripts/managers/ui/ui_widget")

local Overlay = {}

local WIDTH = 760
local MINIMUM_HEIGHT = 112
local LINE_HEIGHT = 26
local VERTICAL_PADDING = 8
local TOP_INSET = 42
local BRUNT_HORIZONTAL_OFFSET = 360

local function status_height(line_count)
	return math.max(MINIMUM_HEIGHT, VERTICAL_PADDING + math.max(0, tonumber(line_count) or 0) * LINE_HEIGHT)
end

local WIDGET_DEFINITION = UIWidget.create_definition({
	{
		pass_type = "rect",
		style_id = "background",
		style = {
			color = { 150, 14, 25, 20 },
			horizontal_alignment = "center",
			offset = { 0, TOP_INSET, 0 },
			size = { WIDTH, MINIMUM_HEIGHT },
			vertical_alignment = "top",
		},
	},
	{
		pass_type = "rect",
		style_id = "accent",
		style = {
			color = { 220, 164, 139, 69 },
			horizontal_alignment = "center",
			offset = { -(WIDTH - 4) * 0.5, TOP_INSET, 1 },
			size = { 4, MINIMUM_HEIGHT },
			vertical_alignment = "top",
		},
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
			offset = { 0, TOP_INSET + 4, 2 },
			size = { WIDTH - 24, MINIMUM_HEIGHT - VERTICAL_PADDING },
			text_color = { 255, 225, 225, 210 },
			vertical_alignment = "top",
		},
	},
}, "screen")

local function supported_view(view)
	local class_name = view and view.__class_name

	if type(class_name) ~= "string" then
		return false
	end

	if string.find(class_name, "Vendor", 1, true) then
		return true
	end

	if string.find(class_name, "Inventory", 1, true) and not string.find(class_name, "Background", 1, true) then
		return true
	end

	return string.find(class_name, "Crafting", 1, true) ~= nil
end

local function horizontal_offset(view)
	local class_name = view and view.__class_name

	-- Brunt's Custom Armoury owns a wide panel on the left side of the screen.
	-- Move only this vendor overlay clear of that panel; other views stay centered.
	if string.find(class_name, "CreditsGoodsVendorView", 1, true) then
		return BRUNT_HORIZONTAL_OFFSET
	end

	return 0
end

local function call_method(object, method, ...)
	return object[method](object, ...)
end

-- Tab hosts (e.g. the Armoury Exchange under Brunt's Armoury) are views too and
-- may match supported_view; prefer the top view so the status shows once.
-- Unknown UI state keeps the old behaviour of drawing. A top view whose draw
-- isn't hooked (class() copied BaseView.draw before BI loaded) never draws,
-- so a covered view may still draw once the top view has been silent briefly.
local TOP_VIEW_SILENCE_SECONDS = 0.25
local last_top_view_draw_t

local function top_view_drew_recently(t)
	return type(t) == "number" and type(last_top_view_draw_t) == "number"
		and t >= last_top_view_draw_t and t - last_top_view_draw_t < TOP_VIEW_SILENCE_SECONDS
end

local function is_top_view(view)
	local managers = rawget(_G, "Managers")
	local ui = managers and managers.ui
	local ok, name = pcall(call_method, ui, "active_top_view")

	if not ok or name == nil then
		return true
	end

	local instance_ok, top = pcall(call_method, ui, "view_instance", name)

	return not instance_ok or top == nil or rawequal(top, view)
end

local function active_bridge()
	local bridge = rawget(_G, "AutoCrafterHelperHudState")

	if not bridge or type(bridge.enabled) ~= "function" or bridge.enabled() ~= true then
		return
	end

	return bridge
end

local function status_presentation(view, bridge, t)
	-- The post-draw hooks also see unrelated native views. Check the cached HUD
	-- gate before reading class names so the disabled/settled path performs no
	-- view classification or presentation work.
	if not bridge or not supported_view(view) then
		return
	end

	local top = is_top_view(view)

	if not top and top_view_drew_recently(t) then
		return
	end

	if type(bridge.visible_context) == "function" and bridge.visible_context(view) ~= true then
		return
	end

	if type(bridge.presentation) ~= "function" then
		return
	end

	local text, line_count, revision = bridge.presentation()

	if type(text) == "string" and text ~= "" then
		return text, tonumber(line_count) or 0, revision, top
	end
end

local function draw_status_overlay(view, dt, t, input_service, layer, bridge)
	local text, line_count, revision, top = status_presentation(view, bridge, t)
	local ui_renderer = view and (view._ui_default_renderer or view._ui_renderer)

	if not text or not ui_renderer or not view._ui_scenegraph or not view._render_settings then
		return false
	end

	local widget = view._auto_crafter_status_overlay

	if not widget then
		widget = UIWidget.init("auto_crafter_status_overlay", WIDGET_DEFINITION)
		view._auto_crafter_status_overlay = widget
	end

	if widget._better_inventory_presentation_revision ~= revision then
		local height = status_height(line_count)

		widget.content.text = text
		widget.style.background.size[2] = height
		widget.style.accent.size[2] = height
		widget.style.text.size[2] = height - VERTICAL_PADDING
		widget.offset[1] = horizontal_offset(view)
		widget.offset[2] = 0
		widget.offset[3] = 0
		widget._better_inventory_presentation_revision = revision
	end

	local render_settings = view._render_settings
	local previous_layer = render_settings.start_layer

	render_settings.start_layer = (tonumber(layer) or tonumber(previous_layer) or 0) + 200
	UIRenderer.begin_pass(ui_renderer, view._ui_scenegraph, input_service, dt, render_settings)
	UIWidget.draw(widget, ui_renderer)
	UIRenderer.end_pass(ui_renderer)
	render_settings.start_layer = previous_layer
	bridge.view_overlay_drawn = true

	if top then
		last_top_view_draw_t = t
	end

	return true
end

local function is_inventory_view(view)
	return tostring(view and view.__class_name or "") == "InventoryView"
end

local function install_post_draw(mod, view_class, predicate)
	if not view_class or type(view_class.draw) ~= "function" then
		return false
	end

	-- A normal wrapping hook would execute Darktide's complete native draw chain
	-- inside BetterInventory's callback. Hook profilers would then charge every
	-- widget, element, and third-party draw below it to BetterInventory. A safe
	-- hook runs only this small post-draw overlay callback after native rendering.
	mod:hook_safe(view_class, "draw", function(view, dt, t, input_service, layer)
		local bridge = active_bridge()

		if bridge and (not predicate or predicate(view)) then
			draw_status_overlay(view, dt, t, input_service, layer, bridge)
		end
	end)

	return true
end

function Overlay.install(mod, view_classes)
	if not mod or type(view_classes) ~= "table" then
		return false
	end

	local installed = false
	local base_view = view_classes.base or view_classes[1]
	local brunt_view = view_classes.brunt or view_classes[5]
	local item_grid_view = view_classes.item_grid or view_classes[2]
	local inventory_view = view_classes.inventory or view_classes[3]
	local vendor_view = view_classes.vendor or view_classes[4]

	-- InventoryView calls BaseView.draw before drawing its offscreen grid and
	-- loadout widgets. Let its concrete post-draw hook own the overlay so it is
	-- rendered once and remains above those later passes.
	installed = install_post_draw(mod, base_view, function(view)
		return not is_inventory_view(view)
	end) or installed
	installed = install_post_draw(mod, item_grid_view) or installed
	installed = install_post_draw(mod, inventory_view, is_inventory_view) or installed
	installed = install_post_draw(mod, vendor_view) or installed
	installed = install_post_draw(mod, brunt_view) or installed

	return installed
end

return Overlay
