from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel
import secrets

app = FastAPI()

url_database = {}


class URLItem(BaseModel):
    url: str


@app.get("/", response_class=HTMLResponse)
async def read_root():
    return """
    <html>
        <head>
            <title>Сервис сокращения ссылок</title>
            <style>
                body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
                form { display: flex; flex-direction: column; gap: 10px; max-width: 500px; }
                input, button { padding: 10px; font-size: 16px; }
                .result { margin-top: 20px; padding: 10px; background: #f0f0f0; }
            </style>
        </head>
        <body>
            <h1>Сервис сокращения ссылок</h1>
            <form id="urlForm">
                <input type="url" id="urlInput" placeholder="Введите URL для сокращения" required>
                <button type="submit">Сократить</button>
            </form>
            <div id="result" class="result"></div>
            <script>
                document.getElementById('urlForm').addEventListener('submit', async (e) => {
                    e.preventDefault();
                    const url = document.getElementById('urlInput').value;
                    const response = await fetch('/shorten', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ url: url })
                    });
                    const data = await response.json();
                    document.getElementById('result').innerHTML = `
                        <p>Ваша короткая ссылка: <a href="${data.short_url}">${data.short_url}</a></p>
                        <p>Оригинальный URL: ${data.original_url}</p>
                    `;
                });
            </script>
        </body>
    </html>
    """


@app.post("/shorten")
async def create_short_url(item: URLItem):
    """Создание короткой ссылки (JSON API)"""
    if not item.url.startswith(('http://', 'https://')):
        raise HTTPException(status_code=400, detail="URL должен начинаться с http:// или https://")

    short_id = secrets.token_urlsafe(6)
    url_database[short_id] = item.url

    return JSONResponse({
        "short_url": f"http://127.0.0.1:8000/{short_id}",
        "original_url": item.url
    }, status_code=201)


@app.get("/{short_id}")
async def redirect_to_original(short_id: str):
    """Перенаправление по короткой ссылке"""
    if short_id not in url_database:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")

    return RedirectResponse(url=url_database[short_id], status_code=307)