"""Check the local preview on desktop and mobile, including image loading."""
import argparse
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument('--port', type=int, default=8012)
parser.add_argument('--chrome', action='store_true', help='Use locally installed Chrome')
args = parser.parse_args()
base = f'http://127.0.0.1:{args.port}'
with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome' if args.chrome else None)
    page = browser.new_page()
    page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(base+'/') else r.abort())
    urls = set()
    for section in ('projects','blog'):
        page.goto(f'{base}/{section}/')
        links = page.locator('#post-list a.post-preview').evaluate_all('(nodes)=>nodes.map(n=>n.href)')
        if not links:
            raise SystemExit('Empty list: '+section)
        urls.update(links)
    for width in (390,1280):
        page.set_viewport_size({'width':width,'height':840})
        for url in sorted(urls):
            response = page.goto(url, wait_until='domcontentloaded')
            if not response or not response.ok:
                raise SystemExit('Failed to load '+url)
            problems = page.evaluate("""async () => {
              const errors = [];
              if (document.documentElement.scrollWidth > innerWidth+1) errors.push('overflow');
              if (!document.querySelector('main h1')) errors.push('missing title');
              for (const img of document.querySelectorAll('article .content img')) {
                img.loading = 'eager';
                try { await img.decode(); } catch { errors.push(img.src); }
                if (!img.alt) errors.push('missing alt');
              }
              for (const t of document.querySelectorAll('article .content table:not(.rouge-table)')) {
                if (!t.tHead || !t.closest('.table-wrapper')) errors.push('table markup');
              }
              return errors;
            }""")
            if problems:
                raise SystemExit(f'{width} {url} {problems}')
        print(f'{width}px: {len(urls)} articles')
    browser.close()
