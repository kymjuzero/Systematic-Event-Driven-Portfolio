# BAI Funds Financial Analytics Dashboard - Setup Instructions

## Prerequisites

Before setting up the project, ensure you have the following installed on your system:

### Required Software

1. **Docker 20.10 or higher** (Recommended)
   - Download from: https://www.docker.com/products/docker-desktop/
   - Verify installation: `docker --version`
   - Ensure BuildKit is enabled (automatic in Docker Desktop 4.0+)

2. **Docker Compose 2.0 or higher**
   - Verify installation: `docker-compose --version`

### Alternative: Manual Setup Requirements

1. **Python 3.11 or higher**
   - Download from: https://www.python.org/downloads/
   - Verify installation: `python --version` or `python3 --version`

2. **Node.js 18 or higher**
   - Download from: https://nodejs.org/
   - Verify installation: `node --version`

3. **npm (comes with Node.js)**
   - Verify installation: `npm --version`

### Optional but Recommended

- **Git** (for version control): https://git-scm.com/
- **VS Code** (code editor): https://code.visualstudio.com/

## Quick Start with Docker (Recommended)

### Step 1: Verify Docker Installation
```bash
# Check Docker version
docker --version

# Check Docker Compose version
docker-compose --version

# Ensure Docker daemon is running
docker info
```

### Step 2: Start the Application
```bash
# Navigate to project directory
cd path/to/BAI Funds-Financial-Dashboard-Complete

# Start all services
docker-compose up -d

# Check service status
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

### Step 3: Access the Dashboard
- **Frontend Dashboard**: http://localhost:80
- **Backend API**: http://localhost:5000/api/health

### Step 4: Stop the Application
```bash
# Stop all services
docker-compose down

# Remove containers and networks
docker-compose down --remove-orphans
```

## Manual Setup (Alternative)

### Step 1: Download and Extract Project

1. Download the complete project folder
2. Extract to your desired location (e.g., `C:\Projects\` on Windows or `~/Projects/` on Mac/Linux)
3. Open terminal/command prompt and navigate to the project folder:
   ```bash
   cd path/to/BAI Funds-Financial-Dashboard-Complete
   ```

### Step 2: Backend Setup (Flask API)

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create Python virtual environment**:
   ```bash
   # On Windows
   python -m venv venv
   
   # On Mac/Linux
   python3 -m venv venv
   ```

3. **Activate virtual environment**:
   ```bash
   # On Windows
   venv\Scripts\activate
   
   # On Mac/Linux
   source venv/bin/activate
   ```
   
   You should see `(venv)` in your terminal prompt when activated.

4. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   
   This will install all required packages including Flask, pandas, numpy, etc.

5. **Test backend installation**:
   ```bash
   python src/main.py
   ```
   
   You should see output like:
   ```
   Starting BAI Funds Financial Analytics Dashboard Backend...
   Server running on http://0.0.0.0:5000
   * Running on http://127.0.0.1:5000
   ```

6. **Verify backend is working**:
   - Open browser and go to: http://localhost:5000/api/health
   - You should see: `{"status":"healthy","timestamp":"2007-12-31 00:00:00","version":"1.0.0"}`

7. **Keep backend running** and open a new terminal for frontend setup.

### Step 3: Frontend Setup (React Dashboard)

1. **Open new terminal** and navigate to frontend directory:
   ```bash
   cd path/to/BAI Funds-Financial-Dashboard-Complete/frontend
   ```

2. **Install Node.js dependencies**:
   ```bash
   npm install
   ```
   
   This will install React, Vite, Recharts, and other frontend dependencies.

3. **Start development server**:
   ```bash
   npm run dev
   ```
   
   You should see output like:
   ```
   VITE v4.x.x ready in xxx ms
   ➜ Local: http://localhost:5173/
   ➜ Network: use --host to expose
   ```

4. **Verify frontend is working**:
   - Open browser and go to: http://localhost:5173
   - You should see the BAI Funds Financial Dashboard

## Docker Development Workflow

### Building and Rebuilding
```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build frontend
docker-compose build backend

# Rebuild without cache
docker-compose build --no-cache

# Build and start
docker-compose up --build
```

### Managing Services
```bash
# Start specific service
docker-compose up -d frontend

# Stop specific service
docker-compose stop backend

# Restart specific service
docker-compose restart frontend

# View service logs
docker-compose logs frontend
docker-compose logs backend
```

### Development with Volume Mounts
For development with live code changes, you can modify `docker-compose.yml` to mount source code:

```yaml
services:
  frontend:
    volumes:
      - ./frontend:/app
      - /app/node_modules  # Preserve container node_modules
    environment:
      - NODE_ENV=development
  
  backend:
    volumes:
      - ./backend:/app
    environment:
      - FLASK_ENV=development
      - FLASK_DEBUG=true
```

### Debugging Docker Issues
```bash
# Check container status
docker-compose ps

# Inspect container
docker-compose exec backend bash
docker-compose exec frontend sh

# View resource usage
docker stats

# Check Docker system info
docker system df
docker system prune
```

## Environment Configuration

### Docker Environment Variables
Create a `.env` file in the root directory:

```bash
# Application Configuration
FLASK_ENV=production
FLASK_DEBUG=false
PORT=5000

