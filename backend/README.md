# BAI Funds Financial Analytics Dashboard - Backend

Flask-based REST API for the BAI Funds Financial Analytics Dashboard.

## Quick Start

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Start server**:
   ```bash
   python src/main.py
   ```

4. **Test API**:
   - Health check: http://localhost:5000/api/health
   - Portfolio overview: http://localhost:5000/api/portfolio/overview

## File Structure

```
backend/
├── src/
│   ├── main.py              # Flask application and API routes
│   ├── financial_analysis.py # Core financial analysis logic
│   ├── analytical_utils.py   # Utility functions
│   ├── data_utils.py        # Data processing utilities
│   └── original_analysis.py # Original Python analysis code
├── uploads/                 # File upload directory
├── data/                    # Data storage directory
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## API Endpoints

- `GET /api/health` - Health check
- `GET /api/portfolio/overview` - Portfolio summary
- `GET /api/factor/analysis` - Factor analysis
- `GET /api/asset/allocation` - Asset allocation
- `GET /api/risk/metrics` - Risk metrics
- `GET /api/performance/attribution` - Performance data
- `POST /api/upload` - File upload

## Configuration

The Flask application runs on port 5000 by default. To change:

```python
# In src/main.py
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)  # Change port here
```

## Development

- Enable debug mode by setting `debug=True` in `main.py`
- CORS is enabled for frontend development
- File uploads are limited to 50MB
- Supported file formats: .xlsx, .xls, .csv

