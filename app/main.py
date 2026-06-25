from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.api.v1 import api_router
from app.db.base import engine, Base
from app.middleware.logging import LoggingMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown
    await engine.dispose()

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="""
## API Documentation

Auto-generated Swagger UI. All routes in `app/api/v1/routes/` are registered automatically.

### Adding New Routes
1. Create `app/api/v1/routes/my_resource.py`
2. Define `router = APIRouter(prefix="/my-resource", tags=["My Resource"])`
3. Add your endpoints
4. **Done!** No registration needed.
        """,
        docs_url="/docs" if settings.DOCS_ENABLED else None,
        redoc_url="/redoc" if settings.DOCS_ENABLED else None,
        openapi_url="/openapi.json" if settings.DOCS_ENABLED else None,
        lifespan=lifespan
    )

    # CORS - supports micro-frontend origins
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Process-Time", "X-Total-Count"]
    )

    app.add_middleware(LoggingMiddleware)

    # Global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": str(exc) if settings.DEBUG else "Internal server error"}
        )

    app.include_router(api_router, prefix="/api/v1")
    return app

app = create_app()
