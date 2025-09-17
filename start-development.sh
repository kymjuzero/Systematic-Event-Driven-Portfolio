#!/bin/bash

echo "Starting BAI Funds Financial Analytics Dashboard..."
echo

# Function to check if a port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        echo "Port $1 is already in use. Please stop the service using that port."
        return 1
    fi
    return 0
}

# Check if required ports are available
if ! check_port 5000; then
    echo "Backend port 5000 is in use. Please stop the service and try again."
    exit 1
fi

if ! check_port 5173; then
    echo "Frontend port 5173 is in use. This is usually fine as Vite will use the next available port."
fi

# Start backend in background
echo "Starting Backend (Flask API)..."
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment and install dependencies
source venv/bin/activate
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Start Flask server in background
echo "Starting Flask server on port 5000..."
python src/main.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Check if backend started successfully
if ! curl -s http://localhost:5000/api/health > /dev/null; then
    echo "Backend failed to start. Check the terminal output for errors."
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

echo "Backend started successfully!"

# Start frontend
cd ../frontend
echo "Starting Frontend (React Dashboard)..."

# Install npm dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
fi

# Start Vite development server
echo "Starting Vite development server..."
npm run dev &
FRONTEND_PID=$!

echo
echo "Both services are starting..."
echo "Backend is available at: http://localhost:5000"
echo "Frontend will be available at: http://localhost:5173 (or next available port)"
echo
echo "Press Ctrl+C to stop both services"

# Function to cleanup on exit
cleanup() {
    echo
    echo "Stopping services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "Services stopped."
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup INT TERM

# Wait for user to stop
wait

