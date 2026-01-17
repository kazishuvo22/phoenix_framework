# 🚀 Quick Start Guide

Get Phoenix Framework up and running in 5 minutes!

## Prerequisites

- Python 3.10+
- Docker (for Redis/databases)
- Git

## 🎯 Quick Start (Local Development)

### 1. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/phoenix-framework.git
cd phoenix-framework

# Run setup script
chmod +x setup.sh
./setup.sh

# Activate virtual environment
source .venv/bin/activate
```

### 2. Start Redis

```bash
docker run -d --name phoenix-redis -p 6379:6379 redis:alpine
```

### 3. Create Your First Job

```bash
# Create a new job module
job-server new-module my-first-jobs

# Install the module
cd my-first-jobs
pip install -e .
cd ..
```

### 4. Start Services

**Terminal 1 - Worker:**
```bash
job-server worker
```

**Terminal 2 - API:**
```bash
job-server api
```

### 5. Test Your Setup

Visit http://localhost:8000/docs and try the API!

Or test via Python:
```python
from my_first_jobs.jobs import my_first_job

result = my_first_job.delay(name="Phoenix")
print(result.get(timeout=10))
```

---

## 🐳 Quick Start (Docker)

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/phoenix-framework.git
cd phoenix-framework
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit if needed
nano .env
```

### 3. Start All Services

```bash
# Using Make
make start

# OR using docker-compose directly
docker-compose up -d
```

### 4. Check Status

```bash
# View logs
docker-compose logs -f

# Check service status
docker-compose ps
```

### 5. Access Services

- **API Docs**: http://localhost:8000/docs
- **Flower (Monitoring)**: http://localhost:5555
- **Health Check**: http://localhost:8000/health

---

## 🎨 Using Make Commands

Phoenix includes a Makefile for common tasks:

```bash
# Show all available commands
make help

# Setup and install
make setup
make install

# Development
make worker      # Start worker
make api         # Start API
make dev         # Start dev environment with Docker

# Testing
make test        # Run all tests
make test-coverage  # Run with coverage

# Docker
make docker-build   # Build images
make docker-up      # Start containers
make docker-down    # Stop containers
make start          # Start all services
make stop           # Stop all services

# Utilities
make new-module name=my-module  # Create new job module
make show-config                # Show configuration
make clean                      # Clean temp files
```

---

## 📝 Example: Create a Custom Job

### 1. Create Module

```bash
make new-module name=analytics-jobs
cd analytics-jobs
```

### 2. Edit `analytics_jobs/jobs.py`

```python
from job_server_core.jobs.base_job import JobBase
from job_server_core.celery_app import celery_app
from job_server_core.config import settings

@celery_app.task(bind=True, base=JobBase, name="analyze_data")
async def analyze_data(self, dataset_id: str):
    """Analyze a dataset"""
    print(f"Analyzing dataset: {dataset_id}")
    
    # Your analysis logic here
    result = {
        "dataset_id": dataset_id,
        "status": "completed",
        "insights": ["insight1", "insight2"]
    }
    
    return result
```

### 3. Install and Test

```bash
# Install
pip install -e .

# Test in-process
cd ..
python << EOF
from job_server_core.testing.harness import JobRunner

runner = JobRunner()
result = runner.run_job_in_process(
    "analytics_jobs.jobs.analyze_data",
    dataset_id="ds-123"
)
print(result)
EOF
```

### 4. Trigger via API

```bash
# Restart worker to load new jobs
# Then trigger via API

curl -X POST http://localhost:8000/jobs/trigger \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "analyze_data",
    "kwargs": {"dataset_id": "ds-123"}
  }'
```

---

## 🔧 Common Issues

### Issue: `job-server` command not found

**Solution:**
```bash
source .venv/bin/activate
```

### Issue: Worker can't connect to Redis

**Solution:**
```bash
# Check if Redis is running
docker ps | grep redis

# Or start Redis
docker run -d -p 6379:6379 redis:alpine
```

### Issue: Job not discovered

**Solution:**
```bash
# Make sure your job module is installed
cd my-jobs
pip install -e .

# Verify entry points
pip show my-jobs

# Restart worker
```

### Issue: Import errors

**Solution:**
```bash
# Reinstall packages
uv pip install -e packages/core --force-reinstall
uv pip install -e packages/cli --force-reinstall
uv pip install -e packages/api --force-reinstall
```

---

## 📚 Next Steps

1. **Read the Full README**: See [README.md](README.md)
2. **Configure Databases**: Edit `settings.toml`
3. **Add More Jobs**: Create additional job modules
4. **Set Up Monitoring**: Use Flower at http://localhost:5555
5. **Deploy to Production**: See [Production Guide](docs/production.md)

---

## 🆘 Need Help?

- **Documentation**: Check the full README.md
- **Issues**: https://github.com/yourusername/phoenix-framework/issues
- **Discussions**: https://github.com/yourusername/phoenix-framework/discussions

---

**Happy coding with Phoenix! 🔥**
