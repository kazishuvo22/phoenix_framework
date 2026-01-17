# 📁 Phoenix Framework - Project & Module Structure

## ✅ Project Creation - Always in `src/` Directory

### Command
```bash
job-server new-project my-project
```

### What Happens
- ✅ Creates `src/` directory if it doesn't exist
- ✅ Creates project inside: `src/my-project/`
- ✅ All project files go inside `src/my-project/`

### Directory Structure
```
workspace/
├── src/
│   ├── my-project/          # ← Your project here
│   │   ├── modules/
│   │   ├── tests/
│   │   ├── docs/
│   │   ├── settings.toml
│   │   ├── pyproject.toml
│   │   ├── Makefile
│   │   ├── .gitignore
│   │   ├── .env.example
│   │   ├── Dockerfile
│   │   ├── docker-compose.yml
│   │   └── README.md
│   │
│   └── another-project/     # ← Multiple projects supported
│       ├── modules/
│       └── ...
│
└── packages/                # Framework packages (if developing framework)
    ├── core/
    ├── api/
    └── cli/
```

---

## 📦 Module Creation - Auto-Detection

### Command
```bash
job-server new-module analytics
```

### Behavior

#### **Scenario 1: Inside a Project Directory**
```bash
cd src/my-project
job-server new-module analytics

# Creates: src/my-project/modules/analytics/
```

#### **Scenario 2: From Workspace Root (Single Project)**
```bash
# workspace/
#   src/
#     my-project/

job-server new-module analytics

# Detects project and asks:
# 📁 Phoenix project detected: my-project
#    Path: src/my-project
#    Create module in this project? [Y/n]

# Creates: src/my-project/modules/analytics/
```

#### **Scenario 3: Multiple Projects**
```bash
# workspace/
#   src/
#     project-a/
#     project-b/

job-server new-module analytics

# Shows menu:
# 📁 Multiple Phoenix projects detected:
#   1. project-a (src/project-a)
#   2. project-b (src/project-b)
#   0. Create in current directory (no project)
# Select project (number): 1

# Creates: src/project-a/modules/analytics/
```

#### **Scenario 4: Specify Project Explicitly**
```bash
job-server new-module analytics --project my-project

# Creates: src/my-project/modules/analytics/
```

---

## 🎯 Complete Workflow

### 1. Create Project
```bash
# From workspace root
job-server new-project my-saas-app
```

**Output:**
```
✅ Project 'my-saas-app' created successfully!

📋 What was created:
  • Project location: src/my-saas-app/
  • Configuration: settings.toml
  • Build file: Makefile
  • Package file: pyproject.toml
  • Environment: .env.example
  • Git ignore: .gitignore
  • Docker: Dockerfile & .dockerignore
  • Docker Compose: docker-compose.yml
  • Sample module: modules/hello-world/

📦 Next steps:

  1. Enter project directory:
     cd src/my-saas-app

  2. Setup environment:
     make setup
     source .venv/bin/activate

  3. Install packages:
     make install
```

### 2. Enter Project
```bash
cd src/my-saas-app
```

### 3. Setup
```bash
make setup
source .venv/bin/activate
make install
```

### 4. Start Services
```bash
# Option A: Docker Compose
docker-compose up -d

# Option B: Manual
docker run -d -p 6379:6379 redis:alpine
```

### 5. Start Worker & API
```bash
# Terminal 1
make worker

# Terminal 2
make api
```

### 6. Create Modules
```bash
# From inside project
job-server new-module user-management --api --migrations
job-server new-module analytics --api --cli --migrations
job-server new-module email-service --no-api --no-cli

# Or from workspace root with --project flag
cd ../..
job-server new-module payment --project my-saas-app
```

### 7. Final Structure
```
workspace/
├── src/
│   └── my-saas-app/
│       ├── modules/
│       │   ├── hello-world/
│       │   ├── user-management/
│       │   ├── analytics/
│       │   ├── email-service/
│       │   └── payment/
│       ├── tests/
│       ├── docs/
│       ├── settings.toml
│       ├── pyproject.toml
│       ├── Makefile
│       └── ...
└── ...
```

---

## 🔄 Multi-Project Workspace

### Structure
```
workspace/
├── src/
│   ├── user-service/         # Microservice 1
│   │   ├── modules/
│   │   │   ├── auth/
│   │   │   └── profile/
│   │   └── settings.toml
│   │
│   ├── payment-service/      # Microservice 2
│   │   ├── modules/
│   │   │   ├── billing/
│   │   │   └── invoice/
│   │   └── settings.toml
│   │
│   └── analytics-service/    # Microservice 3
│       ├── modules/
│       │   ├── tracking/
│       │   └── reports/
│       └── settings.toml
│
└── shared-packages/          # (Optional) Shared utilities
```

### Creating Projects
```bash
# Create multiple projects
job-server new-project user-service
job-server new-project payment-service
job-server new-project analytics-service

# All created in src/ directory
```

### Creating Modules in Specific Projects
```bash
# Interactive - select project
job-server new-module billing

# Or specify project
job-server new-module billing --project payment-service

# Or work from inside project
cd src/payment-service
job-server new-module billing
```

---

## 💡 Key Points

### ✅ Projects
- **Always created in**: `src/<project-name>/`
- **Never created in**: workspace root
- **Benefit**: Clean separation, multiple projects supported

### ✅ Modules
- **Auto-detected**: Finds projects in `src/`
- **Smart selection**: Prompts if multiple projects
- **Explicit option**: Use `--project` flag to specify
- **Fallback**: Can create in current directory if no project

### ✅ Best Practices
1. **One project per service/application**
2. **Multiple modules per project**
3. **Keep projects in `src/` directory**
4. **Use meaningful project names**
5. **Group related modules in same project**

---

## 🛠️ Common Commands

### Project Commands
```bash
# Create project
job-server new-project my-project

# Enter project
cd src/my-project

# Setup
make setup
source .venv/bin/activate
make install

# Start services
make worker
make api
```

### Module Commands
```bash
# From inside project
job-server new-module my-module

# From workspace root
job-server new-module my-module --project target-project

# With options
job-server new-module my-module --cli --api --migrations
```

---

## 📚 File Locations

### Project Files
```
src/my-project/
├── modules/              # All modules here
├── tests/                # Integration tests
├── docs/                 # Project docs
├── settings.toml         # Project config
├── pyproject.toml        # Project metadata
├── Makefile              # Tasks
├── .env.example          # Env template
├── .gitignore            # Git ignore
├── Dockerfile            # Docker build
├── docker-compose.yml    # Docker compose
└── README.md             # Project README
```

### Module Files
```
src/my-project/modules/my-module/
├── my_module/
│   ├── __init__.py       # Auto-registration
│   ├── jobs.py           # Jobs (always)
│   ├── api.py            # API (optional)
│   ├── cli.py            # CLI (optional)
│   └── models.py         # Models (optional)
├── migrations/           # Alembic (optional)
├── tests/                # Module tests
├── settings.toml         # Module config
├── pyproject.toml        # Module metadata
├── .gitignore            # Module gitignore
└── README.md             # Module README
```

---

## ✅ Summary

| Aspect | Behavior |
|--------|----------|
| **Project Location** | Always `src/<project-name>/` |
| **Module Location** | Always `<project>/modules/<module-name>/` |
| **Multi-Project** | Supported in `src/` directory |
| **Auto-Detection** | Finds projects automatically |
| **Explicit Project** | Use `--project` flag |
| **Workspace Root** | Never cluttered with projects |

**Clean, organized, scalable! 🚀**
