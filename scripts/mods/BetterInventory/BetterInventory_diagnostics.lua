local Diagnostics = {}

local state = {
	enabled = false,
	last_sample_at = 0,
	counters = {},
	samples = {},
}

local SAMPLE_INTERVAL = 1
local LOG_EVERY_SAMPLES = 10

local function log_summary(mod)
	if type(mod) ~= "table" or type(mod.info) ~= "function" then
		return
	end

	local parts = {}

	for name, value in pairs(state.counters) do
		parts[#parts + 1] = name .. "=" .. tostring(value)
	end

	table.sort(parts)
	pcall(mod.info, mod, "%s", string.format("Hot-path diagnostics: promises=%d oldest_age=%.1fs lua_kb=%d %s", state.samples.active_promises or 0, state.samples.oldest_operation_age or 0, math.floor(state.samples.lua_memory_kb or 0), table.concat(parts, " ")))
end

local function reset_storage()
	state.last_sample_at = 0
	state.counters = {}
	state.samples = {}
end

Diagnostics.configure = function(mod)
	local enabled = mod and type(mod.get) == "function" and mod:get("debug_enable_hot_path_diagnostics") == true

	if enabled ~= state.enabled then
		state.enabled = enabled
		reset_storage()
	end

	return state.enabled
end

Diagnostics.count = function(name, amount)
	if not state.enabled or type(name) ~= "string" then
		return
	end

	state.counters[name] = (state.counters[name] or 0) + (tonumber(amount) or 1)
end

Diagnostics.update = function(mod, dt, curio_acquisition, features)
	if not state.enabled then
		return false
	end

	state.last_sample_at = state.last_sample_at + math.max(tonumber(dt) or 0, 0)

	if state.last_sample_at < SAMPLE_INTERVAL then
		return true
	end

	state.last_sample_at = 0
	local active_promises = 0
	local oldest_operation_age = 0

	if curio_acquisition then
		local active_read_request_count = curio_acquisition.active_read_request_count or curio_acquisition.active_read_requests

		if type(active_read_request_count) == "function" then
			active_promises = active_promises + (tonumber(active_read_request_count()) or 0)
		end

		if type(curio_acquisition.oldest_read_request_age) == "function" then
			oldest_operation_age = math.max(oldest_operation_age, tonumber(curio_acquisition.oldest_read_request_age()) or 0)
		end
	end

	if features and type(features.automatic_discard_read_request_count) == "function" then
		active_promises = active_promises + (tonumber(features.automatic_discard_read_request_count()) or 0)
	end

	state.samples.active_promises = active_promises
	state.samples.oldest_operation_age = oldest_operation_age
	state.samples.lua_memory_kb = tonumber(collectgarbage("count")) or 0
	state.samples.sample_count = (state.samples.sample_count or 0) + 1

	-- The opt-in setting exists to collect a baseline, so write it to the log.
	if state.samples.sample_count % LOG_EVERY_SAMPLES == 0 then
		log_summary(mod)
	end

	return true
end

Diagnostics.enabled = function()
	return state.enabled
end

Diagnostics.snapshot = function()
	local counters = {}
	local samples = {}

	for name, value in pairs(state.counters) do
		counters[name] = value
	end

	for name, value in pairs(state.samples) do
		samples[name] = value
	end

	return {
		enabled = state.enabled,
		counters = counters,
		samples = samples,
	}
end

Diagnostics.reset = function()
	state.enabled = false
	reset_storage()
end

return Diagnostics
