#!/bin/bash
# Install all Phoenix Framework packages

set -e

echo "🚀 Installing Phoenix Framework packages..."
echo ""

# Install in editable mode with all dependencies
uv pip install -e ".[all,dev,test]"

echo ""
echo "✅ Phoenix Framework installed successfully!"
echo ""
echo "📦 Installed packages:"
echo "  • job-server-core - Core framework"
echo "  • job-server-api  - FastAPI server"
echo "  • job-server-cli  - CLI tools"
echo ""
echo "🔧 Next steps:"
echo "  1. Create a new project:    phoenix new-project my-project"
echo "  2. Create a module:         phoenix new-module analytics"
echo "  3. Start worker:            phoenix worker"
echo "  4. Start API:               phoenix api"
echo ""
