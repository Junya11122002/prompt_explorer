from flask import Blueprint, request, jsonify, session
from flask_bcrypt import Bcrypt
import mysql.connector
from datetime import datetime
from config import DB_CONFIG

auth_bp = Blueprint('auth', __name__)
bcrypt = Bcrypt()

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    
    if not all(key in data for key in ['name', 'email', 'password']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Check if email already exists
        cursor.execute('SELECT * FROM User WHERE Email = %s', (data['email'],))
        if cursor.fetchone():
            return jsonify({'error': 'Email already registered'}), 409
        
        # Hash password
        hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        
        # Insert new user
        cursor.execute(
            'INSERT INTO User (Name, Email, Password, CreatedAt) VALUES (%s, %s, %s, %s)',
            (data['name'], data['email'], hashed_password, datetime.now())
        )
        conn.commit()
        
        return jsonify({'message': 'Registration successful'}), 201
        
    except Exception as e:
        print(f'Registration error: {str(e)}')
        return jsonify({'error': 'Registration failed'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    
    if not all(key in data for key in ['email', 'password']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get user by email
        cursor.execute('SELECT * FROM User WHERE Email = %s', (data['email'],))
        user = cursor.fetchone()
        
        if not user or not bcrypt.check_password_hash(user['Password'], data['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Set session
        session['user_id'] = user['UserID']
        
        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user['UserID'],
                'name': user['Name'],
                'email': user['Email']
            }
        })
        
    except Exception as e:
        print(f'Login error: {str(e)}')
        return jsonify({'error': 'Login failed'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@auth_bp.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logout successful'})

@auth_bp.route('/api/auth/check', methods=['GET'])
def check_auth():
    if 'user_id' not in session:
        return jsonify({'authenticated': False}), 401
    
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get user details
        cursor.execute('SELECT UserID, Name, Email FROM User WHERE UserID = %s', (session['user_id'],))
        user = cursor.fetchone()
        
        if not user:
            return jsonify({'authenticated': False}), 401
            
        return jsonify({
            'authenticated': True,
            'user': {
                'id': user['UserID'],
                'name': user['Name'],
                'email': user['Email']
            }
        })
        
    except Exception as e:
        print(f'Auth check error: {str(e)}')
        return jsonify({'error': 'Authentication check failed'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    
    return jsonify({'authenticated': False}), 401
