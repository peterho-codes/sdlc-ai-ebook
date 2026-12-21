-- Classify Markdown blockquotes into colour-coded callout cards for LaTeX, EPUB, and HTML.
--   > **Agent Bridge:** ...   -> bridge (teal)
--   > **Try this ...**        -> try (amber)
--   > **Snapshot (YYYY-MM):** -> snapshot (slate)
--   > any other quote         -> quote (navy)

local function classify_blockquote(blocks)
  if #blocks == 0 then
    return "quote"
  end
  local text = pandoc.utils.stringify(blocks[1])
  local trimmed = text:match("^%s*(.-)%s*$") or ""
  local lower = trimmed:lower()

  if lower:match("^agent bridge") then
    return "bridge"
  elseif lower:match("^try this") then
    return "try"
  elseif lower:match("^snapshot") then
    return "snapshot"
  else
    return "quote"
  end
end

local latex_envs = {
  bridge = "bridgebox",
  try = "trybox",
  snapshot = "snapshotbox",
  quote = "quotebox",
}

function BlockQuote(el)
  local kind = classify_blockquote(el.content)
  if FORMAT:match("latex") then
    local env = latex_envs[kind] or "quotebox"
    local result = pandoc.List({})
    result:insert(pandoc.RawBlock("latex", "\\begin{" .. env .. "}"))
    result:extend(el.content)
    result:insert(pandoc.RawBlock("latex", "\\end{" .. env .. "}"))
    return result
  elseif FORMAT:match("epub") or FORMAT:match("html") then
    return pandoc.Div(el.content, pandoc.Attr("", {"callout", "callout-" .. kind}))
  end
  return el
end

local function escape_latex_code(s)
  local BS = "\x01BS\x01"
  local AB = "\x01AB\x01"
  local escaped = s:gsub("\\", BS)
  escaped = escaped:gsub("{", "\\{")
  escaped = escaped:gsub("}", "\\}")
  escaped = escaped:gsub("%$", "\\$")
  escaped = escaped:gsub("&", "\\&")
  escaped = escaped:gsub("#", "\\#")
  escaped = escaped:gsub("%%", "\\%%")
  escaped = escaped:gsub("_", "\\_" .. AB)
  escaped = escaped:gsub("%^", "\\textasciicircum{}")
  escaped = escaped:gsub("~", "\\textasciitilde{}")
  escaped = escaped:gsub("/", "/" .. AB)
  escaped = escaped:gsub("%.", "." .. AB)
  escaped = escaped:gsub("%-", "-" .. AB)
  escaped = escaped:gsub(":", ":" .. AB)
  escaped = escaped:gsub(BS, "\\textbackslash{}")
  escaped = escaped:gsub(AB, "\\allowbreak{}")
  return escaped
end

function Code(el)
  if FORMAT:match("latex") and #el.text >= 18 then
    return pandoc.RawInline("latex", "\\texttt{" .. escape_latex_code(el.text) .. "}")
  end
  return el
end
