from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-this')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///infinite_moment.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
CORS(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    loops = db.relationship('Loop', backref='author', lazy=True)

class Loop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    user_id = data.get('user_id')
    password = data.get('password')
    
    if not user_id or not password:
        return jsonify({'error': 'User ID and password are required'}), 400
    
    if User.query.filter_by(user_id=user_id).first():
        return jsonify({'error': 'User ID already exists'}), 400
    
    user = User(user_id=user_id, password_hash=generate_password_hash(password))
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user_id = data.get('user_id')
    password = data.get('password')
    
    user = User.query.filter_by(user_id=user_id).first()
    
    if user and check_password_hash(user.password_hash, password):
        login_user(user)
        return jsonify({'message': 'Logged in successfully', 'user_id': user.user_id})
    
    return jsonify({'error': 'Invalid user ID or password'}), 401

@app.route('/api/logout')
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logged out successfully'})

@app.route('/api/loops', methods=['GET'])
def get_loops():
    loops = Loop.query.order_by(Loop.updated_at.desc()).all()
    return jsonify([{
        'id': loop.id,
        'content': loop.content,
        'user_id': loop.author.user_id,
        'created_at': loop.created_at.isoformat(),
        'updated_at': loop.updated_at.isoformat()
    } for loop in loops])

@app.route('/api/loops', methods=['POST'])
@login_required
def create_loop():
    data = request.get_json()
    content = data.get('content')
    
    if not content:
        return jsonify({'error': 'Content is required'}), 400
    
    loop = Loop(content=content, user_id=current_user.id)
    db.session.add(loop)
    db.session.commit()
    
    return jsonify({
        'id': loop.id,
        'content': loop.content,
        'user_id': current_user.user_id,
        'created_at': loop.created_at.isoformat(),
        'updated_at': loop.updated_at.isoformat()
    }), 201

@app.route('/api/loops/<int:loop_id>', methods=['GET'])
def get_loop(loop_id):
    loop = Loop.query.get_or_404(loop_id)
    return jsonify({
        'id': loop.id,
        'content': loop.content,
        'user_id': loop.author.user_id,
        'created_at': loop.created_at.isoformat(),
        'updated_at': loop.updated_at.isoformat()
    })

@app.route('/api/loops/<int:loop_id>', methods=['PUT'])
@login_required
def update_loop(loop_id):
    loop = Loop.query.get_or_404(loop_id)
    
    if loop.user_id != current_user.id:
        return jsonify({'error': 'You can only edit your own loops'}), 403
    
    data = request.get_json()
    content = data.get('content')
    
    if not content:
        return jsonify({'error': 'Content is required'}), 400
    
    loop.content = content
    loop.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'id': loop.id,
        'content': loop.content,
        'user_id': current_user.user_id,
        'created_at': loop.created_at.isoformat(),
        'updated_at': loop.updated_at.isoformat()
    })

@app.route('/api/loops/<int:loop_id>', methods=['DELETE'])
@login_required
def delete_loop(loop_id):
    loop = Loop.query.get_or_404(loop_id)
    
    if loop.user_id != current_user.id:
        return jsonify({'error': 'You can only delete your own loops'}), 403
    
    db.session.delete(loop)
    db.session.commit()
    
    return jsonify({'message': 'Loop deleted successfully'})

@app.route('/api/user')
@login_required
def get_user():
    return jsonify({
        'user_id': current_user.user_id,
        'created_at': current_user.created_at.isoformat()
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
