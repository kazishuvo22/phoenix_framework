# nn_project

Phoenix Framework project for background job processing.

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Install dependencies
make setup
source .venv/bin/activate
make install
```

### 2. Start Services

```bash
# Start Redis (required for Celery)
docker run -d -p 6379:6379 redis:alpine

# Or use docker-compose (if included)
docker-compose up -d

# Start worker (Terminal 1)
make worker

# Start API (Terminal 2)
make api
```

### 3. Create Your First Module

```bash
make new-module name=analytics
cd modules/analytics
uv pip install -e .
cd ../..
```

## 📦 Project Structure

```
nn_project/
├── modules/              # Phoenix modules (jobs, APIs, etc.)
├── tests/                # Integration tests
├── docs/                 # Documentation
├── settings.toml         # Configuration
├── pyproject.toml        # Project metadata
├── Makefile              # Common tasks
└── .env.example          # Environment variables template
```

## 🛠️ Development

### Available Commands

```bash
make help              # Show all commands
make install           # Install all packages
make test              # Run tests
make worker            # Start Celery worker
make api               # Start FastAPI server
make new-module        # Create new module
make clean             # Clean temporary files
```

### Create a New Module

```bash
# Interactive mode
job-server new-module my-module

# With specific options
job-server new-module my-module --cli --api --migrations
```

## 🔧 Configuration

Edit `settings.toml` to configure:
- API settings (host, port)
- Celery broker (Redis)
- Shared datasources
- Custom application settings

## 📚 Documentation

- **Cross-Module Communication**: See project root `docs/CROSS_MODULE_COMMUNICATION.md`
- **Quick Reference**: See project root `docs/QUICK_REFERENCE_CROSS_MODULE.md`
- **Module Creation**: See project root `docs/NEW_MODULE_COMMAND.md`

## 🧪 Testing

```bash
# Run all tests
make test

# With coverage
make test-coverage
```

## 🐳 Docker

### Using Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Manual Docker

```bash
# Build image
docker build -t nn_project .

# Run worker
docker run nn_project worker

# Run API
docker run -p 8000:8000 nn_project api
```

## 🌐 API

Once the API is running, visit:
- **Swagger Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Registry**: http://localhost:8000/registry/modules

## 📊 Monitoring

The framework includes built-in Prometheus metrics:
- **Metrics Endpoint**: http://localhost:8000/metrics
- **Job Metrics**: http://localhost:8000/job-metrics

## 🤝 Contributing

1. Create a new module for your feature
2. Write tests
3. Ensure all tests pass
4. Submit for review

## 📝 License

[Your License Here]
