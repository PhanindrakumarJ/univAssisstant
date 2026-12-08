from fastapi import FastAPI

app = FastAPI(
    title="univAssisstant API",
    description="University Master's Admission Assistant",
    version="1.0.0"
)

@app.get("/")
def root():
    return {
        "message": "University Assistant API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }