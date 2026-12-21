
# HireTrack — Job & Recruitment Management System

![Python](https://img.shields.io/badge/Python-Backend-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-Framework-092E20?logo=django)
![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?logo=mysql&logoColor=white)
![REST API](https://img.shields.io/badge/REST-API-orange)
![JWT](https://img.shields.io/badge/JWT-Authentication-black)
![Tests](https://img.shields.io/badge/Tests-71%20Passed-brightgreen)

## Overview

HireTrack is a full-stack job and recruitment management platform that connects job seekers with recruiters through a centralized system.

The platform simplifies job discovery, recruitment workflows, application tracking, resume management, and candidate selection.

Built using Django REST Framework and MySQL, HireTrack implements role-based access control, JWT authentication, RESTful APIs, and automated testing.

## Key Features

### Student / Job Seeker

- Secure account registration and login
- Personalized dashboard
- Browse available job opportunities
- Search and filter jobs
- Apply for jobs
- Prevent duplicate applications
- Track application status
- Upload, replace, and download PDF resumes
- View application statistics

### Recruiter

- Dedicated recruiter dashboard
- Create and publish job openings
- Edit and manage job listings
- Activate or deactivate job postings
- View applicants for individual jobs
- Download applicant resumes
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
- Resume file type and size validation
- Environment-based secret management

## Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Django |
| API Framework | Django REST Framework |
| Frontend | HTML, CSS, JavaScript |
| UI Framework | Bootstrap |
| Database | MySQL |
| Authentication | JWT / Simple JWT |
| Testing | Django and DRF Testing Framework |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Student / Recruiter] --> B[Frontend Interface]
    B --> C[Django REST API]
    C --> D[JWT Authentication]
    D --> E[Role-Based Permissions]
    E --> F[Application Logic]
    F --> G[(MySQL Database)]
    F --> H[Private Resume Storage]
```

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

## Database Design

The core database entities are:

- User — Authentication and account information
- Profile — User role and resume information
- Job — Job listings created by recruiters
- Application — Job applications and recruitment status

```mermaid
erDiagram
    USER ||--o| PROFILE : has
    USER ||--o{ JOB : creates
    USER ||--o{ APPLICATION : submits
    JOB ||--o{ APPLICATION : receives
```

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
├── frontend/
│   ├── templates/
│   └── static/
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## REST API Endpoints

### Authentication

| Method | Endpoint |
|---|---|
| POST | /api/register/ |
| POST | /api/login/ |
| POST | /api/logout/ |
| POST | /api/token/refresh/ |
| GET | /api/profile/ |

### Jobs

| Method | Endpoint |
|---|---|
| GET | /api/jobs/ |
| POST | /api/jobs/create/ |
| GET | /api/jobs/my-jobs/ |
| GET | /api/jobs/{id}/ |
| PATCH | /api/jobs/{id}/update/ |
| DELETE | /api/jobs/{id}/delete/ |

### Applications

| Method | Endpoint |
|---|---|
| POST | /api/applications/apply/ |
| GET | /api/applications/my-applications/ |
| GET | /api/applications/job/{id}/applicants/ |
| PATCH | /api/applications/{id}/status/ |
| GET | /api/applications/{id}/resume/ |

### Dashboard and Resume

| Method | Endpoint |
|---|---|
| GET | /api/student/dashboard/ |
| GET | /api/recruiter/dashboard/ |
| POST | /api/resume/upload/ |
| GET | /api/resume/download/ |

## Local Installation

### Prerequisites

- Compatible Python version
- MySQL 8.4 or newer, compatible with the pinned Django version
- Git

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

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Generate a Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Configure the database credentials and MySQL port according to your local installation.

### 5. Configure MySQL

Create a MySQL database named `hiretrack_db` and a dedicated database user with the required permissions.

Update the `.env` file with your database credentials.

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

## Automated Testing

HireTrack includes 71 automated backend tests.

| Testing Module | Tests | Result |
|---|---:|---|
| Registration and Login | 9 | Passed |
| JWT Security | 7 | Passed |
| Job Management | 14 | Passed |
| Application Management | 17 | Passed |
| Resume Management | 12 | Passed |
| Dashboard Management | 12 | Passed |
| Total | 71 | Passed |

Run the complete test suite:

```bash
python manage.py test -v 2
```

The configured MySQL user must have the required permissions to create, use, and remove the test database.

## Future Enhancements

- Email notifications
- Password reset and email verification
- Recruiter account verification
- Advanced recruitment analytics
- AI-based resume and job matching
- Cloud-based resume storage
- Production deployment and monitoring

## Development Status

Core functionality is implemented, and all 71 automated backend tests have passed locally.

Production deployment, additional security hardening, and comprehensive browser-based testing remain planned.

## Developer

**Kiran Kakad**

Software Development | Python | Backend Development

- GitHub: https://github.com/kiran-kakad
- LinkedIn: https://www.linkedin.com/in/kiran-kakad/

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

