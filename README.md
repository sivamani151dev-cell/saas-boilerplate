# 🏢 Multi-tenant SaaS Boilerplate

A production-ready multi-tenant SaaS boilerplate with organizations, role-based access control and API key management built with FastAPI and PostgreSQL.

---

## 🚀 What This Project Does

- Register and login securely
- Create organizations (automatically become owner)
- Invite users to organizations with specific roles
- Role-based access (Owner → Admin → Member)
- Create projects within organizations
- Manage tasks within projects
- Generate and revoke API keys per organization
- Complete data isolation between organizations

---

## 🧠 What I Learned Building This

- Multi-tenant architecture with data isolation
- Role-based access control (RBAC)
- Organization slug generation
- API key generation using secrets module
- Complex permission checking across routes
- Many-to-many relationships via membership table
- Production-ready SaaS patterns

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| Python 3.14 | Programming language |
| FastAPI | Web framework |
| PostgreSQL | Database |
| SQLAlchemy | ORM |
| Alembic | Migrations |
| PyJWT | Authentication |
| bcrypt | Password hashing |
| Docker | Containerization |
| Uvicorn | Server |

---

## ⚙️ How To Run

### Without Docker:
```bash
git clone https://github.com/sivamani151dev-cell/saas-boilerplate.git
cd saas-boilerplate
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# Setup .env file
python -m alembic upgrade head
uvicorn app.main:app --reload
```

### With Docker:
```bash
docker-compose up --build
```

---

## 🔐 Environment Variables

Create `.env` file:
```bash
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/saas_boilerplate
SECRET_KEY=yoursecretkey
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```
---

## 📡 API Endpoints

### Authentication
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register` | Register | ❌ |
| POST | `/auth/login` | Login | ❌ |

### Organizations
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/organizations/` | Create organization | ✅ |
| GET | `/organizations/mine` | My organizations | ✅ |
| GET | `/organizations/{slug}` | Get organization | ✅ |
| PUT | `/organizations/{slug}` | Update organization | ✅ Owner only |

### Memberships
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/organizations/{slug}/invite` | Invite user | ✅ Owner/Admin |
| GET | `/organizations/{slug}/members` | List members | ✅ |
| DELETE | `/organizations/{slug}/members/{id}` | Remove member | ✅ Owner |

### Projects
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/projects/` | Create project | ✅ |
| GET | `/projects/?org_id=1` | Get projects | ✅ |
| PUT | `/projects/{id}` | Update project | ✅ |
| DELETE | `/projects/{id}` | Delete project | ✅ |

### Tasks
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/tasks/` | Create task | ✅ |
| GET | `/tasks/?project_id=1` | Get tasks | ✅ |
| PUT | `/tasks/{id}` | Update task | ✅ |
| DELETE | `/tasks/{id}` | Delete task | ✅ |

### API Keys
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/apikeys/?org_id=1` | Generate API key | ✅ Owner/Admin |
| GET | `/apikeys/?org_id=1` | List API keys | ✅ |
| DELETE | `/apikeys/{id}` | Revoke API key | ✅ Owner/Admin |

---

## 👥 Role Permissions

| Action | Owner | Admin | Member |
|--------|-------|-------|--------|
| Update organization | ✅ | ❌ | ❌ |
| Invite members | ✅ | ✅ | ❌ |
| Remove members | ✅ | ❌ | ❌ |
| Create projects | ✅ | ✅ | ✅ |
| Create tasks | ✅ | ✅ | ✅ |
| Generate API keys | ✅ | ✅ | ❌ |
| Revoke API keys | ✅ | ✅ | ❌ |

---

## 📊 Database Schema

![ER Diagram](docs/er_diagram.png)

---

## 📸 Screenshots

![Swagger UI](docs/swagger_overview.png)

---

## 🚀 Live Demo

**API Docs:** [https://saas-boilerplate-btpr.onrender.com/docs](https://saas-boilerplate-btpr.onrender.com/docs)

## 📬 Postman Collection

Import `docs/saas_boilerplate.postman_collection.json` into Postman to test all endpoints instantly!

---

## 📁 Project Structure

saas-boilerplate/
├── app/
│ ├── main.py
│ ├── database.py
│ ├── auth.py
│ ├── models/
│ │ ├── user.py
│ │ ├── organization.py
│ │ ├── membership.py
│ │ ├── project.py
│ │ ├── task.py
│ │ └── apikey.py
│ ├── schemas/
│ │ ├── user.py
│ │ ├── organization.py
│ │ ├── membership.py
│ │ ├── project.py
│ │ ├── task.py
│ │ └── apikey.py
│ └── routers/
│ ├── auth.py
│ ├── organizations.py
│ ├── memberships.py
│ ├── projects.py
│ ├── tasks.py
│ └── apikeys.py
├── alembic/
├── docs/
│ ├── er_diagram.png
│ |── swagger_overview.png
│ |── swagger_overview2.png
| └── saas_boilerplate.postman_Collection.json
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── requirements.txt
└── README.md

---

## 🎯 Project Type
Portfolio Project — production-ready multi-tenant SaaS boilerplate demonstrating enterprise-level architecture patterns.

---

## 💡 Use Cases

This boilerplate is perfect for building:
- Project management tools (like Jira/Trello)
- CRM systems for multiple businesses
- HR management platforms
- Any B2B SaaS application