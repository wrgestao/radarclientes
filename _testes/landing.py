# Landing do Radar, em ambiente local interceptado (sem POSTs reais).
# SITE=../wrgestao.github.io AXE=caminho/axe.min.js python3 _testes/landing.py
import asyncio, mimetypes, os, pathlib, sys
from urllib.parse import urlsplit
from playwright.async_api import async_playwright
R = pathlib.Path(__file__).resolve().parent.parent
S = pathlib.Path(os.environ["SITE"]).resolve()
AXE = pathlib.Path(os.environ["AXE"]).read_text()
fail = []
expect_checkout = "https://comprar.wrgestao.com/"
def check(c, n):
    if not c: fail.append(n)
def local(path):
    f = R / path[len("/radarclientes/"):] if path.startswith("/radarclientes/") else S / path.lstrip("/")
    return f / "index.html" if f.is_dir() else f
async def main():
    async with async_playwright() as p:
        opts={"args":["--host-resolver-rules=MAP * ~NOTFOUND"]}
        if os.environ.get("CHROMIUM"): opts["executable_path"]=os.environ["CHROMIUM"]
        b=await p.chromium.launch(**opts)
        for w in (320,390,1440):
            c=await b.new_context(viewport={"width":w,"height":850}, bypass_csp=True)
            posts=[];errors=[]
            async def route(r):
                u=urlsplit(r.request.url)
                if r.request.method=="POST": posts.append(u.hostname)
                if r.request.method=="GET" and u.hostname=="wrgestao.com" and local(u.path).is_file():
                    return await r.fulfill(path=str(local(u.path)),content_type=mimetypes.guess_type(local(u.path).name)[0])
                await r.abort()
            await c.route("**/*",route)
            g=await c.new_page();g.on("pageerror",lambda e:errors.append(str(e)))
            await g.goto("https://wrgestao.com/radarclientes/")
            await g.wait_for_selector("#wr-consent")
            await g.evaluate(AXE)
            for phase in ("consent-pending","rejected"):
                check(await g.evaluate("document.documentElement.scrollWidth===document.documentElement.clientWidth"),f"{w}/{phase}: overflow")
                a=await g.evaluate("axe.run().then(r=>r.violations.map(v=>v.id))")
                check(not a,f"{w}/{phase}: axe {a}")
                if phase=="consent-pending": await g.click('#wr-consent button:has-text("Recusar")')
            await g.locator('a[href="#demo-interativa"]').click()
            check(await g.locator("#demo-interativa .demo-card").count()==3,f"{w}: demo cards")
            for summary in await g.locator("#demo-interativa summary").all():
                await summary.focus();await g.keyboard.press("Enter")
                check(await summary.evaluate("e=>e.parentElement.open"),f"{w}: keyboard demo")
                check(await g.evaluate("document.documentElement.scrollWidth===document.documentElement.clientWidth"),f"{w}: demo overflow")
                await g.keyboard.press("Enter")
            check(await g.locator("#preco-valor").inner_text()=="R$ 97,00",f"{w}: final price")
            checkout=await g.locator("#checkout-cta").get_attribute("href")
            links=await g.locator("a[href]").evaluate_all("e=>e.map(a=>a.getAttribute('href'))")
            check(checkout==expect_checkout,f"{w}: checkout validado")
            check(await g.locator("#checkout-cta").inner_text()=="Continuar para a compra",f"{w}: CTA")
            check("manualmente" in await g.locator("#checkout-status").inner_text(),f"{w}: emissão manual")
            check(await g.locator('meta[name="robots"][content*="noindex"]').count()==0,f"{w}: landing indexável")
            check(await g.locator('link[rel="canonical"]').get_attribute("href")=="https://wrgestao.com/radarclientes/",f"{w}: canonical")
            check(links.count(expect_checkout)==1,f"{w}: checkout único")
            check(not [h for h in links if "kiwify" in h and h!=expect_checkout],f"{w}: checkout bypass")
            check(not any("teste.html" in h or "#dor" in h for h in links),f"{w}: paused trial/legacy links")
            for target in ("/","/termos.html","/privacidade/","/radarclientes/como-usar.html","/radarclientes/Planilha_Modelo_RadarClientes.xlsx"):
                check(local(target).is_file(),f"{w}: link target {target}")
            check(not posts and not errors,f"{w}: network posts={posts}, js errors={errors}")
            await c.close()
        await b.close()
    print("\n".join(fail) if fail else "landing: PASS (320/390/1440, consentimento, demo por teclado, preço, CTA, axe)")
    sys.exit(bool(fail))
asyncio.run(main())
