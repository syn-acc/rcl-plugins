-- Aesthetics-only HUD, using the source typography and resource meters.
local WHITE, MUTED, DARK = "#E6EDFA", "#ABBACF", "#26303F"
local PEN = WHITE
local scoreboard

local function X(x) return (x + 1) * draw.width() / 2 end
local function Y(y) return (1 - y) * 540 end
local function text(x, y, h, s, side, colour, alpha)
  draw.text(X(x), Y(y) - h * 270, tostring(s), h * 540, colour or PEN, alpha or 1, side or "left")
end
local function rect(x1, y1, x2, y2, colour, alpha)
  draw.rect(X(x1), Y(y2), X(x2) - X(x1), Y(y1) - Y(y2), colour, alpha or 1)
end
local function cut(s, h, wide)
  if draw.text_width(s, h * 540) * 2 / draw.width() <= wide then return s end
  while #s > 0 and draw.text_width(s .. "...", h * 540) * 2 / draw.width() > wide do s = s:sub(1, -2) end
  return s .. "..."
end

local function two(n) return (string.format("%.2f", n):gsub("%.?0+$", "")) end
-- what is left fades to red
local function bar(x, y, w, h, left, r, g, b)
  left = math.max(0, math.min(1, left))
  local k = left * left * (3 - 2 * left)
  local function mix(a, c) return math.floor((c + (a - c) * k) * 255 + 0.5) end
  rect(x, y, x + w, y + h, DARK)
  if left > 0 then rect(x, y, x + w * left, y + h, string.format("#%02X%02X%02X", mix(r, .98), mix(g, .24), mix(b, .28))) end
end

local function display(me)
  local watched = game.watched() or me
  local base, value = -.923, -.86
  if game.shows("speed") then text(-.90, value, .049, watched.speed and math.floor(watched.speed) .. " m/s" or "- m/s") end
  local net = {}
  if game.shows("ping") then net[1] = math.floor(watched.ping or me.ping) .. " ms" end
  if game.shows("fps") then net[#net + 1] = game.fps() .. " fps" end
  text(-.90, base, .028, table.concat(net, "  /  "))
  local k = ({small=.75,normal=1,large=1.5,extra=2})[settings.get("meter_size", "normal")] or settings.get("size", 1)
  local w, y = .18 * k, base + .043 * k
  local at = .02 - w - .04
  if settings.get("meter_style", "modern") == "legacy" then
    draw.resource_gauges(settings.get("rubber_value", false), settings.get("brake_value", false))
  else
  if game.shows("rubber") then
    local left, most = watched.rubber and 1 - watched.rubber or 0, watched.rubber_max or 0
    bar(at, y, w, .008 * k, left, .28, .82, .52)
    text(at, base, .028 * k, "rubber")
    if settings.get("rubber_value", false) then text(at + w, y + .034 * k, .030 * k, two(left * most) .. " / " .. two(most), "right") end
  end
  at = at + w + .08
  if game.shows("brake") then
    bar(at, y, w, .008 * k, watched.brakes or 0, .42, .57, 1)
    text(at, base, .028 * k, "brake")
    if settings.get("brake_value", false) then text(at + w, y + .034 * k, .030 * k, two(watched.brakes or 0) .. " / 1", "right") end
  end
  end
  if game.shows("score") then
    text(.91, value, .049, me.score, "right")
    text(.91, base, .028, "score", "right")
  end
  if game.shows("fastest") then
    local f = game.fastest()
    if f then text(.55, -.693, .027, cut("fastest: " .. f.name .. "  " .. math.floor(f.speed) .. " m/s", .027, .40)) end
  end
  if game.shows("alive") then
    local friends, enemies, team = 0, 0, nil
    local all = game.players()
    for _, p in ipairs(all) do if p.id == watched.id then team = p.team end end
    for _, p in ipairs(all) do if p.alive then
      if p.team == team then friends = friends + 1 else enemies = enemies + 1 end
    end end
    text(.55, -.745, .027, "enemies: " .. enemies .. "  friends: " .. friends)
  end
end

local function corner()
  if game.shows("time") then
    local c = game.clock()
    local s = game.shows("time_24") and string.format("%02d:%02d", c.hour, c.minute)
      or string.format("%d:%02d %s", (c.hour + 11) % 12 + 1, c.minute, c.hour >= 12 and "pm" or "am")
    text(.93, .93, .030, s, "right")
  end
  if settings.get("hint", true) then text(.93, .875, .030, "esc / menu", "right") end
end

function on_load()
  for key,default in pairs({rubber_value=false,brake_value=false,meter_style="modern",meter_size="normal",hint=true}) do settings.set(key,settings.get(key,default)) end
  on_settings()
end
function on_settings()
  draw.replace("hud", true)
  draw.replace("scores", true)
  draw.replace("explosions", true)
end
function on_frame_hud()
  PEN = WHITE
  if game.scores() then scoreboard() return end
  if draw.ink() then PEN = "#1C2430" end
  local me = game.me()
  if not me then return end
  if game.shows("hud") then display(me) corner() end
end
-- outside a game the menus stand on a calm dark ground; over a game the client darkens the picture itself
function on_frame_menu()
  if not game.time() then draw.rect(0, 0, draw.width(), 1080, "#070808") end
end

function on_menu(page)
  menu.heading("retrocycles aesthetics")
end

function on_death()
  if menu.preset("sound")=="" then sound.play("sound/hitmarker.wav",1) end
end
