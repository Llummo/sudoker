from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.auth_router import router as auth_router
from api.puzzle_router import router as puzzle_router
from api.ranking_router import router as ranking_router

load_dotenv()

app = FastAPI(title="Sudoker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://localhost:4173",  # vite preview (production build)
        "http://127.0.0.1:4173",
        "https://jozzze25.github.io",  # frontend on GitHub Pages
    ],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(puzzle_router)
app.include_router(ranking_router)
