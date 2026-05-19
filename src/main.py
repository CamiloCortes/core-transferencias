from dotenv import load_dotenv
load_dotenv()

import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.config.database import init_db_pool, close_db_pool
from src.routers import transfers as transfers_router
from src.middlewares.trace_middleware import trace_middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db_pool()
    yield
    await close_db_pool()


app = FastAPI(
    lifespan=lifespan,
    title="Core Transferencias API",
    version="1.0.0"
)

app.middleware("http")(trace_middleware)
app.include_router(transfers_router.router, prefix="/core3", tags=["Transfers"])

@app.get("/")
def read_root():
    return {"service": "core-transferencias", "status": "ok"}