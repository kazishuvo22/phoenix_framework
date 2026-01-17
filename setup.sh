#!/bin/bash
# Phoenix Framework Setup Script

set -e

echo "🔥 Phoenix Framework Setup"
echo "=========================="
echo ""

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✓ Python version: $PYTHON_VERSION"

# Check for uv
if ! command -v uv &> /dev/null; then
    echo "📦 uv not found. Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
else
    echo "✓ uv is installed"
fi

# Clean existing virtual environment
if [ -d ".venv" ]; then
    echo "♻️  Removing existing virtual environment..."
    rm -rf .venv
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
uv venv

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source .venv/bin/activate

# Install workspace packages
echo "📥 Installing Phoenix packages..."
uv pip install -e .
# Install test dependencies
echo "🧪 Installing test dependencies..."
uv pip install -e ".[test,dev]"

# Verify installation
echo ""
echo "🔍 Verifying installation..."
python -c "from job_server_core.config import settings; print('✓ Core package installed')"
python -c "from job_server_cli.main import app; print('✓ CLI package installed')"
python -c "from job_server_api.main import app; print('✓ API package installed')"

# Check if job-server command is available
if command -v job-server &> /dev/null; then
    echo "✓ job-server CLI is available"
else
    echo "⚠️  job-server command not found in PATH"
    echo "   Try: source .venv/bin/activate"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📋 Next Steps:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Activate the virtual environment:"
echo "   source .venv/bin/activate"
echo ""
echo "2. Start Redis:"
echo "   docker run -d -p 6379:6379 redis:alpine"
echo "   # OR with docker-compose:"
echo "   docker-compose up -d redis"
echo ""
echo "3. Create your first job module:"
echo "   job-server new-module my-jobs"
echo "   cd my-jobs"
echo "   pip install -e ."
echo "   cd .."
echo ""
echo "4. Start the worker (in one terminal):"
echo "   job-server worker"
echo ""
echo "5. Start the API (in another terminal):"
echo "   job-server api"
echo ""
echo "6. Visit the API docs:"
echo "   http://localhost:8000/docs"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🐳 Docker Quick Start:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "   docker-compose up -d"
echo "   docker-compose logs -f worker"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
