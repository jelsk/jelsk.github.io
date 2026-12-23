"""Check every published document and both card lists on mobile and desktop."""
import argparse
from urllib.parse import unquote, urlsplit

from validate_content import inventory


def inspect_page(page):
    return page.evaluate("""async () => {
      const errors = [];
      const content = document.querySelector('main');
      if (!content) return ['missing main'];
      if (!content.querySelector('h1')?.textContent.trim()) errors.push('missing title');

      const probe = document.createElement('div');
      probe.className = 'd-flex';
      document.body.appendChild(probe);
      const bootstrap = getComputedStyle(probe).display === 'flex';
      probe.remove();
      const required = ['jekyll-theme-chirpy.css', 'custom.css'];
      const missing = required.filter(name => !Array.from(document.styleSheets).some(
          sheet => sheet.href && new URL(sheet.href).pathname.endsWith('/' + name) && sheet.cssRules.length));
      if (!bootstrap) missing.push('Bootstrap');
      if (missing.length) return [...errors, 'missing required CSS: ' + missing.join(', ')];

      await document.fonts.ready;
      const images = Array.from(content.querySelectorAll('img'));
      for (const img of images) img.loading = 'eager';
      for (const img of images) {
        const path = img.getAttribute('src');
        try { await img.decode(); } catch { errors.push('image load: ' + path); continue; }
        if (!img.alt.trim()) errors.push('missing alt: ' + path);
        const rect = img.getBoundingClientRect();
        if (!rect.width || !rect.height || !img.checkVisibility({opacityProperty: true, visibilityProperty: true}))
          errors.push('invisible image ' + rect.width + 'x' + rect.height + ': ' + path);
        if (img.closest('figure') && !img.closest('a[href]')) errors.push('missing zoom link: ' + path);
      }
      if (document.documentElement.scrollWidth > innerWidth + 1) errors.push('page overflow');
      for (const t of content.querySelectorAll('.content table:not(.rouge-table)')) {
        if (!t.tHead || !t.closest('.table-wrapper')) errors.push('table markup');
      }
      for (const box of content.querySelectorAll('.table-wrapper, .scroll')) {
        if (box.scrollWidth > box.clientWidth + 1 && !['auto','scroll'].includes(getComputedStyle(box).overflowX))
          errors.push('clipped table or formula');
      }
      return errors;
    }""")


def check_layout(browser, base, docs):
    from playwright.sync_api import Error

    page = browser.new_page()
    page.set_default_timeout(12000)
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base + "/") else r.abort())
    failures = []
    lists = {"/projects/": "_projects", "/blog/": "_posts"}
    for width in (390, 1280):
        page.set_viewport_size({"width": width, "height": 840})
        for doc in docs:
            try:
                response = page.goto(base + doc.url, wait_until="load")
                if not response or not response.ok:
                    failures.append(f"{width}px {doc.url}: failed to load")
                    continue
                problems = inspect_page(page)
                if doc.url in lists:
                    links = page.locator("#post-list a.post-preview").evaluate_all(
                        "(nodes) => nodes.map(n => n.href)")
                    actual = sorted(unquote(urlsplit(link).path) for link in links)
                    expected = sorted(unquote(d.url) for d in docs if d.group == lists[doc.url])
                    if not actual or actual != expected:
                        problems.append(f"card links differ from sources: {actual} vs {expected}")
                for problem in problems:
                    failures.append(f"{width}px {doc.url}: {problem}")
            except Error as exc:
                failures.append(f"{width}px {doc.url}: {exc}")
        print(f"{width}px: checked {len(docs)} pages")
    page.close()
    return failures


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8012)
    parser.add_argument("--chrome", action="store_true", help="Use locally installed Chrome")
    args = parser.parse_args()
    docs, errors = inventory()
    if errors:
        raise SystemExit("\n".join(errors))
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome" if args.chrome else None)
        errors = check_layout(browser, f"http://127.0.0.1:{args.port}", [d for d in docs if d.published])
        browser.close()
    if errors:
        raise SystemExit("\n".join(errors))
