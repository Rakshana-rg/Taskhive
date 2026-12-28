# TaskHive – Team Task Management System

A full-stack web-based task management application built with **Python, Django, Django REST Framework, and MySQL**. TaskHive helps teams organize projects, assign responsibilities, manage tasks, and track work progress through a centralized platform.

## Overview

TaskHive is designed to simplify project and task management within software development teams. It provides role-based access, team organization, project management, task assignment, and progress tracking.

The application supports three user roles: Admin, Project Manager, and Team Member, each with specific permissions to ensure secure and organized collaboration.

## Key Features

- **User Authentication** – User registration, login, and logout.
- **Role-Based Access Control** – Different permissions for Admin, Project Managers, and Team Members.
- **Dashboard** – Overview of task statistics and project activity.
- **Team Management** – Create, view, update, and manage teams.
- **Project Management** – Organize projects under teams.
- **Task Management** – Create, assign, edit, and delete tasks.
- **Task Progress Tracking** – Track tasks through To Do, In Progress, and Completed statuses.
- **Responsive Interface** – User-friendly interface built with Bootstrap 5.
- **Secure Permissions** – Backend permission checks to restrict unauthorized operations.

## User Roles and Permissions

| Role | Permissions |
|---|---|
| Admin | Full application access and control. |
| Project Manager | Manage teams, projects, and tasks; assign tasks to team members. |
| Team Member | View assigned tasks and relevant project details; update task progress. |

All role-based permissions are enforced on the Django backend.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Django |
| API Development | Django REST Framework |
| Frontend | HTML5, CSS3, Bootstrap 5 |
| Client-side Logic | JavaScript, Fetch API |
| Database | MySQL |
| Authentication | Django Authentication, Session Authentication, simple JWT |
| Version Control | Git and GitHub |

## Application Architecture

TaskHive follows a Django-based full-stack architecture.

```text
                User Interface
                      |
          HTML5 / CSS3 / Bootstrap 5
                      |
               Vanilla JavaScript
                      |
                  Fetch API
                      |
              Django Application
                      |
          +-----------+-----------+
          |                       |
      Django Views           REST APIs
          |                       |
          +-----------+-----------+
                      |
                  Django ORM
                      |
                 MySQL Database
```

## Project Structure

```text
TaskHive/
│
├── core/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── taskhive/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── delete_task.html
│   ├── edit_task.html
│   ├── login.html
│   ├── navbar.html
│   ├── projects.html
│   ├── register.html
│   ├── tasks.html
│   └── teams.html
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Database Design

TaskHive uses MySQL as its relational database.

The main application tables include:

| Table | Description |
|---|---|
| `auth_user` | Stores user account information. |
| `core_userprofile` | Stores additional user information and roles. |
| `core_team` | Stores team information. |
| `core_project` | Stores project information associated with teams. |
| `core_task` | Stores task details, assignments, and progress. |

The database uses relationships between users, teams, projects, and tasks to maintain data consistency.

## Installation and Setup

Follow these steps to run TaskHive locally.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/TaskHive.git
```

### 2. Navigate to the Project Directory

```bash
cd TaskHive
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure MySQL Database

Make sure MySQL Server is installed and running.

Create a database:

```sql
CREATE DATABASE taskhive_db;
```

Configure the database connection in `taskhive/settings.py` using your local MySQL credentials.

Do not commit database passwords or other sensitive credentials to GitHub.

### 7. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 8. Create a Superuser

```bash
python manage.py createsuperuser
```

### 9. Run the Development Server

```bash
python manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

## Task Workflow

Tasks follow three progress stages:

1. **To Do** – Task is assigned but work has not started.
2. **In Progress** – Task is currently being worked on.
3. **Completed** – Task has been finished.

Team Members can update their assigned task progress, while Project Managers can manage task assignments and details.

## Security and Access Control

TaskHive implements role-based access control to protect application resources.

- Authentication is required to access protected application features.
- Permissions are checked on the backend.
- Team Members cannot perform unauthorized management operations.
- Task assignment and management operations are restricted according to user roles.

## Future Enhancements

Potential improvements include:

- Task due-date reminders and notifications.
- Activity logs and task history.
- File attachments for tasks.
- Enhanced reporting and productivity insights.

## Learning Outcomes

This project provides practical experience in:

- Building full-stack applications with Django.
- Designing relational databases using MySQL.
- Implementing authentication and role-based authorization.
- Developing REST APIs with Django REST Framework.
- Integrating frontend interfaces with backend APIs.
- Using Django ORM for database operations.
- Managing source code with Git and GitHub.

## Author

**Rakshana**

*TaskHive – Organize Work. Manage Projects. Track Progress.*
