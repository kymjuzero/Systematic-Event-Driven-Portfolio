"""
Flask Backend for BAI Funds Financial Analytics Dashboard
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
from werkzeug.utils import secure_filename
from financial_analysis import analyzer

# Initialize Flask app
app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)  # Enable CORS for all routes

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'csv'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create upload directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# API Routes

@app.route('/api/portfolio/overview', methods=['GET'])
def get_portfolio_overview():
    """Get portfolio overview data"""
    try:
        data = analyzer.get_portfolio_overview()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/factor/analysis', methods=['GET'])
def get_factor_analysis():
    """Get factor analysis data"""
    try:
        sensitivity = float(request.args.get('sensitivity', 1.0))
        data = analyzer.get_factor_analysis(sensitivity)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/asset/allocation', methods=['GET'])
def get_asset_allocation():
    """Get asset allocation data"""
    try:
        data = analyzer.get_asset_allocation()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/risk/metrics', methods=['GET'])
def get_risk_metrics():
    """Get risk metrics data"""
    try:
        data = analyzer.get_risk_metrics()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/performance/attribution', methods=['GET'])
def get_performance_attribution():
    """Get performance attribution data"""
    try:
        data = analyzer.get_performance_attribution()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Handle file uploads"""
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        uploaded_files = []
        
        for file in files:
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                uploaded_files.append({
                    'name': filename,
                    'size': os.path.getsize(filepath),
                    'type': file.content_type or 'application/octet-stream'
                })
        
        # Process uploaded files
        result = analyzer.process_uploaded_files(uploaded_files)
        
        return jsonify({
            'uploaded_files': uploaded_files,
            'processing_result': result
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/validate', methods=['POST'])
def validate_data():
    """Validate uploaded data"""
    try:
        data = request.get_json()
        validation_result = analyzer.validate_uploaded_data(data)
        return jsonify(validation_result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/factor/loadings', methods=['GET'])
def get_factor_loadings():
    """Get factor loadings matrix"""
    try:
        data = analyzer.calculate_factor_loadings()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/portfolio/metrics', methods=['GET'])
def get_portfolio_metrics():
    """Get comprehensive portfolio metrics"""
    try:
        data = analyzer.calculate_portfolio_metrics()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': str(analyzer.start_date),
        'version': '1.0.0'
    })

# Serve React frontend
@app.route('/')
def serve_frontend():
    """Serve the React frontend"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static_files(path):
    """Serve static files"""
    try:
        return send_from_directory(app.static_folder, path)
    except:
        # If file not found, serve index.html for client-side routing
        return send_from_directory(app.static_folder, 'index.html')

# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Run the Flask app
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    print(f"Starting BAI Funds Financial Analytics Dashboard Backend...")
    print(f"Server running on http://0.0.0.0:{port}")
    print(f"Debug mode: {debug}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)

