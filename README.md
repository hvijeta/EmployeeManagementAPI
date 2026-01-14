# Employee Management API

A RESTful API for managing employees in a company, built with FastAPI. This API provides CRUD operations, authentication, filtering, and pagination capabilities.

## Features

- ✅ **CRUD Operations**: Create, Read, Update, and Delete employees
- ✅ **Authentication**: JWT token-based authentication
- ✅ **Validation**: Email uniqueness and format validation, name validation
- ✅ **Error Handling**: Appropriate HTTP status codes (201, 400, 404, 204)
- ✅ **Filtering**: Filter employees by department and role
- ✅ **Pagination**: Limit results to 10 employees per page (configurable)
- ✅ **Testing**: Comprehensive unit tests for all endpoints
- ✅ **Documentation**: Automatic API documentation via Swagger UI

## Project Structure

```
EmployeeManagementAPI/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py         # Database configuration
│   │   └── employee.py         # Employee SQLAlchemy model
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py             # Authentication endpoints
│   │   └── employees.py        # Employee CRUD endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   └── employee_service.py # Business logic for employees
│   └── auth/
│       ├── __init__.py
│       └── security.py         # JWT token handling
├── tests/
│   ├── __init__.py
│   └── test_employees.py       # Unit tests
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone or navigate to the project directory:**
   ```bash
   cd EmployeeManagementAPI
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # On macOS/Linux:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

### Development Server

Start the development server using Uvicorn:

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive API Docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API Docs (ReDoc)**: http://localhost:8000/redoc

## API Endpoints

### Authentication

#### Get Access Token
```http
POST /api/auth/token
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Note:** For demo purposes, any username/password combination will work. In production, implement proper user authentication.

### Employee Endpoints

All employee endpoints require authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

#### 1. Create Employee
```http
POST /api/employees/
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john.doe@example.com",
  "department": "Engineering",
  "role": "Developer"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john.doe@example.com",
  "department": "Engineering",
  "role": "Developer",
  "date_joined": "2025-01-07"
}
```

**Error Cases:**
- `400 Bad Request`: Email already exists
- `422 Unprocessable Entity`: Validation errors (empty name, invalid email)

#### 2. List Employees
```http
GET /api/employees/?page=1&page_size=10&department=HR&role=Manager
Authorization: Bearer <token>
```

**Query Parameters:**
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 10, max: 100)
- `department` (optional): Filter by department
- `role` (optional): Filter by role

**Response (200 OK):**
```json
{
  "total": 25,
  "page": 1,
  "page_size": 10,
  "employees": [
    {
      "id": 1,
      "name": "John Doe",
      "email": "john.doe@example.com",
      "department": "HR",
      "role": "Manager",
      "date_joined": "2025-01-07"
    },
    ...
  ]
}
```

#### 3. Get Single Employee
```http
GET /api/employees/{id}/
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john.doe@example.com",
  "department": "Engineering",
  "role": "Developer",
  "date_joined": "2025-01-07"
}
```

**Error Cases:**
- `404 Not Found`: Employee with given ID not found

#### 4. Update Employee
```http
PUT /api/employees/{id}/
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Jane Doe",
  "department": "Sales",
  "role": "Manager"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "Jane Doe",
  "email": "john.doe@example.com",
  "department": "Sales",
  "role": "Manager",
  "date_joined": "2025-01-07"
}
```

**Error Cases:**
- `404 Not Found`: Employee with given ID not found
- `400 Bad Request`: Email already exists (if updating email)

#### 5. Delete Employee
```http
DELETE /api/employees/{id}/
Authorization: Bearer <token>
```

**Response (204 No Content):** Empty response body

**Error Cases:**
- `404 Not Found`: Employee with given ID not found

## Testing

Run the test suite using pytest:

```bash
pytest tests/ -v
```

The tests cover:
- ✅ Creating employees with valid and invalid data
- ✅ Duplicate email handling
- ✅ Listing employees with pagination
- ✅ Filtering by department and role
- ✅ Retrieving single employees
- ✅ Updating employees
- ✅ Deleting employees
- ✅ Authentication requirements
- ✅ Error cases (404, 400, 422)

## Using Postman

### Setup

1. **Get Authentication Token:**
   - Method: `POST`
   - URL: `http://localhost:8000/api/auth/token`
   - Body (raw JSON):
     ```json
     {
       "username": "testuser",
       "password": "testpass"
     }
     ```
   - Copy the `access_token` from the response

2. **Configure Authorization:**
   - Go to the Authorization tab in Postman
   - Type: Bearer Token
   - Token: Paste your `access_token`

3. **Test Endpoints:**
   - All employee endpoints will now use the token automatically
   - You can test all CRUD operations as described in the API Endpoints section

### Example Postman Collection

You can create a Postman collection with the following requests:

1. **Get Token** - `POST /api/auth/token`
2. **Create Employee** - `POST /api/employees/`
3. **List Employees** - `GET /api/employees/`
4. **Get Employee** - `GET /api/employees/{id}/`
5. **Update Employee** - `PUT /api/employees/{id}/`
6. **Delete Employee** - `DELETE /api/employees/{id}/`

## Database

The application uses SQLite by default (stored in `employees.db`). The database is automatically created on first run.

To use a different database, set the `DATABASE_URL` environment variable:
```bash
export DATABASE_URL="postgresql://user:password@localhost/employees"
```

## Security Notes

⚠️ **Important for Production:**
- Change the `SECRET_KEY` in `app/auth/security.py` to a secure random string
- Implement proper user authentication (currently accepts any credentials)
- Use environment variables for sensitive configuration
- Enable HTTPS in production
- Consider rate limiting for API endpoints

## RESTful Principles

This API follows RESTful principles:
- ✅ Proper HTTP methods (GET, POST, PUT, DELETE)
- ✅ Appropriate HTTP status codes
- ✅ Resource-based URLs (`/api/employees/`)
- ✅ JSON request/response format
- ✅ Stateless authentication

## Error Handling

The API returns appropriate HTTP status codes:
- `200 OK`: Successful GET/PUT requests
- `201 Created`: Successful POST requests
- `204 No Content`: Successful DELETE requests
- `400 Bad Request`: Validation errors, duplicate emails
- `401 Unauthorized`: Invalid or missing authentication token
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Request validation errors

## License

This project is created for demonstration purposes.

