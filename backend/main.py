from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import create_tables
from backend.routes import auth, tickets, users
from backend.routes import admin as admin_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Crée les tables au démarrage si elles n'existent pas."""
    create_tables()
    yield


app = FastAPI(
    title="Système de Gestion de Tickets — INTER KAM",
    description="API REST sécurisée pour la gestion des tickets internes.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    # Réglage de dev : liste les origines autorisées explicitement
    # En production, remplacer par l'URL réelle du frontend
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(tickets.router)
app.include_router(users.router)
app.include_router(admin_router.router)


@app.get("/health", tags=["Santé"])
def health_check():
    """Vérifie que l'API est opérationnelle."""
    return {"status": "ok", "version": "1.0.0"}
