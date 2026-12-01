-- Normalize code block languages for syntax highlighting.
--
-- Code blocks that belong together are tagged for the code-sample tests
-- (see test_samples.py) with options after a "?", e.g. ```python?example=name.
-- Pandoc would treat the whole string as the language, so drop the options.
-- Also map capitalized or abbreviated language names to highlighter names.

local aliases = {
  py = "python",
  rr = "r",
}

function CodeBlock(block)
  if #block.classes == 0 then
    return nil
  end
  local lang = block.classes[1]:gsub("%?.*$", ""):lower()
  lang = aliases[lang] or lang
  block.classes[1] = lang
  return block
end
