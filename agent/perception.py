"""
Perception layer.

Injects a small JS snippet into the page that finds every interactive
element (links, buttons, inputs, selects, textareas), assigns each one a
stable numeric ID (data-agent-id), and returns a compact structured
description of each element (tag, role, visible text, placeholder,
current value, bounding box). This is the classic "set-of-marks"
approach used by browser agents: the LLM reasons over element IDs
instead of raw CSS selectors, which is far more reliable.
"""

LABEL_SCRIPT = r"""
() => {
  const SELECTOR = [
    'a[href]', 'button', 'input:not([type=hidden])', 'select', 'textarea',
    '[role=button]', '[onclick]'
  ].join(',');

  document.querySelectorAll('[data-agent-id]').forEach(el => el.removeAttribute('data-agent-id'));

  const elements = Array.from(document.querySelectorAll(SELECTOR));
  const results = [];
  let idCounter = 1;

  for (const el of elements) {
    const rect = el.getBoundingClientRect();
    const visible = rect.width > 0 && rect.height > 0 &&
      getComputedStyle(el).visibility !== 'hidden' &&
      getComputedStyle(el).display !== 'none';
    if (!visible) continue;

    const id = idCounter++;
    el.setAttribute('data-agent-id', String(id));

    const tag = el.tagName.toLowerCase();
    let text = (el.getAttribute('aria-label') || el.innerText || el.value || el.getAttribute('placeholder') || '').trim();
    text = text.replace(/\s+/g, ' ').slice(0, 120);

    results.push({
      id,
      tag,
      type: el.getAttribute('type') || null,
      text,
      placeholder: el.getAttribute('placeholder') || null,
      value: (el.value !== undefined ? String(el.value) : null),
      href: el.getAttribute('href') || null,
      options: tag === 'select' ? Array.from(el.options).filter(o => o.value).map(o => ({value: o.value, label: o.text.trim()})) : null,
      box: {x: Math.round(rect.x), y: Math.round(rect.y), w: Math.round(rect.width), h: Math.round(rect.height)}
    });
  }
  return results;
}
"""

OVERLAY_SCRIPT = r"""
() => {
  document.querySelectorAll('.agent-mark-box').forEach(e => e.remove());
  const marked = document.querySelectorAll('[data-agent-id]');
  marked.forEach(el => {
    const rect = el.getBoundingClientRect();
    const box = document.createElement('div');
    box.className = 'agent-mark-box';
    box.style.cssText = `position:absolute;left:${rect.x + window.scrollX}px;top:${rect.y + window.scrollY}px;` +
      `width:${rect.width}px;height:${rect.height}px;border:2px solid #ff3366;` +
      `pointer-events:none;z-index:999999;box-sizing:border-box;`;
    const label = document.createElement('div');
    label.innerText = el.getAttribute('data-agent-id');
    label.style.cssText = 'position:absolute;top:-16px;left:-2px;background:#ff3366;color:white;' +
      'font:11px monospace;padding:1px 4px;border-radius:3px;';
    box.appendChild(label);
    document.body.appendChild(box);
  });
}
"""


def get_page_elements(page):
    """Return a list of dicts describing every visible interactive element."""
    return page.evaluate(LABEL_SCRIPT)


def draw_overlay(page):
    """Draw red numbered boxes over labeled elements (for screenshots/video)."""
    page.evaluate(OVERLAY_SCRIPT)


PAGE_TEXT_SCRIPT = r"""
() => {
  const main = document.querySelector('main') || document.body;
  const clone = main.cloneNode(true);
  clone.querySelectorAll('script, style, .agent-mark-box').forEach(el => el.remove());
  let text = (clone.innerText || '').trim();
  text = text.replace(/\n{3,}/g, '\n\n');
  return text.substring(0, 1500);
}
"""


def get_page_text(page):
    """Extract visible text content from the page for LLM context."""
    try:
        return page.evaluate(PAGE_TEXT_SCRIPT)
    except Exception:
        return ""


def elements_to_text(elements):
    """Render the element list as a compact text block for the LLM prompt."""
    lines = []
    for el in elements:
        desc = f"[{el['id']}] <{el['tag']}"
        if el.get("type"):
            desc += f" type={el['type']}"
        desc += ">"
        if el.get("text"):
            desc += f" text=\"{el['text']}\""
        if el.get("placeholder"):
            desc += f" placeholder=\"{el['placeholder']}\""
        if el.get("value"):
            desc += f" value=\"{el['value']}\""
        if el.get("href"):
            desc += f" href=\"{el['href']}\""
        if el.get("options"):
            opts = ", ".join(f"{o['value']}(\"{o['label']}\")" for o in el["options"])
            desc += f" options=[{opts}]"
        lines.append(desc)
    return "\n".join(lines)
