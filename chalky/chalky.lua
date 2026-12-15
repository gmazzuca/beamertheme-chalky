-- chalky.lua -- support code for beamerthemeChalky
-- Copyright (c) 2026 Guido Mazzuca. MIT License, see LICENSE.
--
-- 1. Finds the bundled fonts and images, wherever the theme is installed.
-- 2. Roughens math rules:
-- LuaTeX mlist_to_hlist hook to give math rules (\frac, \sqrt, \overline, etc.)
-- an organic hand-drawn chalk contour while preserving exact TeX box metrics.

local chalky = { home = "" }
local active = false

local HLIST = node.id("hlist")
local VLIST = node.id("vlist")
local RULE = node.id("rule")
local SP_PER_BP = 65781.76
local PT = 65536

-- Folder (with trailing slash) holding `name`, or nil. Looks in the folder the
-- user asked for, then next to the theme, then in the texmf trees.
function chalky.find_dir(name, subdir, userdir)
  if userdir ~= "" then
    if userdir:sub(-1) ~= "/" then userdir = userdir .. "/" end
    return lfs.isfile(userdir .. name) and userdir or nil
  end
  for _, dir in ipairs { chalky.home .. subdir .. "/", chalky.home } do
    if lfs.isfile(dir .. name) then return dir end
  end
  for _, format in ipairs { "opentype fonts", "truetype fonts", "tex" } do
    local path = kpse.find_file(name, format)
    if path then return (path:gsub("\\", "/"):match("^(.*/)")) or "./" end
  end
end

function chalky.print_dir(name, subdir, userdir)
  -- catcode table -2: every character is literal, so ~ _ # % in paths are safe
  tex.sprint(-2, chalky.find_dir(name, subdir, userdir) or "")
end

-- Fallback font for title letters that CHAWP does not have
function chalky.add_title_fallback(path)
  local caps = {}
  for c = 0x100, 0x17F do
    local lower = utf8.char(c)
    local upper = unicode.utf8.upper(lower)
    if upper ~= lower then caps[lower] = upper end
  end
  fonts.handlers.otf.addfeature {
    name = "chalkycaps", type = "substitution", data = caps,
  }
  luaotfload.add_fallback("chalkytitle", { "[" .. path .. "]:mode=node;+chalkycaps;" })
end

local function hash_val(seed, idx)
  local x = math.sin(seed * 12.9898 + idx * 78.233) * 43758.5453
  return (x - math.floor(x)) * 2.0 - 1.0 -- in [-1, 1]
end

local function make_chalk_rule_hlist(w_sp, h_sp, d_sp)
  -- Seed from the size, so a rule looks the same on every overlay of a frame
  local seed = (w_sp + 31 * (h_sp + d_sp)) % 10007

  local w_bp = w_sp / SP_PER_BP
  local h_bp = h_sp / SP_PER_BP
  local d_bp = d_sp / SP_PER_BP
  local thickness = h_bp + d_bp
  local y_mid = (h_bp - d_bp) * 0.5

  -- Subdivide roughly every 5-6 bp, clamped to [5, 16] segments
  local n_seg = math.floor(w_bp / 5.5 + 0.5)
  if n_seg < 5 then n_seg = 5 end
  if n_seg > 16 then n_seg = 16 end

  local top_pts = {}
  local bot_pts = {}

  for i = 0, n_seg do
    local t = i / n_seg
    local x = w_bp * t
    -- Pin endpoints (sin(pi*t) == 0 at ends) so \sqrt joins radical glyph cleanly
    local env = math.sin(math.pi * t)
    local wave = 0.22 * env * hash_val(seed, i * 2 + 1)
    local thick_var = 1.0 + 0.16 * env * hash_val(seed, i * 2 + 2)
    -- Gentle chalk pressure taper near ends (at most 8% at very edge)
    local end_taper = 1.0 - 0.08 * (1.0 - env)
    local half_t = 0.5 * thickness * thick_var * end_taper

    local yc = y_mid + wave
    top_pts[i + 1] = string.format("%.3f %.3f", x, yc + half_t)
    bot_pts[i + 1] = string.format("%.3f %.3f", x, yc - half_t)
  end

  local ops = {}
  ops[1] = top_pts[1] .. " m"
  for i = 2, #top_pts do
    ops[#ops + 1] = top_pts[i] .. " l"
  end
  for i = #bot_pts, 1, -1 do
    ops[#ops + 1] = bot_pts[i] .. " l"
  end
  ops[#ops + 1] = "h f"

  local lit = node.new("whatsit", "pdf_literal")
  lit.mode = 0
  lit.data = table.concat(ops, " ")

  local box = node.new(HLIST)
  box.width = w_sp
  box.height = h_sp
  box.depth = d_sp
  box.head = lit
  return box
end

local function process_list(head)
  local cur = head
  while cur do
    local nxt = cur.next
    local id = cur.id
    if id == HLIST or id == VLIST then
      if cur.head then
        cur.head = process_list(cur.head)
      end
    elseif id == RULE then
      local w = cur.width
      local h = cur.height
      local d = cur.depth
      -- Only chalkify horizontal math rules (not running dimensions < 0 or vertical bars)
      if w and h and d and w > 4 * PT and h >= 0 and d >= 0 then
        local total_ht = h + d
        if total_ht >= 0.18 * PT and total_ht <= 2.4 * PT then
          local rep = make_chalk_rule_hlist(w, h, d)
          head = node.insert_before(head, cur, rep)
          head = node.remove(head, cur)
          node.free(cur)
        end
      end
    end
    cur = nxt
  end
  return head
end

local function mlist_callback(head, display_type, need_penalties)
  local res = node.mlist_to_hlist(head, display_type, need_penalties)
  if active and res then
    res = process_list(res)
  end
  return res
end

function chalky.enable_chalk_rules()
  if not active then
    active = true
    if luatexbase and luatexbase.add_to_callback then
      luatexbase.add_to_callback("mlist_to_hlist", mlist_callback, "chalky.math_rules")
    end
  end
end

function chalky.disable_chalk_rules()
  active = false
end

return chalky
