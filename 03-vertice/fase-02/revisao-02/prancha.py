"""Empacota e testa o comparador sem incluir a referência. As pranchas só usam renders."""

from pathlib import Path
from base64 import b64encode
from playwright.sync_api import sync_playwright
import os, re

here = Path(__file__).resolve().parent
old = here.parent / "revisao-01" / "Comparar_v03_1.html"
if not old.exists():
    old = here.parent / "revisao" / "Comparar_v03_1.html"
oldsrc = re.search(
    r'<img src="(data:image/jpeg;base64,[^"]+)" alt="Render de frente"', old.read_text()
)[1]
html = (here / "comparador.tpl").read_text().replace("@@OLD@@", oldsrc)
for slot, file in [("FRONT", "Frente.jpg"), ("SIDE", "Tres_quartos.jpg"), ("BODY", "Corpo.jpg")]:
    html = html.replace(
        "@@" + slot + "@@",
        "data:image/jpeg;base64," + b64encode((here / file).read_bytes()).decode(),
    )
assert html.count("data:image/jpeg;base64,") == 4
(here / "Comparar_v03_2.html").write_text(html)
with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=os.getenv("CHROME", "/usr/bin/chromium"), args=["--no-sandbox"]
    )
    page = browser.new_page(viewport={"width": 1160, "height": 1140}, device_scale_factor=1.75)
    page.set_content(html)

    def ready():
        page.evaluate("async()=>await Promise.all(Array.from(document.images).map(i=>i.decode()))")
        assert page.evaluate("Array.from(document.images).every(i=>i.naturalWidth>=680)")

    def save(n):
        ready()
        page.locator("section").screenshot(type="jpeg", quality=96, path=str(here / n))

    save("Vertice_v03_2.jpg")
    page.locator("#body").click()
    assert page.locator("#detail").is_disabled()
    save("Encaixe.jpg")
    page.locator("#before").click()
    save("Antes_depois.jpg")
    page.locator("#detail").click()
    assert page.locator("article.close").count() == 1
    page.locator("#detail").click()
    page.locator("#side").click()
    ready()
    page.set_viewport_size({"width": 390, "height": 860})
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.locator("#detail").click()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    if os.getenv("RETRATO"):
        page.locator("#pick").set_input_files(os.environ["RETRATO"])
        page.locator('#left[data-kind="ref"]').wait_for(timeout=6000)
        ready()
        page.locator("#before").click()
        page.locator("#ref").click()
        assert page.locator('#left[data-kind="ref"]').count() == 1
        page.set_viewport_size({"width": 1160, "height": 1140})
        page.locator("#detail").click()
        ready()
        if os.getenv("CHECK") == "1":
            print(
                b64encode(
                    page.locator("section").screenshot(type="jpeg", quality=86, scale="css")
                ).decode()
            )
    browser.close()
