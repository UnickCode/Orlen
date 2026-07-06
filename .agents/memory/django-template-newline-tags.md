---
name: Django template tags cannot span newlines
description: A {{ var|filter }} variable tag broken across a line by an editor/formatter renders as literal text instead of raising an error.
---

Django's variable tag tokenizer (`{{ ... }}`) does not match across a `\n` by default. If auto-wrapping (long line formatting, prettier, manual line breaks) splits a `{{ expr }}` tag so the closing `}}` lands on the next line, Django does NOT raise a template error — it silently treats the whole thing as literal text, so users see raw `{{ ... }}` in the rendered page.

**Why:** Found when a `pluralize` filter usage (`{{ n|length }} track{{ n|length|pluralize }} in your library`) got wrapped across two lines by an editor. The count number rendered fine (it was on one line) but the adjacent pluralize tag showed up as literal `{{ n|length|pluralize }}` text in the UI, with no server error/warning to flag it.

**How to apply:** When a rendered Django page shows literal `{{ ... }}` or `{% ... %}` text, check whether the tag got split across a newline in the template source before looking for logic bugs. Keep `{{ }}` and `{% %}` tags on a single line, especially after auto-formatting or long-line wrapping tools touch `.html` template files.
