#!/bin/bash
# Setup script for Drug Server

set -e  # Exit on error

echo "=========================================="
echo "Drug Server Setup"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and set your Neo4j password!"
    echo "   Run: nano .env"
    echo ""
else
    echo "✓ .env file already exists"
    echo ""
fi

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "⚠️  uv is not installed"
    echo ""
    echo "Install uv with one of these commands:"
    echo "  macOS/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo "  Windows: powershell -c \"irm https://astral.sh/uv/install.ps1 | iex\""
    echo ""
    echo "Or install dependencies with pip:"
    echo "  pip install -e ."
    echo ""
else
    echo "✓ uv is installed"
    echo ""
    
    echo "Installing dependencies with uv..."
    uv pip install -e .
    echo "✓ Dependencies installed"
    echo ""
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker is not installed"
    echo "   Visit: https://docs.docker.com/get-docker/"
    echo ""
else
    echo "✓ Docker is installed"
    
    # Check if Docker Compose is available
    if docker compose version &> /dev/null; then
        echo "✓ Docker Compose is installed"
        echo ""
    else
        echo "⚠️  Docker Compose is not available"
        echo ""
    fi
fi

# Check if required directories exist
echo "Checking required directories..."
for dir in build data build/static; do
    if [ ! -d "$dir" ]; then
        echo "⚠️  Directory missing: $dir"
        echo "   Creating placeholder directory..."
        mkdir -p "$dir"
        echo "   ✓ Created $dir"
    else
        echo "✓ $dir exists"
    fi
done
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Edit .env file with your configuration:"
echo "   nano .env"
echo ""
echo "2. Start the services with Docker:"
echo "   docker compose up -d"
echo ""
echo "3. Check the logs:"
echo "   docker compose logs -f"
echo ""
echo "4. Access the application:"
echo "   App: http://localhost:5000"
echo "   Neo4j Browser: http://localhost:7474"
echo ""
echo "For more help, see:"
echo "  - README.md - Full documentation"
echo "  - MIGRATION.md - Migration from old setup"
echo "  - DOCKER.md - Docker command reference"
echo ""
