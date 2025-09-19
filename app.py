from flask import Flask, request, jsonify, render_template
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'txt', 'pdf', 'doc', 'docx'}

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# Root route - serves a basic homepage
@app.route('/')
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Smart Doc Checker API</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            h1 { color: #333; }
            .endpoint { background: #f4f4f4; padding: 10px; margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>Smart Document Checker API</h1>
        <p>Server is running successfully!</p>
        
        <h2>Available Endpoints:</h2>
        <div class="endpoint">
            <strong>GET /api/status</strong> - Check server status
        </div>
        <div class="endpoint">
            <strong>POST /api/upload</strong> - Upload a document for checking
        </div>
        <div class="endpoint">
            <strong>GET /api/docs</strong> - List uploaded documents
        </div>
    </body>
    </html>
    """

# API status check
@app.route('/api/status', methods=['GET'])
def api_status():
    return jsonify({
        "status": "success",
        "message": "Smart Doc Checker API is running",
        "version": "1.0.0"
    })

# Upload document endpoint
@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({
            "status": "success",
            "message": "File uploaded successfully",
            "filename": filename,
            "filepath": filepath
        })
    
    return jsonify({"error": "Invalid file type"}), 400

# List uploaded documents
@app.route('/api/docs', methods=['GET'])
def list_documents():
    try:
        files = os.listdir(app.config['UPLOAD_FOLDER'])
        return jsonify({
            "status": "success",
            "documents": files,
            "count": len(files)
        })
    except FileNotFoundError:
        return jsonify({"error": "Upload directory not found"}), 500

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"})

# Catch-all for undefined routes
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Endpoint not found",
        "available_endpoints": [
            "GET /",
            "GET /api/status",
            "POST /api/upload",
            "GET /api/docs",
            "GET /health"
        ]
    }), 404

if __name__ == '__main__':
    print("Starting Smart Doc Checker Server...")
    print("Available at: http://localhost:5000")
    print("API Status: http://localhost:5000/api/status")
    app.run(debug=True, host='0.0.0.0', port=5000)