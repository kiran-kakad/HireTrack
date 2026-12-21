# HireTrack — Job & Recruitment Management System

![Python](https://img.shields.io/badge/Python-3.15-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django)
![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?logo=mysql&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white)
![REST API](https://img.shields.io/badge/REST-API-orange)
![JWT](https://img.shields.io/badge/JWT-Authentication-black)
![Supabase](https://img.shields.io/badge/Supabase-Storage-3FCF8E?logo=supabase&logoColor=white)
![Render](https://img.shields.io/badge/Render-Deployed-46E3B7?logo=render)
![Tests](https://img.shields.io/badge/Tests-71%2F71%20Passed-brightgreen)
![Status](https://img.shields.io/badge/Status-Live-brightgreen)

## Live Demo

**Live Application:** https://hiretrack-tgwo.onrender.com

**Source Code:** https://github.com/kiran-kakad/HireTrack

> The application is hosted on Render's free tier. The initial request after inactivity may take 50 seconds or longer while the server starts.

## Overview

HireTrack is a full-stack, cloud-deployed job and recruitment management platform designed to connect job seekers and recruiters through a centralized digital recruitment system.

The platform streamlines job discovery, application tracking, resume management, candidate screening, and recruitment decision-making.

Built using Python, Django, and Django REST Framework, HireTrack implements RESTful APIs, JWT authentication, role-based authorization, relational database management, private cloud file storage, and automated backend testing.

The application supports MySQL for local development and PostgreSQL for cloud deployment, with persistent resume storage powered by Supabase.

## Key Highlights

- Successfully deployed full-stack web application
- Dual database support: MySQL and PostgreSQL
- 71 automated backend tests passed on both databases
- JWT authentication with refresh token rotation and blacklisting
- Role-based and object-level access control
- Private cloud-based PDF resume storage
- RESTful API architecture
- Responsive user interface
- HTTPS-enabled cloud deployment
- Environment-based configuration and secret management

## Key Features

### Student / Job Seeker

- Secure account registration and login
- Personalized student dashboard
- Browse available job opportunities
- Search and filter jobs
- Apply for jobs
- Duplicate application prevention
- Track application status
- Upload, replace, and download PDF resumes
- View application statistics

### Recruiter

- Dedicated recruiter dashboard
- Create and publish job openings
- Edit and manage job listings
- Activate or deactivate job postings
- View applicants for individual jobs
- Download authorized applicant resumes
- Shortlist, select, or reject candidates
- Monitor recruitment statistics

### Security

- JWT-based authentication
- Access and refresh tokens
- Refresh token rotation
- Token blacklisting on logout
- Role-based access control
- Object-level permissions
- Password validation and hashing
- API request throttling
- PDF file type and size validation
- Private cloud storage bucket
- Environment-based secret management
- HTTPS and secure cookie configuration

## Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Django |
| API Framework | Django REST Framework |
| Frontend | HTML, CSS, JavaScript |
| UI Framework | Bootstrap |
| Local Database | MySQL |
| Cloud Database | Neon PostgreSQL |
| Authentication | JWT / Simple JWT |
| Cloud File Storage | Supabase S3-Compatible Storage |
| Storage Integration | Django Storages, Boto3 |
| Application Server | Gunicorn |
| Static File Management | WhiteNoise |
| Cloud Hosting | Render |
| Testing | Django and DRF Testing Framework |
| Version Control | Git and GitHub |
| Development Environment | Visual Studio Code |

## Cloud Architecture

```mermaid
flowchart TD
    A[Student / Recruiter] -->|HTTPS| B[Render Cloud Server]
    C[GitHub Repository] -->|Deployment| B
    B --> D[Gunicorn WSGI Server]
    D --> E[Django Application]
    E --> F[Frontend Interface]
    E --> G[Django REST API]
    E --> H[WhiteNoise Static Files]
    G --> I[JWT Authentication]
    I --> J[Role-Based Permissions]
    J --> K[Business Logic]
    K --> L[(Neon PostgreSQL)]
    K --> M[Supabase Private Storage]
    M --> N[PDF Resumes]
```

### Cloud Infrastructure

| Service | Responsibility |
|---|---|
| Render | Hosts and runs the Django application |
| Neon | Stores users, profiles, jobs, applications, and authentication records |
| Supabase | Provides persistent private resume storage |
| GitHub | Source code management and deployment integration |
| Gunicorn | Serves the Django application |
| WhiteNoise | Serves static CSS and JavaScript files |

## Database and Storage Configuration

HireTrack supports separate local and cloud environments.

| Component | Local Development | Cloud Deployment |
|---|---|---|
| Database | MySQL | Neon PostgreSQL |
| Resume Storage | Local private media directory | Supabase private bucket |
| Application Server | Django Development Server | Gunicorn |
| Static Files | Django / WhiteNoise | WhiteNoise |
| Protocol | HTTP | HTTPS |
| Debug Mode | Enabled | Disabled |

Environment variables control the database and storage configuration without requiring changes to application business logic.

## Recruitment Workflow

```mermaid
flowchart LR
    A[Job Published] --> B[Student Applies]
    B --> C[Pending]
    C --> D[Shortlisted]
    C --> E[Rejected]
    D --> F[Selected]
    D --> E
```

Application status transitions are validated by the backend to prevent invalid recruitment operations.

## Database Design

The core database entities are:

- **User:** Authentication and account information
- **Profile:** User role and resume information
- **Job:** Job listings created by recruiters
- **Application:** Job applications and recruitment status

```mermaid
erDiagram
    USER ||--o| PROFILE : has
    USER ||--o{ JOB : creates
    USER ||--o{ APPLICATION : submits
    JOB ||--o{ APPLICATION : receives
```

A database-level unique constraint prevents duplicate applications from the same student for the same job.

## Project Structure

```text
HireTrack/
├── accounts/
│   ├── models.py
│   ├── serializers.py
│   ├── permissions.py
│   ├── throttles.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   ├── test_resume.py
│   └── test_dashboard.py
├── applications/
├── jobs/
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── frontend/
│   ├── templates/
│   └── static/
├── screenshots/
├── .env.example
├── .gitignore
├── .python-version
├── manage.py
├── requirements.txt
├── requirements-render.txt
└── README.md
```

## REST API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/register/` | Register a new user |
| POST | `/api/login/` | Authenticate and obtain JWT tokens |
| POST | `/api/logout/` | Blacklist refresh token |
| POST | `/api/token/refresh/` | Refresh access token |
| GET | `/api/profile/` | Retrieve authenticated user profile |

### Jobs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/jobs/` | Browse active jobs |
| POST | `/api/jobs/create/` | Create a job |
| GET | `/api/jobs/my-jobs/` | Retrieve recruiter's jobs |
| GET | `/api/jobs/{id}/` | Retrieve job details |
| PATCH | `/api/jobs/{id}/update/` | Update a job |
| DELETE | `/api/jobs/{id}/delete/` | Delete an eligible job |

### Applications

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/applications/apply/` | Submit a job application |
| GET | `/api/applications/my-applications/` | Retrieve student's applications |
| GET | `/api/applications/job/{id}/applicants/` | Retrieve authorized job applicants |
| PATCH | `/api/applications/{id}/status/` | Update application status |
| GET | `/api/applications/{id}/resume/` | Download authorized applicant resume |

### Dashboard and Resume

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/student/dashboard/` | Retrieve student statistics |
| GET | `/api/recruiter/dashboard/` | Retrieve recruiter statistics |
| POST | `/api/resume/upload/` | Upload or replace a PDF resume |
| GET | `/api/resume/download/` | Download student's own resume |

Protected API endpoints require a valid JWT access token.

```http
Authorization: Bearer <access_token>
```

## Application Screenshots

### Homepage

![HireTrack Homepage](screenshots/homepage.png)

### Login Page

![Login Page](screenshots/login.png)

### Student Dashboard

![Student Dashboard](screenshots/student-dashboard.png)

### Job Discovery

![Find Jobs](screenshots/find-jobs.png)

### Application Tracking

![My Applications](screenshots/my-applications.png)

### Recruiter Dashboard

![Recruiter Dashboard](screenshots/recruiter-dashboard.png)

### Applicant Management

![Applicant Management](screenshots/applicants.png)

## Local Installation

### Prerequisites

- Python 3.15.3 or a compatible version
- MySQL 8.4 or newer, compatible with the pinned Django version
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/kiran-kakad/HireTrack.git
cd HireTrack
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

Linux and macOS users may require additional system dependencies to install mysqlclient.

### 4. Configure environment variables

Create a `.env` file in the project root.

Use `.env.example` as a reference.

Generate a Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Example local configuration:

```env
SECRET_KEY=your-generated-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
SECURE_HTTPS=False

DB_NAME=hiretrack_db
DB_USER=hiretrack_user
DB_PASSWORD=your-database-password
DB_HOST=127.0.0.1
DB_PORT=3306

USE_CLOUD_STORAGE=False
```

Update the database port according to your MySQL installation.

Do not commit the `.env` file or real credentials to GitHub.

### 5. Configure MySQL

Create a database named `hiretrack_db` and a dedicated database user with the required permissions.

Update the `.env` file with the corresponding credentials.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

## Cloud Deployment

HireTrack is deployed on Render using Neon PostgreSQL and Supabase S3-compatible storage.

### Production Environment Variables

| Variable | Purpose |
|---|---|
| SECRET_KEY | Django application secret |
| DEBUG | Disable debug mode in production |
| SECURE_HTTPS | Enable HTTPS security settings |
| DATABASE_URL | Neon PostgreSQL connection string |
| USE_CLOUD_STORAGE | Enable cloud resume storage |
| AWS_S3_ENDPOINT_URL | Supabase S3 endpoint |
| AWS_S3_REGION_NAME | Storage region |
| AWS_STORAGE_BUCKET_NAME | Private storage bucket |
| AWS_ACCESS_KEY_ID | Storage access key |
| AWS_SECRET_ACCESS_KEY | Storage secret key |

Production credentials are configured through Render environment variables and are not included in the repository.

### Build Command

```bash
pip install -r requirements-render.txt && python manage.py collectstatic --noinput && python manage.py migrate --noinput
```

### Start Command

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 120
```

The separate deployment requirements file excludes the local MySQL driver because the cloud application uses PostgreSQL.

## Automated Testing

HireTrack includes 71 automated backend tests covering authentication, authorization, job management, application workflows, resume management, and dashboard functionality.

| Testing Module | Tests | MySQL | PostgreSQL |
|---|---:|---|---|
| Registration and Login | 9 | Passed | Passed |
| JWT Security | 7 | Passed | Passed |
| Job Management | 14 | Passed | Passed |
| Application Management | 17 | Passed | Passed |
| Resume Management | 12 | Passed | Passed |
| Dashboard Management | 12 | Passed | Passed |
| **Total** | **71** | **Passed** | **Passed** |

### Test Results

| Environment | Tests Passed | Execution Time |
|---|---|---|
| Local MySQL | 71/71 | 46.597 seconds |
| Neon PostgreSQL | 71/71 | 337.892 seconds |

### Cloud Storage Integration Testing

The following Supabase storage operations were verified separately:

- S3-compatible storage authentication
- File upload
- File existence verification
- File download and content verification
- File deletion

### Run Tests

```bash
python manage.py test -v 2
```

Use an isolated test database and keep cloud storage disabled during automated testing.

The configured database user must have the required permissions to create, use, and remove the test database.

## Engineering Highlights

- Separation of frontend, API, and business logic
- Modular Django application architecture
- Database-level duplicate application prevention
- Transaction-based application operations
- Validated recruitment status transitions
- JWT refresh token rotation and revocation
- Role-based and object-level authorization
- Environment-driven database and storage configuration
- Persistent cloud file storage
- Automated regression testing across two database engines

## Deployment Status

| Component | Status |
|---|---|
| Frontend Development | Completed |
| Backend Development | Completed |
| REST API Development | Completed |
| Authentication and Authorization | Implemented |
| MySQL Integration | Verified |
| PostgreSQL Integration | Verified |
| Automated Backend Testing | 71/71 Passed on Both Databases |
| Supabase Storage Integration | Connectivity Verified |
| GitHub Repository | Available |
| Render Cloud Deployment | Successful |
| Comprehensive Live Browser Testing | Pending |
| Additional Production Security Hardening | Planned |

## Known Limitations

- The free Render instance may sleep during inactivity.
- Cloud services are subject to free-tier usage limits and availability.
- Resume uploads are restricted to PDF files with a maximum size of 5 MB.
- Basic PDF validation is implemented; advanced malware scanning is not included.
- Recruiter account verification is not yet implemented.
- Comprehensive end-to-end testing of the deployed application remains pending.

## Future Enhancements

- Email notifications
- Password reset and email verification
- Recruiter account verification
- Advanced recruitment analytics
- AI-based resume and job matching
- Resume malware scanning
- Advanced job recommendation system
- API documentation with Swagger / OpenAPI
- CI/CD pipelines with GitHub Actions
- Production monitoring and centralized logging
- Comprehensive end-to-end browser testing

## Developer

**Kiran Kakad**

Software Development | Python | Backend Development

- GitHub: https://github.com/kiran-kakad
- LinkedIn: https://www.linkedin.com/in/kiran-kakad/

---

**HireTrack — Simplifying job discovery and digital recruitment.**
