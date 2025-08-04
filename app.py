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
    # Many-to-many relationship with Init through UserInit
    inits = db.relationship('UserInit', back_populates='user')
    # Many-to-many relationship with Loop through LoopAccess
    accessible_loops = db.relationship('LoopAccess', back_populates='user', foreign_keys='LoopAccess.user_id')

class Init(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    # Many-to-many relationship with User through UserInit
    users = db.relationship('UserInit', back_populates='init')
    loops = db.relationship('Loop', backref='init', lazy=True)

class UserInit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    init_id = db.Column(db.Integer, db.ForeignKey('init.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Relationships
    user = db.relationship('User', back_populates='inits')
    init = db.relationship('Init', back_populates='users')

class Loop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    init_id = db.Column(db.Integer, db.ForeignKey('init.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    revisions = db.relationship('LoopRevision', backref='loop', lazy=True, order_by='LoopRevision.created_at.desc()')
    # Many-to-many relationship with User through LoopAccess
    access_users = db.relationship('LoopAccess', back_populates='loop')

class LoopRevision(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    loop_id = db.Column(db.Integer, db.ForeignKey('loop.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    version = db.Column(db.Integer, nullable=False)
    change_description = db.Column(db.String(200), nullable=True)
    author = db.relationship('User', backref='revisions')

class LoopAccess(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    loop_id = db.Column(db.Integer, db.ForeignKey('loop.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    granted_at = db.Column(db.DateTime, default=datetime.utcnow)
    granted_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # Relationships
    loop = db.relationship('Loop', back_populates='access_users')
    user = db.relationship('User', foreign_keys=[user_id], backref='loop_access')
    granter = db.relationship('User', foreign_keys=[granted_by], backref='granted_access')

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
@login_required
def get_loops():
    init_id = request.args.get('init_id', type=int)
    
    if init_id:
        # Get loops for specific init (only if user is part of that init)
        user_init = UserInit.query.filter_by(user_id=current_user.id, init_id=init_id).first()
        if not user_init:
            return jsonify({'error': 'You are not part of this init'}), 403
        loops = Loop.query.filter_by(init_id=init_id).order_by(Loop.updated_at.desc()).all()
    else:
        # Get loops from all inits the user is part of
        user_inits = UserInit.query.filter_by(user_id=current_user.id).all()
        user_init_ids = [ui.init_id for ui in user_inits]
        loops = Loop.query.filter(Loop.init_id.in_(user_init_ids)).order_by(Loop.updated_at.desc()).all()
    
    loop_data = []
    for loop in loops:
        # Get all users who have access to this loop
        access_users = []
        # Include the loop creator
        access_users.append({
            'user_id': loop.author.user_id,
            'is_creator': True
        })
        # Include users with explicit access
        for access in loop.access_users:
            access_users.append({
                'user_id': access.user.user_id,
                'is_creator': False
            })
        
        loop_data.append({
            'id': loop.id,
            'content': loop.content,
            'user_id': loop.author.user_id,
            'init_id': loop.init_id,
            'created_at': loop.created_at.isoformat(),
            'updated_at': loop.updated_at.isoformat(),
            'access_users': access_users
        })
    
    return jsonify(loop_data)

@app.route('/api/loops', methods=['POST'])
@login_required
def create_loop():
    data = request.get_json()
    content = data.get('content')
    init_id = data.get('init_id')
    access_user_ids = data.get('access_user_ids', [])  # List of user IDs to grant access to
    
    if not content:
        return jsonify({'error': 'Content is required'}), 400
    
    if not init_id:
        return jsonify({'error': 'Init ID is required'}), 400
    
    # Check if user is part of the init
    user_init = UserInit.query.filter_by(user_id=current_user.id, init_id=init_id).first()
    if not user_init:
        return jsonify({'error': 'You are not part of this init'}), 403
    
    loop = Loop(content=content, user_id=current_user.id, init_id=init_id)
    db.session.add(loop)
    db.session.flush()  # Get the loop ID
    
    # Create initial revision
    initial_revision = LoopRevision(
        loop_id=loop.id,
        content=content,
        user_id=current_user.id,
        version=1,
        change_description="Initial version"
    )
    db.session.add(initial_revision)
    
    # Grant access to specified users (if they're part of the same init)
    for user_id in access_user_ids:
        # Check if the target user is part of the same init
        target_user_init = UserInit.query.filter_by(user_id=user_id, init_id=init_id).first()
        if target_user_init:
            loop_access = LoopAccess(
                loop_id=loop.id,
                user_id=user_id,
                granted_by=current_user.id
            )
            db.session.add(loop_access)
    
    db.session.commit()
    
    return jsonify({
        'id': loop.id,
        'content': loop.content,
        'user_id': current_user.user_id,
        'init_id': loop.init_id,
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
    
    # Check if user has access to this loop (creator or explicit access)
    has_access = False
    if loop.user_id == current_user.id:
        has_access = True  # Creator always has access
    else:
        # Check for explicit access
        loop_access = LoopAccess.query.filter_by(loop_id=loop_id, user_id=current_user.id).first()
        if loop_access:
            has_access = True
    
    if not has_access:
        return jsonify({'error': 'You do not have access to edit this loop'}), 403
    
    data = request.get_json()
    content = data.get('content')
    change_description = data.get('change_description', 'Updated content')
    
    if not content:
        return jsonify({'error': 'Content is required'}), 400
    
    # Get the next version number
    latest_revision = LoopRevision.query.filter_by(loop_id=loop_id).order_by(LoopRevision.version.desc()).first()
    next_version = (latest_revision.version + 1) if latest_revision else 1
    
    # Create a new revision
    revision = LoopRevision(
        loop_id=loop_id,
        content=content,
        user_id=current_user.id,
        version=next_version,
        change_description=change_description
    )
    db.session.add(revision)
    
    # Update the loop
    loop.content = content
    loop.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'id': loop.id,
        'content': loop.content,
        'user_id': current_user.user_id,
        'created_at': loop.created_at.isoformat(),
        'updated_at': loop.updated_at.isoformat(),
        'version': next_version
    })

@app.route('/api/loops/<int:loop_id>', methods=['DELETE'])
@login_required
def delete_loop(loop_id):
    loop = Loop.query.get_or_404(loop_id)
    
    # Check if user has access to this loop (creator or explicit access)
    has_access = False
    if loop.user_id == current_user.id:
        has_access = True  # Creator always has access
    else:
        # Check for explicit access
        loop_access = LoopAccess.query.filter_by(loop_id=loop_id, user_id=current_user.id).first()
        if loop_access:
            has_access = True
    
    if not has_access:
        return jsonify({'error': 'You do not have access to delete this loop'}), 403
    
    db.session.delete(loop)
    db.session.commit()
    
    return jsonify({'message': 'Loop deleted successfully'})

@app.route('/api/loops/<int:loop_id>/revisions', methods=['GET'])
@login_required
def get_loop_revisions(loop_id):
    loop = Loop.query.get_or_404(loop_id)
    
    # Check if user has access to this loop (creator or explicit access)
    has_access = False
    if loop.user_id == current_user.id:
        has_access = True  # Creator always has access
    else:
        # Check for explicit access
        loop_access = LoopAccess.query.filter_by(loop_id=loop_id, user_id=current_user.id).first()
        if loop_access:
            has_access = True
    
    if not has_access:
        return jsonify({'error': 'You do not have access to view revisions of this loop'}), 403
    
    revisions = LoopRevision.query.filter_by(loop_id=loop_id).order_by(LoopRevision.version.desc()).all()
    
    return jsonify([{
        'id': revision.id,
        'version': revision.version,
        'content': revision.content,
        'user_id': revision.author.user_id,
        'created_at': revision.created_at.isoformat(),
        'change_description': revision.change_description
    } for revision in revisions])

@app.route('/api/loops/<int:loop_id>/revisions/<int:version>', methods=['GET'])
@login_required
def get_loop_revision(loop_id, version):
    revision = LoopRevision.query.filter_by(loop_id=loop_id, version=version).first_or_404()
    
    # Check if user has access to this loop (creator or explicit access)
    loop = Loop.query.get_or_404(loop_id)
    has_access = False
    if loop.user_id == current_user.id:
        has_access = True  # Creator always has access
    else:
        # Check for explicit access
        loop_access = LoopAccess.query.filter_by(loop_id=loop_id, user_id=current_user.id).first()
        if loop_access:
            has_access = True
    
    if not has_access:
        return jsonify({'error': 'You do not have access to view revisions of this loop'}), 403
    
    return jsonify({
        'id': revision.id,
        'version': revision.version,
        'content': revision.content,
        'user_id': revision.author.user_id,
        'created_at': revision.created_at.isoformat(),
        'change_description': revision.change_description
    })

@app.route('/api/inits', methods=['GET'])
@login_required
def get_user_inits():
    # Get all inits that the current user is part of
    user_inits = UserInit.query.filter_by(user_id=current_user.id).all()
    inits = []
    
    for user_init in user_inits:
        init = user_init.init
        inits.append({
            'id': init.id,
            'name': init.name,
            'description': init.description,
            'created_by': init.created_by,
            'created_at': init.created_at.isoformat(),
            'updated_at': init.updated_at.isoformat()
        })
    
    return jsonify(inits)

@app.route('/api/inits', methods=['POST'])
@login_required
def create_init():
    data = request.get_json()
    name = data.get('name')
    description = data.get('description', '')
    
    if not name:
        return jsonify({'error': 'Init name is required'}), 400
    
    # Create the init
    init = Init(name=name, description=description, created_by=current_user.id)
    db.session.add(init)
    db.session.flush()  # Get the init ID
    
    # Add the creator to the init
    user_init = UserInit(user_id=current_user.id, init_id=init.id)
    db.session.add(user_init)
    db.session.commit()
    
    return jsonify({
        'id': init.id,
        'name': init.name,
        'description': init.description,
        'created_by': current_user.user_id,
        'created_at': init.created_at.isoformat(),
        'updated_at': init.updated_at.isoformat()
    }), 201

@app.route('/api/inits/<int:init_id>/join', methods=['POST'])
@login_required
def join_init(init_id):
    # Check if init exists
    init = Init.query.get_or_404(init_id)
    
    # Check if user is already part of the init
    existing_user_init = UserInit.query.filter_by(user_id=current_user.id, init_id=init_id).first()
    if existing_user_init:
        return jsonify({'error': 'You are already part of this init'}), 400
    
    # Add user to the init
    user_init = UserInit(user_id=current_user.id, init_id=init_id)
    db.session.add(user_init)
    db.session.commit()
    
    return jsonify({'message': 'Successfully joined the init'})

@app.route('/api/user')
@login_required
def get_user():
    return jsonify({
        'user_id': current_user.user_id,
        'created_at': current_user.created_at.isoformat()
    })

@app.route('/api/inits/<int:init_id>/users', methods=['GET'])
@login_required
def get_init_users(init_id):
    # Check if user is part of the init
    user_init = UserInit.query.filter_by(user_id=current_user.id, init_id=init_id).first()
    if not user_init:
        return jsonify({'error': 'You are not part of this init'}), 403
    
    # Get all users in the init
    user_inits = UserInit.query.filter_by(init_id=init_id).all()
    users = []
    
    for user_init in user_inits:
        user = user_init.user
        users.append({
            'id': user.id,
            'user_id': user.user_id
        })
    
    return jsonify(users)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
