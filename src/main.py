from fastapi import FastAPI

from src.db.main import init_db
from src.widget.routes import widget_router

version = "v1"

description = """
Widget simulation related task for coaisupport

"""

version_prefix = f"/api/{version}"

app = FastAPI(title="Widget", description=description, version=version)


@app.on_event("startup")
async def on_startup():
    await init_db()


app.include_router(widget_router, prefix=version_prefix)
