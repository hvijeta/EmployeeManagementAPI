import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.models.database import Base, get_db
from app.models.employee import Employee

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create test client with database override"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def auth_token(client):
    """Get authentication token for tests"""
    response = client.post("/api/auth/token", json={
        "username": "testuser",
        "password": "testpass"
    })
    assert response.status_code == 200
    return response.json()["access_token"]


def test_create_employee_success(client, auth_token):
    """Test creating an employee with valid data"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    employee_data = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "department": "Engineering",
        "role": "Developer"
    }
    response = client.post("/api/employees/", json=employee_data, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "john.doe@example.com"
    assert data["department"] == "Engineering"
    assert data["role"] == "Developer"
    assert "id" in data
    assert "date_joined" in data


def test_create_employee_duplicate_email(client, auth_token):
    """Test creating an employee with duplicate email (should return 400)"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    employee_data = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "department": "Engineering",
        "role": "Developer"
    }
    # Create first employee
    response1 = client.post("/api/employees/", json=employee_data, headers=headers)
    assert response1.status_code == 201
    
    # Try to create second employee with same email
    response2 = client.post("/api/employees/", json=employee_data, headers=headers)
    assert response2.status_code == 400
    assert "Email already exists" in response2.json()["detail"]


def test_create_employee_empty_name(client, auth_token):
    """Test creating an employee with empty name (should return 422)"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    employee_data = {
        "name": "",
        "email": "test@example.com"
    }
    response = client.post("/api/employees/", json=employee_data, headers=headers)
    assert response.status_code == 422


def test_create_employee_invalid_email(client, auth_token):
    """Test creating an employee with invalid email (should return 422)"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    employee_data = {
        "name": "John Doe",
        "email": "invalid-email"
    }
    response = client.post("/api/employees/", json=employee_data, headers=headers)
    assert response.status_code == 422


def test_list_employees(client, auth_token):
    """Test listing all employees with pagination"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Create some employees
    for i in range(15):
        employee_data = {
            "name": f"Employee {i}",
            "email": f"employee{i}@example.com",
            "department": "HR" if i % 2 == 0 else "Engineering"
        }
        client.post("/api/employees/", json=employee_data, headers=headers)
    
    # Test pagination
    response = client.get("/api/employees/?page=1&page_size=10", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 10
    assert len(data["employees"]) == 10
    assert data["total"] == 15


def test_list_employees_filter_by_department(client, auth_token):
    """Test filtering employees by department"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Create employees in different departments
    client.post("/api/employees/", json={
        "name": "HR Employee",
        "email": "hr@example.com",
        "department": "HR"
    }, headers=headers)
    
    client.post("/api/employees/", json={
        "name": "Engineering Employee",
        "email": "eng@example.com",
        "department": "Engineering"
    }, headers=headers)
    
    # Filter by HR department
    response = client.get("/api/employees/?department=HR", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert all(emp["department"] == "HR" for emp in data["employees"])


def test_list_employees_filter_by_role(client, auth_token):
    """Test filtering employees by role"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Create employees with different roles
    client.post("/api/employees/", json={
        "name": "Manager",
        "email": "manager@example.com",
        "role": "Manager"
    }, headers=headers)
    
    client.post("/api/employees/", json={
        "name": "Developer",
        "email": "dev@example.com",
        "role": "Developer"
    }, headers=headers)
    
    # Filter by role
    response = client.get("/api/employees/?role=Manager", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert all(emp["role"] == "Manager" for emp in data["employees"])


def test_get_employee_success(client, auth_token):
    """Test retrieving a single employee by ID"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Create an employee
    create_response = client.post("/api/employees/", json={
        "name": "John Doe",
        "email": "john@example.com"
    }, headers=headers)
    employee_id = create_response.json()["id"]
    
    # Retrieve the employee
    response = client.get(f"/api/employees/{employee_id}/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == employee_id
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"


def test_get_employee_not_found(client, auth_token):
    """Test retrieving a non-existent employee (should return 404)"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = client.get("/api/employees/999/", headers=headers)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_employee_success(client, auth_token):
    """Test updating an employee"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Create an employee
    create_response = client.post("/api/employees/", json={
        "name": "John Doe",
        "email": "john@example.com",
        "department": "HR"
    }, headers=headers)
    employee_id = create_response.json()["id"]
    
    # Update the employee
    update_data = {
        "name": "Jane Doe",
        "department": "Engineering",
        "role": "Developer"
    }
    response = client.put(f"/api/employees/{employee_id}/", json=update_data, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Jane Doe"
    assert data["department"] == "Engineering"
    assert data["role"] == "Developer"
    assert data["email"] == "john@example.com"  # Email unchanged


def test_update_employee_not_found(client, auth_token):
    """Test updating a non-existent employee (should return 404)"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    update_data = {"name": "Jane Doe"}
    response = client.put("/api/employees/999/", json=update_data, headers=headers)
    assert response.status_code == 404


def test_delete_employee_success(client, auth_token):
    """Test deleting an employee"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Create an employee
    create_response = client.post("/api/employees/", json={
        "name": "John Doe",
        "email": "john@example.com"
    }, headers=headers)
    employee_id = create_response.json()["id"]
    
    # Delete the employee
    response = client.delete(f"/api/employees/{employee_id}/", headers=headers)
    assert response.status_code == 204
    
    # Verify employee is deleted
    get_response = client.get(f"/api/employees/{employee_id}/", headers=headers)
    assert get_response.status_code == 404


def test_delete_employee_not_found(client, auth_token):
    """Test deleting a non-existent employee (should return 404)"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = client.delete("/api/employees/999/", headers=headers)
    assert response.status_code == 404


def test_authentication_required(client):
    """Test that endpoints require authentication"""
    # Try to access without token
    response = client.get("/api/employees/")
    assert response.status_code == 403
    
    # Try to create without token
    response = client.post("/api/employees/", json={
        "name": "John Doe",
        "email": "john@example.com"
    })
    assert response.status_code == 403


def test_get_token(client):
    """Test authentication token generation"""
    response = client.post("/api/auth/token", json={
        "username": "testuser",
        "password": "testpass"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

