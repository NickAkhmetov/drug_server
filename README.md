# Drug Server

A Flask-based drug prediction server with Neo4j graph database backend.

## Prerequisites

- Python 3.14+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip
- Docker and Docker Compose (for containerized deployment)
- Neo4j database (included in Docker Compose setup)

## Environment Setup

The `setup.sh` script helps automate the below:

### 1. Install uv (Python Package Manager)

```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Configure Environment Variables

Copy the example environment file and edit it with your settings:

```bash
cp .env.example .env
```

Edit `.env` and set your configuration:

```bash
# Neo4j Database Configuration
NEO4J_URI=neo4j://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_secure_password
NEO4J_DATABASE=neo4j

# Flask Settings
FLASK_ENV=development
FLASK_DEBUG=true
SERVER_HOST=0.0.0.0
SERVER_PORT=5000

# ... (see .env.example for all options)
```

## Running Locally (Development)

### Option 1: Using Docker Compose (Recommended)

This is the easiest way to run the entire stack including Neo4j:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down
```

The application will be available at `http://localhost:5000`

Neo4j browser will be available at `http://localhost:7474`

### Option 2: Using uv (Without Docker)

If you have Neo4j running separately:

```bash
# Install dependencies
uv pip install -e .

# Run the application
python application.py
```

Or with custom settings:

```bash
python application.py --host 0.0.0.0 --port 5000 --debug
```

### Option 3: Using Traditional pip/venv

```bash
# Create virtual environment
python3.14 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# Run the application
python application.py
```

## Production Deployment

### Building Docker Image

```bash
# Build the image
docker build -t drug-server:latest .

# Run the container
docker run -d \
  -p 5000:5000 \
  --env-file .env \
  -v $(pwd)/build:/app/build:ro \
  -v $(pwd)/data:/app/data:ro \
  --name drug-server \
  drug-server:latest
```

### Using Docker Compose for Production

Edit `docker-compose.yml` to:

1. Set `FLASK_ENV=production`
2. Remove development volume mounts
3. Set strong passwords for Neo4j
4. Configure resource limits

Then deploy:

```bash
docker-compose -f docker-compose.yml up -d
```

## Directory Structure

```
.
├── api.py                  # REST API endpoints
├── application.py          # Flask application factory
├── config.py              # Configuration classes
├── database.py            # Neo4j database interface
├── utils.py               # Utility functions
├── vis.py                 # Static file serving blueprint
├── pyproject.toml         # Python dependencies (uv/pip)
├── Dockerfile             # Docker image definition
├── docker-compose.yml     # Multi-container setup
├── .env.example           # Environment variables template
├── build/                 # Frontend build files (mounted volume)
├── data/                  # Data files (mounted volume)
└── README.md              # This file
```

## API Endpoints

- `GET /hello` - Health check
- `GET /api/diseases` - Get all disease IDs
- `GET /api/attention_tree` - Get attention tree for disease/drug
- `GET /api/attention_pair` - Get attention trees for disease-drug pair
- `GET /api/drug_predictions` - Get predicted drugs for a disease
- `GET /api/link_pred` - Get prediction score for specific disease-drug pair

## Configuration

All configuration is managed through environment variables. See [.env.example](.env.example) for all available options.

Key configurations:

- **Neo4j Connection**: `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`
- **Server Settings**: `SERVER_HOST`, `SERVER_PORT`, `FLASK_DEBUG`
- **Database Limits**: `DB_ROOT_CHILDREN_LIMIT`, `DB_HOP1_CHILDREN_LIMIT`
- **Directory Paths**: `FRONTEND_BUILD_DIR`, `DATA_DIR`, `STATIC_DIR`

## Development

### Installing Development Dependencies

```bash
uv pip install -e ".[dev]"
```

### Code Formatting

```bash
# Format code with black
black .

# Lint with ruff
ruff check .
```

## Migration from Legacy Setup

If you're migrating from the old setup:

1. **Python Version**: Updated from 3.7 to 3.14
2. **Dependencies**: Migrated from `requirements.txt` to `pyproject.toml` with uv
3. **Configuration**: All hardcoded values moved to environment variables
4. **Neo4j Driver**: Updated from bolt:// to neo4j:// protocol
5. **Flask**: Updated from 1.1.2 to 3.x
6. **Deployment**: Moved from AWS Elastic Beanstalk to Docker containers

### Old AWS Elastic Beanstalk Commands (Deprecated)

The following commands are no longer needed with Docker deployment:

```bash
# OLD - Do not use
eb init -p python-3.6 drug-server --region us-east-2
eb create flask-env
eb deploy
```

## Troubleshooting

### Neo4j Connection Issues

If you get connection errors:

1. Check that Neo4j is running: `docker-compose ps`
2. Verify connection details in `.env`
3. Check Neo4j logs: `docker-compose logs neo4j`

### Port Already in Use

If port 5000 is already in use:

```bash
# Change port in .env
SERVER_PORT=8000

# Or pass as argument
python application.py --port 8000
```

### Module Import Errors

If you see import errors:

```bash
# Reinstall dependencies
uv pip install -e .
```

## License

See project documentation for license information.
