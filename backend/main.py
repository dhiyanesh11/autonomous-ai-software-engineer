from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.chat import router

app = FastAPI(
    title="Autonomous AI Software Engineer"
)

# Enable CORS for frontend dashboard communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.get("/")
def read_root():
    return {"status": "online", "message": "Autonomous AI Software Engineer API server is running."}


@app.get("/health")
def health_check():
    return {"status": "healthy"}