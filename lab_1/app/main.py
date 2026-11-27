from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()


@app.get('/')
async def root(request: Request):
    return {
        'message': 'Hello, World!',
        'method': request.method,
        'path': request.url.path,
        'headers': dict(request.headers),
        'client_host': request.client.host,
    }


@app.get('/health')
async def healthcheck():
    return JSONResponse(content={'status': 'ok'}, status_code=200)
