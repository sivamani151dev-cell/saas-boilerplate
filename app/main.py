from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from app.database import engine, Base
from app.routers import auth, organizations, memberships, projects, tasks, apikeys
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title = "Multi-tenant SaaS Boilerplate",
    description="A Production-ready multi-tenant SaaS boilerplate with organizations, roles and API keys",
    version = "1.0.0"
)

app.include_router(auth.router)
app.include_router(organizations.router)
app.include_router(memberships.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(apikeys.router)

@app.get("/")
def root():
    return RedirectResponse(url="/docs")