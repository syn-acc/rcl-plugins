-- Source: retrocycles src/tron/gLightHUD.cpp, sg_LightScoreboard.
-- Score and roster come directly from the host's authoritative score table.
-- Kills/deaths are deliberately absent: a late join has no complete death history,
-- and scores can include rewards and penalties unrelated to kills.
local previous_board
local function same_rows(a, b)
  if #a ~= #b then return false end
  for i, row in ipairs(a) do
    for key, value in pairs(row) do if b[i][key] ~= value then return false end end
  end
  return true
end
scoreboard = function()
  local board = game.scoreboard()
  -- Compare every supplied value, without a lossy hash or a timer. Scores,
  -- names, ping and membership changes invalidate the cached drawing at once.
  if previous_board and same_rows(board.players, previous_board.players)
      and same_rows(board.teams, previous_board.teams) and draw.recall("aesthetics-scoreboard") then return end
  previous_board = board
  local players, teams = {}, {}
  for i, p in ipairs(board.players) do players[i] = p end
  for i, t in ipairs(board.teams) do teams[i] = t end
  local total, me, by_id = #players, nil, {}
  for i, p in ipairs(players) do p.order = i if p.own then me = p end end
  for i, t in ipairs(teams) do t.order = i by_id[t.id] = t end
  local function ranked(a, b)
    if a.score == b.score then return a.order < b.order end
    return a.score > b.score
  end
  table.sort(players, ranked)
  table.sort(teams, ranked)
  if #players > 20 then
    local include = me ~= nil
    for i = 1, 20 do if players[i] == me then include = false end end
    for i = #players, 21, -1 do players[i] = nil end
    if include then players[20] = me end
  end

  local a = math.min(1440 / draw.width(), 1)
  local l, r, first, top = -.84 * a, .86 * a, .46, .76
  local row_height = math.min(.064, 1.08 / math.max(1, #players))
  local team_height = math.min(.078, 1.08 / math.max(1, #teams))
  local bottom = first - math.max(row_height * #players, team_height * #teams) - .10
  local function cell(x, y, h, s, wide, colour, side)
    text(x, y, h, cut(tostring(s), h, wide or 2), side, colour or "#EBF2FA")
  end
  rect(l - .05 * a, bottom - .02, r + .04 * a, top + .07, "#030508", .90)
  cell(l, top, .060, "scoreboard")
  cell(l, top - .067, .027, "this match", 1.5 * a, MUTED)
  if #teams > 0 then
    cell(l, .55, .028, "teams", .25 * a, MUTED)
    cell(-.48 * a, .55, .028, "score", .10 * a, MUTED)
    rect(-.385 * a, bottom + .10, -.384 * a, .58, "#54667D", .25)
    local y, h = first, math.min(.035, team_height * .65)
    for _, t in ipairs(teams) do
      rect(l - .012 * a, y - .012, l - .006 * a, y + .012, t.colour)
      cell(l, y, h, t.name, .32 * a, t.colour)
      cell(-.415 * a, y, h, t.score, .13 * a, t.colour, "right")
      y = y - team_height
    end
  end

  -- Reclaim the removed K/D columns for rider/team names. Keep the source's
  -- score, ping and state positions, markers, typography and vertical rhythm.
  local cols = #teams > 0 and {-.33, .10, .49, .62, .75} or {-.84, -.18, .34, .51, .69}
  for i, label in ipairs({"rider", "team", "score", "ping", "state"}) do
    cell(cols[i] * a, .55, .028, label, 1, MUTED)
  end
  local y, rider_left = first, cols[1] * a
  for _, p in ipairs(players) do
    if p.own then rect(rider_left - .025 * a, y - .030, rider_left - .020 * a, y + .030, "#82ADCC") end
    local team = by_id[p.team_id]
    local colour = team and team.colour or p.colour
    rect(rider_left - .012 * a, y - .010, rider_left - .006 * a, y + .010, colour)
    cell(rider_left, y, .037, p.name, (cols[2] - cols[1] - .04) * a, colour)
    cell(cols[2] * a, y, .030, team and team.name or "-", (cols[3] - cols[2] - .04) * a, team and colour)
    cell(cols[3] * a, y, .037, p.score, (cols[4] - cols[3] - .02) * a)
    cell(cols[4] * a, y, .032, p.ping, .11 * a, MUTED)
    cell(cols[5] * a, y, .029, not p.active and "away" or p.alive and "riding" or "out", .11 * a, MUTED)
    y = y - row_height
  end
  cell(l, bottom + .04, .026, total .. " riders  /  ping in ms", 1.5 * a, MUTED)
  draw.remember("aesthetics-scoreboard")
end
