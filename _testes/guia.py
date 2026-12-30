# Guia do Radar em ambiente isolado (externos bloqueados).
# Uso: SITE=../wrgestao.github.io AXE=caminho/axe.min.js python3 _testes/guia.py
import asyncio, mimetypes, os, pathlib, sys
from urllib.parse import urlsplit
from playwright.async_api import async_playwright
R = pathlib.Path(__file__).resolve().parent.parent; S = pathlib.Path(os.environ['SITE']).resolve()
AXE = pathlib.Path(os.environ['AXE']).read_text(); falhas = []
def ok(c, n):
    if not c: falhas.append(n)
def local(path):
    f = R / path[len('/radarclientes/'):] if path.startswith('/radarclientes/') else S / path.lstrip('/')
    return f / 'index.html' if f.is_dir() else f
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--host-resolver-rules=MAP * ~NOTFOUND'])
        for w in (320, 390, 1440):
            c = await b.new_context(viewport={'width': w, 'height': 700}, bypass_csp=True); post = []
            async def rota(r):
                u = urlsplit(r.request.url)
                if r.request.method == 'POST': post.append(u.hostname)
                if u.hostname == 'wrgestao.com' and local(u.path).is_file():
                    return await r.fulfill(path=str(local(u.path)), content_type=mimetypes.guess_type(local(u.path).name)[0])
                await r.abort()
            await c.route('**/*', rota); g = await c.new_page(); erros = []; g.on('pageerror', lambda e: erros.append(str(e)))
            await g.goto('https://wrgestao.com/radarclientes/como-usar.html'); await g.wait_for_selector('#wr-consent')
            over = lambda: g.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth')
            await g.evaluate(AXE)
            for fase in ('com aviso', 'sem aviso'):
                ok(await over() == 0, f'{w} {fase}: rolagem lateral')
                v = await g.evaluate("axe.run().then(r=>r.violations.map(v=>v.id))"); ok(not v, f'{w} {fase}: axe {v}')
                if fase == 'com aviso': await g.click('#wr-consent button:has-text("Recusar")')
            await g.evaluate('scrollTo(0,0); document.activeElement.blur()')
            total = await g.evaluate("[...document.querySelectorAll('a[href],button')].filter(e=>e.getClientRects().length).map((e,i)=>e.dataset.k=i).length")
            vistos, sem = set(), []
            for _ in range(total * 2):
                await g.keyboard.press('Tab')
                k, foco = await g.evaluate("[document.activeElement.dataset.k??null, getComputedStyle(document.activeElement).outlineStyle!=='none']")
                if k is not None:
                    vistos.add(k)
                    if not foco: sem.append(k)
            ok(len(vistos) == total and not sem, f'{w}: teclado {len(vistos)}/{total}, sem foco {sem}')
            hrefs = await g.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
            ok(not [h for h in hrefs if 'kiwify' in h or 'teste.html' in h], f'{w}: checkout ou diagnóstico')
            for h in ('Planilha_Modelo_RadarClientes.xlsx', 'Planilha_Modelo_RadarClientes.csv'):
                ok(h in hrefs and (R / h).stat().st_size > 0, f'{w}: manual {h}')
            ok(any(h.startswith('mailto:contato@wrgestao.com') for h in hrefs) and any(h.startswith('https://wa.me/5519981292312') for h in hrefs), f'{w}: suporte')
            for h in ('/privacidade/', '/rotina/', '/'):
                ok(h in hrefs and local(h).is_file(), f'{w}: link {h}')
            async with g.expect_download() as d:
                await g.click('text=Modelo em CSV')
            ok((await d.value).suggested_filename.endswith('.csv'), f'{w}: download')
            ok(await g.locator('meta[name=robots][content*=noindex]').count() == 1, f'{w}: noindex')
            ok(not post and not erros, f'{w}: post {post} erros {erros}')
            await g.screenshot(path=f'/tmp/e3/guia-{w}.png'); await c.close()
        await b.close()
    print('\n'.join(falhas) if falhas else 'guia: PASS (320/390/1440)'); sys.exit(bool(falhas))
asyncio.run(main())
