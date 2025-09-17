# BAI Funds Financial Analytics Dashboard - Complete Project

A modern, interactive web dashboard for the BAI Funds's financial analysis system, optimized with Docker multi-stage builds and BuildKit.

![BAI Funds Logo](frontend/src/assets/BAI-Funds-Logo-LightMode.png)

## Project Structure

```
BAI-Funds-Dashboard/
├── README.md                    # This file
├── SETUP_INSTRUCTIONS.md        # Detailed setup guide
├── docker-compose.yml           # Docker Compose configuration
├── Dockerfile                   # Root multi-stage Dockerfile
├── .dockerignore                # Docker build exclusions
├── frontend/                    # React.js frontend application
│   ├── src/
│   │   ├── components/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── public/
│   ├── package.json
│   ├── vite.config.js
│   ├── Dockerfile              # Frontend-optimized Dockerfile
│   └── .dockerignore           # Frontend-specific exclusions
├── backend/                     # Flask backend application
│   ├── src/
│   │   ├── main.py
│   │   ├── financial_analysis.py
│   │   ├── analytical_utils.py
│   │   ├── data_utils.py
│   │   └── original_analysis.py
│   ├── requirements.txt
│   ├── uploads/                 # File upload directory
│   ├── data/                    # Data storage directory
│   ├── Dockerfile              # Backend-optimized Dockerfile
│   └── .dockerignore           # Backend-specific exclusions
└── docs/                        # Documentation
    ├── API_DOCUMENTATION.md
    └── DEPLOYMENT_GUIDE.md
```

## Quick Start with Docker (Recommended)

### Prerequisites
- Docker 20.10+ with BuildKit enabled
- Docker Compose 2.0+

### 1. Start the Application
```bash
# Enable BuildKit for optimal performance
export DOCKER_BUILDKIT=1  # Linux/Mac
# Windows: Set in Docker Desktop settings

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

## Running the Application (Important Notes)

### Do NOT Rebuild Every Time

Using:

```bash
docker-compose up -d --build
```

(or `docker compose up -d --build`)
forces a rebuild of the Docker images. This re-runs the slow `npm install` step for the frontend and can take 10+ minutes even if nothing has changed.

**Correct usage (normal start):**

```bash
docker-compose up -d
```

This starts the existing containers without rebuilding.

### When to Rebuild

Only rebuild when dependencies change (for example, you edited `frontend/package.json` or `backend/requirements.txt`).

Rebuild just the service you need:

```bash
docker-compose build frontend
docker-compose up -d frontend
```

or

```bash
docker-compose build backend
docker-compose up -d backend
```

### Confirming Services Are Running

* **Frontend (UI):**
  [http://localhost](http://localhost) (served on port 80)
  Container name: `bai-funds-financial-frontend`

* **Backend (API):**
  [http://localhost:5000/api/health](http://localhost:5000/api/health) (should return `{"status":"healthy" ...}`)
  Container name: `bai-funds-financial-backend`

Check status:

```bash
docker ps
```

You should see both containers "Up" with ports `0.0.0.0:80->80` and `0.0.0.0:5000->5000`.

### Common Pitfall

If you see `Building ... npm install` for a long time but the app is already running, it means you mistakenly used `--build`. Just stop it (`CTRL+C`) and run:

```bash
docker-compose up -d
```

### 2. Access the Dashboard
- **Frontend**: http://localhost:80
- **Backend API**: http://localhost:5000/api/health

### 3. Stop the Application
```bash
docker-compose down
```

## Alternative: Manual Setup

### Prerequisites
- Python 3.11 or higher
- Node.js 18 or higher
- npm or yarn

### 1. Backend Setup (Flask API)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```
Backend will run on: http://localhost:5000

### 2. Frontend Setup (React Dashboard)
```bash
cd frontend
npm install
npm run dev
```
Frontend will run on: http://localhost:5173

## Docker Features

