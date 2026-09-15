from fastapi import FastAPI

app = FastAPI(
    title="Guidely API",
    description="Internal knowledge assistant API",
    version="1.0.0",
)


@app.get("/")
def root():
    return {"message": "Welcome to Guidely API"}


@app.get("/health")
def health():
    return {"status": "healthy"}