# Security Configuration
SECRET_KEY=your-secret-key-here

# File Upload Configuration
MAX_CONTENT_LENGTH=52428800  # 50MB
UPLOAD_FOLDER=/app/uploads
```

### Manual Setup Environment Variables
For manual setup, create `.env` files in respective directories:

**Backend (.env):**
```bash
FLASK_ENV=development
FLASK_DEBUG=true
PORT=5000
SECRET_KEY=dev-secret-key
```

**Frontend (.env.local):**
```bash
VITE_API_BASE_URL=http://localhost:5000
VITE_APP_TITLE=BAI Funds Financial Dashboard
```

## Troubleshooting

### Docker Issues

1. **BuildKit not enabled**:
   ```bash
   # Linux/Mac
   export DOCKER_BUILDKIT=1
   
   # Windows: Enable in Docker Desktop settings
   # Settings > Docker Engine > Add "experimental": true
   ```

2. **Port conflicts**:
   ```bash
   # Check what's using ports 80/5000
   lsof -i :80    # Mac/Linux
   netstat -ano | findstr :80  # Windows
   
   # Change ports in docker-compose.yml
   ports:
     - "8080:80"      # Frontend on 8080
     - "5001:5000"    # Backend on 5001
   ```

3. **Permission issues**:
   ```bash
   # Fix file permissions
   chmod -R 755 frontend/
   chmod -R 755 backend/
   
   # Fix Docker permissions (Linux)
   sudo usermod -aG docker $USER
   ```

4. **Cache issues**:
   ```bash
   # Clear Docker build cache
   docker builder prune
   
   # Remove all unused Docker resources
   docker system prune -a
   ```

### Manual Setup Issues

1. **Python virtual environment not activating**:
   ```bash
   # Windows
   venv\Scripts\activate.bat
   
   # Mac/Linux
   source venv/bin/activate
   ```

2. **npm install failing**:
   ```bash
   # Clear npm cache
   npm cache clean --force
   
   # Delete node_modules and reinstall
   rm -rf node_modules package-lock.json
   npm install
   ```

3. **Module not found errors**:
   - Backend: Ensure virtual environment is activated
   - Frontend: Ensure `npm install` completed successfully

### Common Issues

1. **CORS errors**:
   - Backend has CORS enabled for development
   - Check if backend is running on correct port

2. **File upload issues**:
   - Ensure upload directories exist and have correct permissions
   - Check file size limits in configuration

3. **Database connection errors**:
   - Currently using file-based storage
   - Check if data directories exist and are writable

## Performance Optimization

### Docker Optimizations
- **BuildKit**: Enabled by default for faster builds
- **Multi-stage builds**: Separate build and runtime stages
- **Cache mounts**: Persistent dependency caching
- **Layer optimization**: Minimal rebuilds on code changes

### Manual Setup Optimizations
- **Python**: Use virtual environments for dependency isolation
- **Node.js**: Use npm ci for production installs
- **Development**: Enable hot reloading for faster development

## Next Steps

After successful setup:

1. **Explore the Dashboard**: Navigate through different sections
2. **Upload Sample Data**: Test file upload functionality
3. **Review API**: Test backend endpoints
4. **Customize**: Modify configuration and styling
5. **Deploy**: Use Docker for production deployment

## Getting Help

- **Documentation**: Check README.md and docs/ directory
- **Docker Issues**: Check Docker logs and status
- **API Issues**: Test health endpoint and review logs
- **Frontend Issues**: Check browser console and network tab

## Support

For technical support and questions:
- Check troubleshooting section above
- Review Docker and application logs
- Contact BAI Funds IT team for assistance

## Docker Build Optimization

### Fast Frontend Builds (Do NOT rebuild unnecessarily)

**Symptoms:** `docker compose up -d --build` takes minutes, stuck at `npm install`.

**Root cause:** The Dockerfile installs NPM deps after copying the full source, so any code change invalidates the cache and re-runs `npm install`. Using `--build` forces this every time.

**Correct workflow**
- Start without rebuilding:
  ```bash
  docker compose up -d
  ```

- Rebuild **only** when dependencies or build assets change:

  ```bash
  docker compose build frontend
  docker compose up -d frontend
  ```

**Dockerfile pattern (required)**
Copy lockfiles first and use `pnpm ci`:

```dockerfile
FROM node:20-alpine AS deps
WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN --mount=type=cache,target=/root/.pnpm-store \
    pnpm install --frozen-lockfile --no-audit --no-fund

FROM node:20-alpine AS build
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY --from=deps /app/package.json ./
COPY . .
RUN pnpm run build

FROM nginx:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
```

**.dockerignore (required)**

```
# Dependencies and build artifacts
node_modules
dist
.vite
.next
coverage

# Git and version control
.git
*.log
.env*

# OS and IDE files
.DS_Store
.vscode
.idea
```

**Windows notes**

* Avoid running builds from a OneDrive-synced path; use a normal local path or WSL2 for best performance.
* Expect the **first** build to be slow. Subsequent builds should be fast and show `CACHED` for the deps step.

**Sanity check**
Run:

```bash
docker compose build --progress=plain frontend
```

If you didn't change `frontend/package*.json` or `frontend/pnpm-lock.yaml`, the deps step should be cached and complete quickly.