### 🚀 **Optimized Multi-Stage Builds**
- **Frontend**: Separate dependency and build stages with npm cache mounts
- **Backend**: Optimized Python dependency installation with pip cache mounts
- **Production**: Minimal runtime images with only necessary components

### 🔧 **BuildKit Integration**
- **Cache Mounts**: Persistent dependency caching across builds
- **Parallel Builds**: Faster multi-service builds
- **Inline Caching**: Optimized layer reuse

### 📦 **Smart Layer Caching**
- Dependencies installed before source code
- Build artifacts separated from runtime
- Minimal rebuilds on code changes

## Features

- **Portfolio Overview**: Real-time portfolio metrics and summary
- **Factor Analysis**: Interactive factor loading analysis with sensitivity controls
- **Asset Allocation**: Detailed asset class breakdown with performance attribution
- **Risk Metrics**: Comprehensive risk assessment and volatility analysis
- **Performance Attribution**: Historical performance analysis
- **Data Upload**: Secure file upload for Excel/CSV financial data
- **Dark/Light Mode**: Professional UI with theme switching
- **Export Reports**: Generate and download comprehensive reports

## Technology Stack

### Frontend
- React 18 with Vite
- Recharts for financial visualizations
- Tailwind CSS for styling
- Lucide React for icons

### Backend
- Flask web framework
- Pandas for data analysis
- NumPy for numerical computing
- Scikit-learn for factor analysis
- Statsmodels for statistical modeling

### Infrastructure
- **Docker**: Containerized deployment
- **Nginx**: Production web server
- **BuildKit**: Advanced Docker builds
- **Multi-stage**: Optimized image layers

## Development

### Docker Development
```bash
# Start development environment
docker-compose up -d

# View logs
docker-compose logs -f frontend
docker-compose logs -f backend

# Rebuild after changes
docker-compose build --no-cache
docker-compose up -d

# Stop services
docker-compose down
```

### Local Development
```bash
# Frontend
cd frontend
npm run dev          # Start development server
npm run build        # Build for production
npm run preview      # Preview production build

# Backend
cd backend
source venv/bin/activate
python src/main.py   # Start Flask development server
```

### API Testing
The backend provides a REST API. Test endpoints:
- Health check: http://localhost:5000/api/health
- Portfolio overview: http://localhost:5000/api/portfolio/overview
- Factor analysis: http://localhost:5000/api/factor/analysis

## File Upload

The dashboard supports uploading financial data files:
- Supported formats: Excel (.xlsx, .xls) and CSV (.csv)
- Maximum file size: 50MB
- Expected files: CMA data, factor definitions, macro data

## Troubleshooting

### Docker Issues

1. **BuildKit not enabled**:
   ```bash
   export DOCKER_BUILDKIT=1
   # Windows: Enable in Docker Desktop settings
   ```

2. **Port conflicts**:
   ```bash
   # Check what's using ports 80/5000
   docker-compose ps
   # Or change ports in docker-compose.yml
   ```

3. **Cache issues**:
   ```bash
   # Clear Docker build cache
   docker builder prune
   # Rebuild without cache
   docker-compose build --no-cache
   ```

### Common Issues

1. **Port already in use**:
   - Backend: Change port in `docker-compose.yml`
   - Frontend: Nginx will use port 80 by default

2. **Module not found errors**:
   - Backend: Ensure Docker build completed successfully
   - Frontend: Check if node_modules were copied correctly

3. **CORS errors**:
   - The backend is configured with CORS enabled for local development

### Getting Help
- Check the detailed setup instructions in `SETUP_INSTRUCTIONS.md`
- Review deployment guide in `docs/DEPLOYMENT_GUIDE.md`
- Check Docker logs: `docker-compose logs -f`
- Check browser console for frontend errors

## License

This project is proprietary software owned by the BAI Funds. All rights reserved.

## Contact

For technical support and questions, contact the BAI Funds IT team.

