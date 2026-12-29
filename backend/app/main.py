from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router

app = FastAPI(
    title="AI Policy Copilot",
    description="AI-powered employee policy assistant",
    version="0.1.0",
)

# Allow requests from the local Next.js frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes.
app.include_router(router)


@app.get("/")
def root():
    return {"message": "AI Policy Copilot API is running"}


@app.get("/health")
def health_check():
    return {"status": "Healthy"}
