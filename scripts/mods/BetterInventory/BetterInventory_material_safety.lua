local MaterialSafety = {}

local TEXTURE_PASS_TYPES = {
	rotated_texture = true,
	texture = true,
	texture_uv = true,
}
local DEFAULT_TEXTURE_MATERIAL = "content/ui/materials/icons/items/containers/item_container_landscape"
local INVENTORY_FRAME_MATERIAL = "content/ui/materials/frames/frame_tile_2px"
local OWNED_UNAVAILABLE_MATERIAL_REPLACEMENTS = {
	["content/ui/materials/frames/line_thin_dashed_animated"] = INVENTORY_FRAME_MATERIAL,
}
local EQUIPPED_HIGHLIGHT_STYLE_PREFIX = "better_inventory_equipped_highlight"
local NEW_ITEM_HIGHLIGHT_STYLE_PREFIX = "better_inventory_new_item_highlight"
local GUARDED_MARKER = "better_inventory_material_guarded"
-- UIWidget copies only the pass fields it knows, so the marker is lost on real cards;
-- their guarded functions are recognized by identity instead of being wrapped again.
local guarded_functions = setmetatable({}, { __mode = "k" })
local WARNING_MARKER_PREFIX = "better_inventory_invalid_material_warning_"

local function valid_material_reference(value)
	local value_type = type(value)

	return value_type == "userdata" or value_type == "string" and value ~= ""
end

local function owned_highlight_style(style_id, prefix)
	return style_id == prefix or type(style_id) == "string" and string.sub(style_id, 1, #prefix + 1) == prefix .. "_"
end

local function owns_unavailable_material(pass)
	local style_id = pass and pass.style_id

	return owned_highlight_style(style_id, EQUIPPED_HIGHLIGHT_STYLE_PREFIX) or owned_highlight_style(style_id, NEW_ITEM_HIGHLIGHT_STYLE_PREFIX)
end

local function replacement_material(value, allow_owned_replacement)
	return allow_owned_replacement and type(value) == "string" and OWNED_UNAVAILABLE_MATERIAL_REPLACEMENTS[value] or nil
end

local function normalized_material(value, allow_owned_replacement)
	return replacement_material(value, allow_owned_replacement) or value
end

local function resolved_fallback(pass, explicit_fallback, allow_owned_replacement)
	if valid_material_reference(explicit_fallback) then
		return normalized_material(explicit_fallback, allow_owned_replacement)
	end

	local pass_fallback = pass and pass.value

	return valid_material_reference(pass_fallback) and normalized_material(pass_fallback, allow_owned_replacement) or DEFAULT_TEXTURE_MATERIAL
end

local function warn_once(mod, content, value_id, invalid_value, fallback)
	if type(content) ~= "table" then
		return
	end

	local marker = WARNING_MARKER_PREFIX .. tostring(value_id)

	if content[marker] then
		return
	end

	content[marker] = true

	if mod and type(mod.warning) == "function" then
		pcall(mod.warning, mod, "Repaired invalid UI material field '%s' (received %s); fallback is '%s'.", tostring(value_id), type(invalid_value), tostring(fallback))
	end
end

local function repair_dynamic_material(mod, content, value_id, fallback, allow_owned_replacement)
	if type(content) ~= "table" or type(value_id) ~= "string" or value_id == "" then
		return false
	end

	local value = content[value_id]
	local replacement = replacement_material(value, allow_owned_replacement)

	if replacement then
		content[value_id] = replacement

		return true
	end

	if valid_material_reference(value) then
		return false
	end

	content[value_id] = fallback
	warn_once(mod, content, value_id, value, fallback)

	return true
end

local function guard_pass(mod, pass, explicit_fallback)
	if type(pass) ~= "table" or not TEXTURE_PASS_TYPES[pass.pass_type] then
		return false
	end

	local allow_owned_replacement = owns_unavailable_material(pass)
	local static_replacement = replacement_material(pass.value, allow_owned_replacement)

	if static_replacement then
		pass.value = static_replacement
	end

	if type(pass.value_id) ~= "string" or pass.value_id == "" then
		return static_replacement ~= nil
	end

	if pass[GUARDED_MARKER] or pass.change_function and guarded_functions[pass.change_function] then
		return static_replacement ~= nil
	end

	local fallback = resolved_fallback(pass, explicit_fallback, allow_owned_replacement)
	local value_id = pass.value_id
	local original_change_function = pass.change_function

	pass.value = valid_material_reference(pass.value) and pass.value or fallback
	pass[GUARDED_MARKER] = true
	if type(original_change_function) == "function" then
		pass.change_function = function(content, style, animations, dt)
			-- Repair before delegating so compatibility callbacks never receive the
			-- numeric render-target grid index as the card's material reference.
			repair_dynamic_material(mod, content, value_id, fallback, allow_owned_replacement)
			original_change_function(content, style, animations, dt)

			-- A native or third-party callback may itself rewrite the dynamic value.
			-- Revalidate immediately before UIPasses asks UIRenderer to create it.
			repair_dynamic_material(mod, content, value_id, fallback, allow_owned_replacement)
		end
	else
		-- Most card texture passes have no native change callback. One validation
		-- is sufficient and removes a redundant function call from every draw.
		pass.change_function = function(content)
			repair_dynamic_material(mod, content, value_id, fallback, allow_owned_replacement)
		end
	end

	guarded_functions[pass.change_function] = true

	return true
end

MaterialSafety.guard_blueprint = function(mod, blueprint)
	local passes = blueprint and blueprint.pass_template

	if type(passes) ~= "table" then
		return 0
	end

	local guarded = 0

	for index = 1, #passes do
		guarded = guard_pass(mod, passes[index]) and guarded + 1 or guarded
	end

	return guarded
end

MaterialSafety.guard_widget = function(mod, widget, explicit_fallback)
	local passes = widget and widget.passes

	if type(passes) ~= "table" then
		return 0
	end

	local guarded = 0

	for index = 1, #passes do
		local pass = passes[index]
		local fallback = pass and pass.style_id == "icon" and explicit_fallback or nil

		guarded = guard_pass(mod, pass, fallback) and guarded + 1 or guarded
	end

	return guarded
end

MaterialSafety.guard_inventory_widget = function(mod, item_grid, widget)
	local view = item_grid and item_grid._parent

	-- InventoryWeaponsView can own more than its primary item grid. Equipment
	-- switching and optional integrations may refresh a secondary grid instead,
	-- but every grid owned by this exact view has the same dynamic icon contract.
	if not view or view.__class_name ~= "InventoryWeaponsView" then
		return 0
	end

	return MaterialSafety.guard_widget(mod, widget)
end

MaterialSafety.guard_loadout_widget = function(mod, view, widget)
	-- InventoryView's equipped-slot widgets do not pass through ViewElementGrid.
	-- Guard them at their own construction boundary so later asynchronous icon
	-- refreshes cannot pass a numeric atlas index to UIRenderer as a material.
	if not view or view.__class_name ~= "InventoryView" then
		return 0
	end

	return MaterialSafety.guard_widget(mod, widget)
end

MaterialSafety.valid_material_reference = valid_material_reference
MaterialSafety.guard_pass = guard_pass
MaterialSafety.INVENTORY_FRAME_MATERIAL = INVENTORY_FRAME_MATERIAL

return MaterialSafety
