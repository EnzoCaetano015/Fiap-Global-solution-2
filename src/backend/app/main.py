from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .core.config import FRONTEND_ORIGIN
from .core.database import init_db
from .modules.catalog.router import router as catalog_router
from .modules.recommendations.router import router as recommendations_router
from .modules.system.router import router as system_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title='Perto de Você', version='0.1.0', lifespan=lifespan,
              description='Catálogo acadêmico e orientação por correspondência textual entre três perfis públicos de assistência social. Consulte as fontes em /api/v1/catalog/metadata. Sem decisão de elegibilidade ou garantia de atendimento.')
app.add_middleware(CORSMiddleware,
                   allow_origins=[FRONTEND_ORIGIN],
                   allow_methods=['GET', 'POST'], allow_headers=['Content-Type'])


@app.exception_handler(RequestValidationError)
async def validation_error(_request, exc):
    # FastAPI normally echoes invalid input. Omit it to avoid reflecting sensitive text.
    errors = [{'loc': list(e['loc']), 'msg': e['msg'], 'type': e['type']} for e in exc.errors()]
    return JSONResponse(status_code=422, content={'detail': errors})


for router in (system_router, catalog_router, recommendations_router):
    app.include_router(router, prefix='/api/v1')
