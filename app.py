"""
Application Server - Flask Backend API
Handles requests from UI and coordinates with Classification Engine and Database
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from classification_engine import ClassificationEngine
from database import Database
from datetime import datetime
import os

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Initialize components
classifier = ClassificationEngine()
db = Database()

# Initialize demo data
def initialize_demo_data():
    """Create demo users and posts"""
    # Check if users already exist
    if not db.get_user("demo_user"):
        db.create_user("demo_user", "demo@example.com")
    if not db.get_user("john_doe"):
        db.create_user("john_doe", "john@example.com")
    if not db.get_user("jane_smith"):
        db.create_user("jane_smith", "jane@example.com")
    
    # Create demo posts if none exist
    posts = db.get_posts(limit=1)
    if not posts:
        user = db.get_user("demo_user")
        if user:
            db.create_post(user['user_id'], "Welcome to our community! Feel free to share your thoughts.")
            db.create_post(user['user_id'], "Just finished reading an amazing book! 📚")

initialize_demo_data()


@app.route('/')
def index():
    """Serve the main UI"""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'timestamp': datetime.now().isoformat(),
        'components': {
            'classifier': 'operational',
            'database': 'operational'
        }
    })


@app.route('/api/classify', methods=['POST'])
def classify_text():
    """
    Classify text for toxicity
    Request: { "text": "comment text" }
    Response: Classification result
    """
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Classify the text
        result = classifier.classify(text)
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/posts', methods=['GET'])
def get_posts():
    """Get all posts"""
    try:
        posts = db.get_posts(limit=50)
        return jsonify({'posts': posts}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/posts', methods=['POST'])
def create_post():
    """
    Create a new post
    Request: { "username": "user", "content": "post content" }
    """
    try:
        data = request.get_json()
        username = data.get('username', 'demo_user')
        content = data.get('content', '')
        
        if not content:
            return jsonify({'error': 'Content is required'}), 400
        
        # Get or create user
        user = db.get_user(username)
        if not user:
            user_id = db.create_user(username, f"{username}@example.com")
            user = db.get_user(username)
        
        # Create post
        post_id = db.create_post(user['user_id'], content)
        
        return jsonify({
            'success': True,
            'post_id': post_id,
            'message': 'Post created successfully'
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/comments', methods=['POST'])
def submit_comment():
    """
    Submit a comment (with real-time classification)
    Request: {
        "username": "user",
        "post_id": 1,
        "content": "comment text"
    }
    Response: {
        "action": "APPROVE" or "REJECT",
        "message": "...",
        "classification": {...}
    }
    """
    try:
        data = request.get_json()
        username = data.get('username', 'demo_user')
        post_id = data.get('post_id')
        content = data.get('content', '')
        
        if not content:
            return jsonify({'error': 'Content is required'}), 400
        
        # Get or create user
        user = db.get_user(username)
        if not user:
            user_id = db.create_user(username, f"{username}@example.com")
            user = db.get_user(username)
        
        # Classify the comment in real-time
        classification = classifier.classify(content)
        
        # Submit to database
        result = db.submit_comment(
            user_id=user['user_id'],
            post_id=post_id,
            content=content,
            classification_result=classification
        )
        
        return jsonify({
            'success': True,
            'action': classification['action'],
            'message': classification['message'],
            'classification': classification,
            'result': result
        }), 200 if classification['action'] == 'APPROVE' else 403
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/comments/<int:post_id>', methods=['GET'])
def get_comments(post_id):
    """Get approved comments for a post"""
    try:
        comments = db.get_approved_comments(post_id=post_id)
        return jsonify({'comments': comments}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get moderation statistics"""
    try:
        stats = db.get_moderation_stats()
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/flags', methods=['GET'])
def get_flags():
    """Get recently flagged content"""
    try:
        flags = db.get_recent_flags(limit=20)
        return jsonify({'flags': flags}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Create templates and static directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("=" * 60)
    print("🚀 Cyberbullying Detection System - Server Starting")
    print("=" * 60)
    print("Server running at: http://127.0.0.1:5000")
    print("API Endpoints:")
    print("  - GET  /                    : Main UI")
    print("  - POST /api/classify        : Classify text")
    print("  - GET  /api/posts           : Get posts")
    print("  - POST /api/posts           : Create post")
    print("  - POST /api/comments        : Submit comment")
    print("  - GET  /api/comments/<id>   : Get comments")
    print("  - GET  /api/stats           : Get statistics")
    print("  - GET  /api/flags           : Get flagged content")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
