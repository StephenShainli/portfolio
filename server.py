"""
Portfolio Backend Server
Flask server providing API endpoints for the portfolio website
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from database import init_database, add_contact, get_all_contacts, increment_visitor_count, get_visitor_count

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize database on startup
init_database()

@app.route('/')
def index():
    """Serve the portfolio single-page app."""
    return render_template('index.html')

@app.route('/api/health')
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'running',
        'message': 'Portfolio API'
    })

@app.route('/api/visit', methods=['POST'])
def record_visit():
    """Record a new visitor and return the updated count"""
    try:
        count = increment_visitor_count()
        return jsonify({
            'success': True,
            'count': count
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/visitors', methods=['GET'])
def get_visitors():
    """Get the current visitor count"""
    try:
        count = get_visitor_count()
        return jsonify({
            'success': True,
            'count': count
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/contact', methods=['POST'])
def submit_contact():
    """Handle contact form submissions"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        message = data.get('message', '').strip()
        
        if not name:
            return jsonify({
                'success': False,
                'error': 'Name is required'
            }), 400
        
        if not email:
            return jsonify({
                'success': False,
                'error': 'Email is required'
            }), 400
        
        if not message:
            return jsonify({
                'success': False,
                'error': 'Message is required'
            }), 400
        
        # Basic email validation
        if '@' not in email or '.' not in email:
            return jsonify({
                'success': False,
                'error': 'Invalid email address'
            }), 400
        
        # Save to database
        success = add_contact(name, email, message)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Contact form submitted successfully!'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to save contact information'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/contacts', methods=['GET'])
def list_contacts():
    """Get all contact submissions (for admin purposes)"""
    try:
        contacts = get_all_contacts()
        return jsonify({
            'success': True,
            'contacts': contacts,
            'total': len(contacts)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/admin')
def admin_page():
    """Admin dashboard for viewing contact submissions."""
    return render_template('admin.html')

if __name__ == '__main__':
    print("=" * 50)
    print("  Deepika Reddy Portfolio - Backend Server")
    print("=" * 50)
    print("\n  Server running at: http://localhost:5000")
    print("  API Endpoints:")
    print("    GET  /api/health   - Health check")
    print("    POST /api/visit    - Record visitor")
    print("    GET  /api/visitors - Get visitor count")
    print("    POST /api/contact  - Submit contact form")
    print("    GET  /api/contacts - List all contacts")
    print("\n  Pages:")
    print("    GET  /              - Portfolio website")
    print("    GET  /admin         - Admin dashboard")
    print("\n  Press Ctrl+C to stop the server")
    print("=" * 50)
    
    app.run(debug=True, port=5000)
