"""
Auto-registration router.
Drop any file into app/api/v1/routes/ that exposes a `router` (APIRouter).
It gets picked up automatically - no imports needed.
"""
import importlib
import pkgutil
from pathlib import Path
from fastapi import APIRouter

api_router = APIRouter()

def _auto_register_routes() -> None:
    routes_package = "app.api.v1.routes"
    routes_path = Path(__file__).parent / "routes"

    for module_info in pkgutil.iter_modules([str(routes_path)]):
        module = importlib.import_module(f"{routes_package}.{module_info.name}")
        router = getattr(module, "router", None)
        if router is not None:
            prefix = getattr(router, "prefix", None) or f"/{module_info.name}"
            tags = getattr(router, "tags", None) or [module_info.name.replace("_", " ").title()]
            api_router.include_router(router, prefix=prefix, tags=tags)

_auto_register_routes()
