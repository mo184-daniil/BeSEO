"""Заготовка для тестов BeSEO: сайт на FastAPI, robots.txt и карту отдаёт код."""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, PlainTextResponse, Response

app = FastAPI()
PAGES = {"/": "Главная", "/about": "О сервисе"}


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots() -> str:
    return "User-agent: *\nAllow: /\nSitemap: https://example.com/sitemap.xml\n"


@app.get("/sitemap.xml")
def sitemap() -> Response:
    urls = "".join(f"<url><loc>https://example.com{p}</loc></url>" for p in PAGES)
    return Response(f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
                    media_type="application/xml")


@app.get("/{path:path}", response_class=HTMLResponse)
def page(path: str) -> str:
    title = PAGES.get("/" + path, "Не найдено")
    return f"<html lang='ru'><head><title>{title}</title></head><body><h1>{title}</h1></body></html>"
