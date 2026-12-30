-- Rubric, grade and schedule tables are raw HTML; turn them into real Word tables. Other raw HTML is dropped.
local function raw(b)
  if b.format:match("html") and b.text:match("<table") then
    local t = b.text:gsub("<style.-</style>", "")
    local out = pandoc.List()
    pandoc.read(t, "html"):walk({ Table = function(x) out:insert(x) end })
    return out
  end
  if b.format:match("html") then return {} end
end
-- Give columns with long text more room than columns of numbers.
local function widths(t)
  local n, max = #t.colspecs, {}
  for i = 1, n do max[i] = 6 end
  local function row(r)
    for i, c in ipairs(r.cells) do
      if c.col_span == 1 then max[i] = math.max(max[i] or 0, #pandoc.utils.stringify(c.contents)) end
    end
  end
  for _, r in ipairs(t.head.rows) do row(r) end
  for _, b in ipairs(t.bodies) do for _, r in ipairs(b.body) do row(r) end end
  local sum, long = 0, false
  local floor = n > 5 and 70 or 22 -- six-column rubrics: keep every heading on one line
  for i = 1, n do
    if max[i] > 40 then long = true end
    max[i] = math.min(math.max(max[i], floor), (n > 5 and i == 1) and 95 or 80); sum = sum + max[i]
  end
  if not long then return end
  for i = 1, n do t.colspecs[i] = { t.colspecs[i][1], max[i] / sum } end
  return t
end
return {
  { RawBlock = raw, RawInline = function(r) if r.format:match("html") then return {} end end },
  { Table = widths },
}
