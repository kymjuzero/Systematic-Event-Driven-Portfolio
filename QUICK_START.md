# Quick Start Guide

## For Impatient Developers 🚀

### Option 1: Docker Deployment (Recommended)

**Prerequisites:**
- Docker Desktop running
- BuildKit enabled (automatic in Docker Desktop 4.0+)

**Start everything with one command:**
```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

**Access the Dashboard:**
- **Frontend**: http://localhost:80
- **Backend API**: http://localhost:5000/api/health

**Stop everything:**
```bash
docker-compose down
```

### Option 2: Automated Start (Legacy)

**Windows:**
```bash
# Double-click start-development.bat
# OR run in Command Prompt:
start-development.bat
```

**Mac/Linux:**
```bash
./start-development.sh
```

### Option 3: Manual Start (Development)

**Terminal 1 (Backend):**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm install
npm run dev
```

## What You Get

✅ **Portfolio Overview** - Real-time metrics and KPIs  
✅ **Factor Analysis** - Interactive factor loading with sensitivity controls  
✅ **Asset Allocation** - Detailed breakdown with performance attribution  
✅ **Risk Metrics** - Comprehensive risk assessment  
✅ **Performance Attribution** - Historical analysis  
✅ **Data Upload** - Excel/CSV file processing  
✅ **Dark/Light Mode** - Professional BAI Funds branding  
✅ **Docker Optimized** - Multi-stage builds with BuildKit  
✅ **Production Ready** - Nginx frontend, optimized backend  

## Docker Benefits

🚀 **Faster Builds** - Cache mounts and multi-stage optimization  
📦 **Smaller Images** - Only runtime dependencies included  
🔄 **Easy Updates** - Rebuild and restart with one command  
🏗️ **Consistent Environment** - Same setup across all machines  

## Troubleshooting

**Docker not starting?**
```bash
# Check Docker status
docker --version
docker-compose --version

# Ensure Docker Desktop is running
# Check BuildKit is enabled
```

**Port conflicts?**
```bash
# Check what's using ports 80/5000
docker-compose ps

# Stop conflicting services
docker-compose down
```

**Build issues?**
```bash
# Clear cache and rebuild
docker-compose build --no-cache
docker-compose up -d
```

**Python/Node not found?** (for manual setup)
- Install Python 3.11+: https://python.org
- Install Node.js 18+: https://nodejs.org

**Still stuck?** Check `SETUP_INSTRUCTIONS.md` for detailed help.

## File Structure
```
BAI Funds-Financial-Dashboard-Complete/
├── docker-compose.yml           # Main deployment config
├── Dockerfile                   # Root multi-stage build
├── frontend/                    # React dashboard (port 80 via Nginx)
├── backend/                     # Flask API (port 5000)
├── docs/                       # Documentation
├── start-development.sh         # Auto-start script (Mac/Linux)
└── start-development.bat        # Auto-start script (Windows)
```

That's it! You should now have a fully functional financial analytics dashboard running in Docker. 🎉

