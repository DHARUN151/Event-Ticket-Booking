# 🎟️ Stubly – Event Ticket Booking System

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.11+-blue?logo=python\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black](https://img.shields.io/badge/React-18-61DAFB?logo=react\&logoColor=black)" />
&#x20; \<img src="[https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/TDD-Test%20Driven%20Development-brightgreen](https://img.shields.io/badge/TDD-Test%20Driven%20Development-brightgreen)" />
&#x20; \<img src="[https://img.shields.io/badge/Tests-51%20Passed-success](https://img.shields.io/badge/Tests-51%20Passed-success)" />
\</p>

\<p align="center">   \<strong>A full-stack event ticket booking application built for the Incubyte TDD Kata.\</strong> \</p>

\<p align="center">   Search events, book tickets, manage reservations, and handle event administration through a modern web application. \</p>

---

## 📌 Overview

**Stubly** is a full-stack event ticketing application developed as part of the Incubyte Test-Driven Development (TDD) kata.

The application provides a seamless experience for users to discover events, book tickets, and manage their bookings. It also provides administrative functionality to manage events and seat availability.

### ✨ Key Features

| Feature                | Description                                             |
| ---------------------- | ------------------------------------------------------- |
| 🔐 Authentication      | User registration and login with JWT authentication     |
| 🔎 Event Search        | Search events by name, venue, category, date, and price |
| 🎫 Ticket Booking      | Book multiple tickets with seat availability validation |
| ❌ Booking Cancellation | Cancel confirmed bookings                               |
| 👤 User Dashboard      | View personal booking history                           |
| 🛠️ Admin Dashboard    | Add, edit, and delete events                            |
| 💺 Seat Management     | Administrators can add seats to existing events         |
| 🔒 Role-Based Access   | Separate permissions for users and administrators       |
| ⚡ Concurrent Booking   | Atomic seat updates prevent ticket overselling          |
| 🧪 TDD Testing         | Backend and frontend automated tests                    |

---

## 🛠️ Technology Stack

### Backend

| Technology   | Purpose              |
| ------------ | -------------------- |
| Python 3.11+ | Programming Language |
| FastAPI      | REST API Framework   |
| SQLAlchemy   | ORM                  |
| SQLite       | File-based Database  |
| JWT          | Authentication       |
| pytest       | Backend Testing      |

### Frontend

| Technology   | Purpose                    |
| ------------ | -------------------------- |
| React 18     | UI Development             |
| Vite         | Development and Build Tool |
| Tailwind CSS | Styling                    |
| React Router | Client-Side Navigation     |
| HTML5        | Web Structure              |
| CSS3         | UI Styling                 |
| JavaScript   | Frontend Logic             |

---

## 🏗️ System Architecture

Stubly follows a client-server architecture where the React frontend communicates with the FastAPI backend through RESTful APIs.

```mermaid
flowchart TB
    U["👤 User / Admin"]

    subgraph FRONTEND["Frontend Layer"]
        UI["React 18 Application"]
        ROUTER["React Router"]
        TAILWIND["Tailwind CSS"]
        API["API Client"]
    end

    subgraph BACKEND["Backend Layer"]
        FASTAPI["FastAPI REST API"]
        AUTH["JWT Authentication"]
        SERVICES["Business Logic"]
        VALIDATION["Input Validation"]
        ORM["SQLAlchemy ORM"]
    end

    subgraph DATABASE["Data Layer"]
        DB[("SQLite Database")]
    end

    U --> UI
    UI --> ROUTER
    ROUTER --> TAILWIND
    ROUTER --> API
    API <-->|"HTTP / JSON"| FASTAPI
    FASTAPI --> AUTH
    FASTAPI --> VALIDATION
    AUTH --> SERVICES
    VALIDATION --> SERVICES
    SERVICES --> ORM
    ORM --> DB

    classDef frontend fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef backend fill:#d1fae5,stroke:#059669,color:#064e3b
    classDef database fill:#fef3c7,stroke:#d97706,color:#78350f

    class UI,ROUTER,TAILWIND,API frontend
    class FASTAPI,AUTH,SERVICES,VALIDATION,ORM backend
    class DB database
```

### 🔄 Application Workflow

```mermaid
flowchart TD
    A["Start Application"] --> B["User Login / Registration"]
    B --> C{"Authenticated?"}
    C -->|No| B
    C -->|Yes| D{"User Role"}
    D -->|User| E["Browse & Search Events"]
    E --> F["Select Event & Tickets"]
    F --> G{"Seats Available?"}
    G -->|No| H["Return Booking Error"]
    G -->|Yes| I["Confirm Booking"]
    I --> J["Update Available Seats"]
    J --> K["View My Bookings"]
    K --> L["Cancel Booking if Required"]
    D -->|Admin| M["Manage Events"]
    M --> N["Add / Edit / Delete Events"]
    M --> O["Manage Seat Availability"]
```

---

## 📂 Project Structure

See [`CLAUDE.md`](CLAUDE.md) for the full annotated project tree.

```text
Stubly/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   └── seed.py
│   ├── requirements-dev.txt
│   └── tests/
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── docs/
│   ├── screenshots/
│   ├── test-report.txt
│   └── TDD_WORKFLOW.md
│
├── prompts/
│
├── CLAUDE.md
└── README.md
```

---

## 🚀 Getting Started

Follow these instructions to run Stubly locally.

### Prerequisites

- Python 3.11 or higher
- Node.js and npm
- Git

### 1️⃣ Clone the Repository

```bash
git clone <your-repository-url>
cd Stubly
```

### 2️⃣ Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements-dev.txt
```

Configure the secret key (optional in development):

**Windows PowerShell:**

```powershell
$env:SECRET_KEY="change-me"
```

**Linux / macOS:**

```bash
export SECRET_KEY="change-me"
```

Seed the database with demo events and users:

```bash
python -m app.seed
```

Start the FastAPI development server:

```bash
uvicorn app.main:app --reload
```

Backend URL: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

### 3️⃣ Frontend Setup

Open another terminal:

```bash
cd frontend
```

Create the environment file:

```bash
cp .env.example .env
```

Configure the API URL:

```env
VITE_API_URL=http://localhost:8000
```

Install dependencies:

```bash
npm install
```

Start the frontend:

```bash
npm run dev
```

Frontend URL: `http://localhost:5173`

---

## 🔑 Demo Credentials

The database seed script creates the following demo accounts.

| Role          | Email                                          | Password     |
| ------------- | ---------------------------------------------- | ------------ |
| Administrator | [admin@example.com](mailto\:admin@example.com) | Admin\@12345 |
| User          | [demo@example.com](mailto\:demo@example.com)   | Demo\@12345  |

> **Note:** These credentials are intended for local development and testing only.

---

## 📡 API Documentation

The backend exposes RESTful APIs for authentication, event management, ticket booking, and cancellation.

### Authentication APIs

| Method | Endpoint             | Access |
| ------ | -------------------- | ------ |
| POST   | `/api/auth/register` | Public |
| POST   | `/api/auth/login`    | Public |

### Event Management APIs

| Method | Endpoint                        | Access |
| ------ | ------------------------------- | ------ |
| POST   | `/api/events`                   | Admin  |
| GET    | `/api/events`                   | User   |
| GET    | `/api/events?include_past=true` | User   |
| GET    | `/api/events/search`            | User   |
| PUT    | `/api/events/{id}`              | Admin  |
| DELETE | `/api/events/{id}`              | Admin  |
| POST   | `/api/events/{id}/add-seats`    | Admin  |

### Booking APIs

| Method | Endpoint                    | Access        |
| ------ | --------------------------- | ------------- |
| POST   | `/api/events/{id}/book`     | User          |
| GET    | `/api/bookings/me`          | User          |
| POST   | `/api/bookings/{id}/cancel` | Booking Owner |

### Event Search Parameters

The event search endpoint supports:

- `name`
- `venue`
- `category`
- `date_from`
- `date_to`
- `min_price`
- `max_price`

### Example API Requests

**Add Seats**

```json
{
  "seats": 50
}
```

**Book Tickets**

```json
{
  "tickets": 2
}
```

### HTTP Error Responses

| Status Code | Description             |
| ----------- | ----------------------- |
| 400         | Business rule violation |
| 401         | Unauthorized            |
| 403         | Forbidden               |
| 404         | Resource not found      |
| 409         | Conflict                |
| 422         | Invalid input           |

Error response format:

```json
{
  "detail": "message"
}
```

---

## 🧠 Important Design Decisions

The application incorporates several important backend design and validation techniques.

### 1. Atomic Seat Updates

Seat availability is updated using conditional SQL queries:

```sql
WHERE seats_available >= n
```

This prevents concurrent booking requests from overselling available tickets.

### 2. Strict Ticket Validation

The booking API rejects invalid ticket values, including:

- `2.5`
- `"2"`
- `true`
- `0`
- `-1`

Invalid requests do not modify the available seat count.

### 3. Price Snapshot

Each booking stores the unit ticket price at the time of booking. This ensures that historical booking prices remain unchanged if event prices are modified later.

### 4. Date and Time Handling

- Dates and times are stored as naive UTC.
- API responses serialize timestamps with `Z`.
- The frontend displays dates and times in the viewer's local timezone.

### 5. Role-Based Administration

- Administrator accounts are created through the seed script only.
- Public registration cannot grant administrator privileges.
- Administrative operations are protected through role-based authorization.

### 6. Event Deletion Protection

Deleting an event is blocked while confirmed bookings exist.

---

## 🧪 Testing & Code Quality

Stubly follows the **Test-Driven Development (TDD)** approach.

The backend uses pytest, while the frontend uses Vitest for automated testing.

### Backend Test Results

\<details>
\<summary>\<strong>View Backend Test Summary\</strong>\</summary>

| Metric         | Result |
| -------------- | -----: |
| Total Tests    |     51 |
| Passed         |     51 |
| Coverage       |  \~92% |
| Test Framework | pytest |

**Status:** All 51 backend tests passed.

Detailed report: [`docs/test-report.txt`](docs/test-report.txt)

\</details>

### Frontend Test Results

| Metric            | Result |
| ----------------- | -----: |
| Unit Tests        |      4 |
| Testing Framework | Vitest |

### Run Tests

**Backend:**

```bash
cd backend
pytest
```

**Frontend:**

```bash
cd frontend
npm test
```

---

## 📸 Screenshots

Add application screenshots to `docs/screenshots/` and display them below.

| Login Page             | Events Dashboard        |
| ---------------------- | ----------------------- |
| `Add login screenshot` | `Add events screenshot` |

| Booking Modal            | My Bookings               |
| ------------------------ | ------------------------- |
| `Add booking screenshot` | `Add bookings screenshot` |

| Admin Dashboard        |
| ---------------------- |
| `Add admin screenshot` |

---

## 🔁 TDD Workflow & Git History

The project follows the Red-Green-Refactor development cycle.

```mermaid
flowchart LR
    A["🔴 Red<br/>Write failing test"] --> B["🟢 Green<br/>Implement minimum code"]
    B --> C["🔵 Refactor<br/>Improve implementation"]
    C --> A
```

For the detailed TDD workflow and commit plan, see:

[`docs/TDD_WORKFLOW.md`](docs/TDD_WORKFLOW.md)

---

## 🤖 My AI Usage

> **Important:** Complete this section truthfully before submitting the assessment.

- **Tools Used:** *Mention the AI tools actually used, for example Claude (claude.ai).*
- **How I Used Them:** *Explain whether AI assisted with the initial project scaffold, FastAPI services, pytest test cases, React UI, debugging, or documentation. Mention what you personally reviewed, tested, and modified.*
- **Reflection:** *Describe what AI helped you accomplish faster, where its output required correction, and what you learned during development. For example, mention any datetime serialization issue that affected SQLite inserts, if you actually encountered and fixed it.*
- **Prompt History:** Raw chat exports are available in the [`prompts/`](prompts/) directory.

---

## 📚 Documentation

| Document                                       | Description                         |
| ---------------------------------------------- | ----------------------------------- |
| [`CLAUDE.md`](CLAUDE.md)                       | Annotated project structure         |
| [`docs/test-report.txt`](docs/test-report.txt) | Backend testing and coverage report |
| [`docs/TDD_WORKFLOW.md`](docs/TDD_WORKFLOW.md) | TDD workflow and Git commit plan    |
| [`prompts/`](prompts/)                         | AI prompt history                   |

---

## 🎯 Project Objectives

- Build a complete full-stack event ticket booking application.
- Apply Test-Driven Development principles.
- Implement secure JWT-based authentication.
- Develop RESTful APIs using FastAPI.
- Maintain reliable seat availability during concurrent bookings.
- Build a responsive frontend using React and Tailwind CSS.
- Validate functionality through automated testing.

---

\<p align="center">   \<strong>🎟️ Stubly — Discover Events. Book Tickets. Enjoy Experiences.\</strong> \</p>

\<p align="center">   Built with ❤️ using Python, FastAPI, React, and SQLite. \</p>
