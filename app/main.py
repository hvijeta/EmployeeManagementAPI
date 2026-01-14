from fastapi import FastAPI
from app.routes import auth_router, employees_router
from app.models.database import init_db

app = FastAPI(
    title="Employee Management API",
    description="A REST API for managing employees with CRUD operations, authentication, filtering, and pagination",
    version="1.0.0"
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

# Include routers
app.include_router(auth_router)
app.include_router(employees_router)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Employee Management API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "authentication": "/api/auth/token",
            "employees": "/api/employees/"
        }
    }

