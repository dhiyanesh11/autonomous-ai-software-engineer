from fastapi import FastAPI

from api.chat import router

app = FastAPI(
    title="Autonomous AI Software Engineer"
)

app.include_router(router)