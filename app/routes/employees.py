from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
from app.models.database import get_db
from app.services.employee_service import EmployeeService
from app.auth.security import get_current_user
from datetime import date

router = APIRouter(prefix="/api/employees", tags=["Employees"])


class EmployeeCreate(BaseModel):
    name: str
    email: EmailStr
    department: Optional[str] = None
    role: Optional[str] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Name cannot be empty")
        return v.strip()


class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    role: Optional[str] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v):
        if v is not None and (not v or not v.strip()):
            raise ValueError("Name cannot be empty")
        return v.strip() if v else v


class EmployeeResponse(BaseModel):
    id: int
    name: str
    email: str
    department: Optional[str]
    role: Optional[str]
    date_joined: date

    class Config:
        from_attributes = True


class EmployeeListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    employees: list[EmployeeResponse]


@router.post("/", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
async def create_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new employee"""
    try:
        new_employee = EmployeeService.create_employee(
            db=db,
            name=employee.name,
            email=employee.email,
            department=employee.department,
            role=employee.role
        )
        return new_employee
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=EmployeeListResponse, status_code=status.HTTP_200_OK)
async def list_employees(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Number of items per page"),
    department: Optional[str] = Query(None, description="Filter by department"),
    role: Optional[str] = Query(None, description="Filter by role"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List all employees with pagination and filtering"""
    skip = (page - 1) * page_size
    result = EmployeeService.list_employees(
        db=db,
        skip=skip,
        limit=page_size,
        department=department,
        role=role
    )
    return result


@router.get("/{employee_id}/", response_model=EmployeeResponse, status_code=status.HTTP_200_OK)
async def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Retrieve a single employee by ID"""
    employee = EmployeeService.get_employee(db=db, employee_id=employee_id)
    return employee


@router.put("/{employee_id}/", response_model=EmployeeResponse, status_code=status.HTTP_200_OK)
async def update_employee(
    employee_id: int,
    employee: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update an employee"""
    updated_employee = EmployeeService.update_employee(
        db=db,
        employee_id=employee_id,
        name=employee.name,
        email=employee.email,
        department=employee.department,
        role=employee.role
    )
    return updated_employee


@router.delete("/{employee_id}/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Delete an employee"""
    EmployeeService.delete_employee(db=db, employee_id=employee_id)
    return None

