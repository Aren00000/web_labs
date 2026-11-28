import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import settings
from app.handlers.auth_handler import router as auth_router
from app.handlers.debug_handler import router as debug_router
from app.handlers.post_handler import router as post_router
from app.handlers.transfer_handler import router as transfer_router
from app.handlers.user_handler import router as user_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('lab8')


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info('Application started')
    yield
    logger.info('Shutting down')


app = FastAPI(
    title=settings.app_name,
    description='Nginx reverse proxy, HTTPS, CORS, защита от SQL-инъекций',
    version='1.0.0',
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
    allow_headers=['*'],
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
):
    logger.error(
        f'{exc.status_code} - {exc.detail} - {request.method} {request.url.path}'
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            'error': 'HTTP_ERROR',
            'detail': exc.detail,
            'status_code': exc.status_code,
            'timestamp': time.time(),
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    logger.warning(
        f'422 - Validation error - {request.method} {request.url.path}'
    )
    return JSONResponse(
        status_code=422,
        content={
            'error': 'VALIDATION_ERROR',
            'detail': exc.errors(),
            'status_code': 422,
            'timestamp': time.time(),
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.critical(f'500 - {str(exc)} - {request.method} {request.url.path}')
    return JSONResponse(
        status_code=500,
        content={
            'error': 'INTERNAL_SERVER_ERROR',
            'detail': 'Something went wrong on the server',
            'timestamp': time.time(),
        },
    )


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(post_router)
app.include_router(transfer_router)
app.include_router(debug_router)
