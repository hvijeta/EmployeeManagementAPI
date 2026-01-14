from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List, Optional
from datetime import date
from app.models.employee import Employee
from fastapi import HTTPException, status


class EmployeeService:
    @staticmethod
    def create_employee(db: Session, name: str, email: str, department: Optional[str] = None, role: Optional[str] = None):
        """Create a new employee"""
        # Check if email already exists
        existing_employee = db.query(Employee).filter(Employee.email == email).first()
        if existing_employee:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )
        
        employee = Employee(
            name=name,
            email=email,
            department=department,
            role=role,
            date_joined=date.today()
        )
        
        try:
            db.add(employee)
            db.commit()
            db.refresh(employee)
            return employee
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )

    @staticmethod
    def get_employee(db: Session, employee_id: int):
        """Get a single employee by ID"""
        employee = db.query(Employee).filter(Employee.id == employee_id).first()
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with id {employee_id} not found"
            )
        return employee

    @staticmethod
    def list_employees(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        department: Optional[str] = None,
        role: Optional[str] = None
    ):
        """List employees with pagination and filtering"""
        query = db.query(Employee)
        
        if department:
            query = query.filter(Employee.department == department)
        if role:
            query = query.filter(Employee.role == role)
        
        total = query.count()
        employees = query.offset(skip).limit(limit).all()
        
        return {
            "total": total,
            "page": (skip // limit) + 1,
            "page_size": limit,
            "employees": employees
        }

    @staticmethod
    def update_employee(
        db: Session,
        employee_id: int,
        name: Optional[str] = None,
        email: Optional[str] = None,
        department: Optional[str] = None,
        role: Optional[str] = None
    ):
        """Update an employee"""
        employee = db.query(Employee).filter(Employee.id == employee_id).first()
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with id {employee_id} not found"
            )
        
        # Check if email is being updated and if it already exists
        if email and email != employee.email:
            existing_employee = db.query(Employee).filter(Employee.email == email).first()
            if existing_employee:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already exists"
                )
        
        if name is not None:
            employee.name = name
        if email is not None:
            employee.email = email
        if department is not None:
            employee.department = department
        if role is not None:
            employee.role = role
        
        try:
            db.commit()
            db.refresh(employee)
            return employee
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )

    @staticmethod
    def delete_employee(db: Session, employee_id: int):
        """Delete an employee"""
        employee = db.query(Employee).filter(Employee.id == employee_id).first()
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with id {employee_id} not found"
            )
        
        db.delete(employee)
        db.commit()
        return None

