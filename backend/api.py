# backend/api.py
from flask import Flask, request, jsonify, session, g
from flask_cors import CORS
from flask_bcrypt import Bcrypt
import mysql.connector
import os
from config import DB_CONFIG, FLASK_CONFIG
from auth import auth_bp
import pandas as pd
import re
from simple_recommender import SimpleRecommender

app = Flask(__name__)

# Register blueprints
app.register_blueprint(auth_bp)

# Configure Flask app
app.config.update(FLASK_CONFIG)

# Enable CORS with credentials
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000"],
        "methods": ["GET", "POST", "PUT", "OPTIONS"],
        "allow_headers": ["Content-Type"],
        "supports_credentials": True
    }
})

# Initialize Bcrypt
bcrypt = Bcrypt(app)

# Database connection function
def get_db():
    if 'db' not in g:
        g.db = mysql.connector.connect(**DB_CONFIG)
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# Import other required modules
from simple_recommender import SimpleRecommender

# Load the dataset
try:
    df = pd.read_csv('./datasets/processed_prompt.csv')
    print(f"Loaded dataset with {df.shape[0]} rows and {df.shape[1]} columns")
except Exception as e:
    print(f"Error loading dataset: {str(e)}")
    # Create an empty dataframe with expected columns
    df = pd.DataFrame(columns=['primary_prompt'] + [f'satellite_{i}' for i in range(1, 128)])
    print("Using empty dataset")

# Initialize the recommender
model_path = os.path.join('models', 'recommender_model.pkl')
try:
    recommender = SimpleRecommender(model_path=model_path)
    print(f"Loaded model from {model_path}")
except Exception as e:
    print(f"Error loading model: {str(e)}")
    recommender = None

# Process the dataset to extract categories
def process_dataset():
    # Extract primary prompts
    primary_prompts = df['primary_prompt'].dropna().tolist()
    
    # Extract categories (either from clustering or manual categorization)
    categories = []
    
    # Simple categorization based on keywords
    for prompt in primary_prompts:
        if re.search(r'\b(portrait|painting|art)\b', prompt, re.I):
            categories.append('Art & Portraits')
        elif re.search(r'\b(concept|design)\b', prompt, re.I):
            categories.append('Concept Design')
        elif re.search(r'\b(fantasy|magical|dragon)\b', prompt, re.I):
            categories.append('Fantasy')
        elif re.search(r'\b(landscape|nature|scenery)\b', prompt, re.I):
            categories.append('Landscapes')
        elif re.search(r'\b(animal|creature)\b', prompt, re.I):
            categories.append('Animals')
        else:
            categories.append('Other')
    
    unique_categories = sorted(list(set(categories)))
    return unique_categories

categories = process_dataset()


@app.route('/api/prompts', methods=['POST'])
def store_prompt():
    """Store a prompt without creating a task"""
    if 'user_id' not in session:
        return jsonify({'error': 'Authentication required'}), 401

    data = request.json
    if not data or 'content' not in data:
        return jsonify({'error': 'Missing prompt content'}), 400

    # Validate required fields
    if 'type' not in data:
        return jsonify({'error': 'Missing prompt type'}), 400
    if 'category' not in data:
        return jsonify({'error': 'Missing prompt category'}), 400

    db = get_db()
    cursor = db.cursor()
    
    try:
        # Store the prompt with all required fields
        cursor.execute(
            'INSERT INTO Prompt (Content, Type, Category, Time) VALUES (%s, %s, %s, NOW())',
            (data['content'], data['type'], data['category'])
        )
        db.commit()
        
        return jsonify({
            'message': 'Prompt stored successfully',
            'prompt_id': cursor.lastrowid
        }), 201
        
    except Exception as e:
        db.rollback()
        print(f'Error storing prompt: {str(e)}')
        return jsonify({'error': 'Failed to store prompt'}), 500
    finally:
        cursor.close()

def create_task_prompt(task_type, prompt_content, user_id):
    """Helper function to create a task and its associated prompt"""
    db = get_db()
    cursor = db.cursor()
    
    try:
        print(f"Starting transaction for task type: {task_type}")
        cursor.execute('START TRANSACTION')

        # Create task
        print(f"Creating task for user {user_id}")
        cursor.execute(
            'INSERT INTO Task (UserID, Title, Status, Time) VALUES (%s, %s, %s, NOW())',
            (user_id, task_type, 'in_progress')
        )
        task_id = cursor.lastrowid
        print(f"Created task with ID: {task_id}")

        # Create prompt
        print(f"Creating prompt")
        cursor.execute(
            'INSERT INTO Prompt (Content, Type, Category, Time) VALUES (%s, %s, %s, NOW())',
            (prompt_content, task_type.lower().replace(' ', '_'), task_type)
        )
        prompt_id = cursor.lastrowid
        print(f"Created prompt with ID: {prompt_id}")

        # Create task-prompt association
        print(f"Creating task-prompt association")
        cursor.execute(
            'INSERT INTO Task_Prompt (TaskID, PromptID) VALUES (%s, %s)',
            (task_id, prompt_id)
        )

        print("Committing transaction")
        cursor.execute('COMMIT')
        db.commit()
        return task_id, prompt_id

    except mysql.connector.Error as e:
        print(f"Database error: {e}")
        cursor.execute('ROLLBACK')
        db.rollback()
        raise e
    except Exception as e:
        print(f"Unexpected error: {e}")
        cursor.execute('ROLLBACK')
        db.rollback()
        raise e
    finally: 
        cursor.close()

def generate_task_suggestions(df, input_prompt, num_per_chain=4, prompt_column='prompt'):
    """Helper function to generate suggestions from a dataset"""
    try:
        # Use primary_prompt column for the main df, and prompt column for task-specific dfs
        column = 'primary_prompt' if prompt_column == 'prompt' and 'primary_prompt' in df.columns else prompt_column
        
        # Sample prompts for each chain
        chain1 = df.sample(n=num_per_chain)[column].tolist()
        chain2 = df.sample(n=num_per_chain)[column].tolist()
        chain3 = df.sample(n=num_per_chain)[column].tolist()
        
        satellites = []
        
        # Add Chain 1 prompts (Similar)
        for i, prompt in enumerate(chain1):
            satellites.append({
                'content': prompt,
                'chain': 1,
                'position': i + 1
            })
        
        # Add Chain 2 prompts (Alternative)
        for i, prompt in enumerate(chain2):
            satellites.append({
                'content': prompt,
                'chain': 2,
                'position': i + 1
            })
        
        # Add Chain 3 prompts (Advanced)
        for i, prompt in enumerate(chain3):
            satellites.append({
                'content': prompt,
                'chain': 3,
                'position': i + 1
            })
        
        return satellites
    except Exception as e:
        print(f"Error generating suggestions: {str(e)}")
        return []

# # Load task-specific datasets
# try:
#     text_df = pd.read_csv('./datasets/text_prompts.csv')
#     image_df = pd.read_csv('./datasets/image_prompts.csv')
#     code_df = pd.read_csv('./datasets/code_prompts.csv')
#     chat_df = pd.read_csv('./datasets/chat_prompts.csv')
#     print("Loaded all task-specific datasets")
# except Exception as e:
#     print(f"Error loading datasets: {str(e)}")
#     # Create empty dataframes with sample data
#     text_df = pd.DataFrame({
#         'prompt': [
#             'Write a story about a magical forest',
#             'Create a poem about the ocean',
#             'Describe a futuristic city',
#             'Write a dialogue between two time travelers'
#         ]
#     })
    
#     image_df = pd.DataFrame({
#         'prompt': [
#             'A serene landscape with mountains and a lake',
#             'A cyberpunk city at night with neon lights',
#             'A fantasy creature in a magical forest',
#             'An abstract representation of emotions'
#         ]
#     })
    
#     code_df = pd.DataFrame({
#         'prompt': [
#             'Create a function to sort an array efficiently',
#             'Implement a REST API endpoint',
#             'Design a database schema for a social media app',
#             'Write a machine learning model for text classification'
#         ]
#     })
    
#     chat_df = pd.DataFrame({
#         'prompt': [
#             'How would you explain quantum physics to a child?',
#             'What are the best practices for sustainable living?',
#             'Can you help me understand blockchain technology?',
#             'What are the key principles of effective communication?'
#         ]
#     })

# Prompt suggestion endpoints
@app.route('/api/prompts/suggest', methods=['POST'])
def suggest_prompts():
    """Generate satellite prompts based on input prompt"""
    if 'user_id' not in session:
        return jsonify({'error': 'Authentication required'}), 401

    data = request.json
    if not data or 'content' not in data:
        return jsonify({'error': 'Missing prompt content'}), 400

    input_prompt = data['content']
    
    try:
        satellites = generate_task_suggestions(df, input_prompt)
        return jsonify({
            'satellites': satellites,
            'message': 'Suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error generating suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500

@app.route('/api/tasks/text-generation/suggest', methods=['POST'])
def suggest_text_prompts():
    """Generate text generation task suggestions"""
    if 'user_id' not in session:
        return jsonify({'error': 'Authentication required'}), 401

    data = request.json
    if not data or 'content' not in data:
        return jsonify({'error': 'Missing prompt content'}), 400

    input_prompt = data['content']
    
    try:
        satellites = generate_task_suggestions(df, input_prompt)
        return jsonify({
            'satellites': satellites,
            'message': 'Text generation suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error in text suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500

@app.route('/api/tasks/image-generation/suggest', methods=['POST'])
def suggest_image_prompts():
    """Generate image generation task suggestions"""
    if 'user_id' not in session:
        return jsonify({'error': 'Authentication required'}), 401

    data = request.json
    if not data or 'content' not in data:
        return jsonify({'error': 'Missing prompt content'}), 400

    input_prompt = data['content']
    
    try:
        satellites = generate_task_suggestions(df, input_prompt)
        return jsonify({
            'satellites': satellites,
            'message': 'Image generation suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error in image suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500

@app.route('/api/tasks/code-assistant/suggest', methods=['POST'])
def suggest_code_prompts():
    """Generate code assistant task suggestions"""
    if 'user_id' not in session:
        return jsonify({'error': 'Authentication required'}), 401

    data = request.json
    if not data or 'content' not in data:
        return jsonify({'error': 'Missing prompt content'}), 400

    input_prompt = data['content']
    
    try:
        satellites = generate_task_suggestions(df, input_prompt)
        return jsonify({
            'satellites': satellites,
            'message': 'Code assistant suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error in code suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500

@app.route('/api/tasks/chat-conversation/suggest', methods=['POST'])
def suggest_chat_prompts():
    """Generate chat conversation task suggestions"""
    if 'user_id' not in session:
        return jsonify({'error': 'Authentication required'}), 401

    data = request.json
    if not data or 'content' not in data:
        return jsonify({'error': 'Missing prompt content'}), 400

    input_prompt = data['content']
    
    try:
        satellites = generate_task_suggestions(df, input_prompt)
        return jsonify({
            'satellites': satellites,
            'message': 'Chat conversation suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error in chat suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500

# Task-specific endpoints
@app.route('/api/tasks/text-generation', methods=['POST'])
def text_generation():
    print("Received text generation request")
    print(f"Session: {session}")
    
    if 'user_id' not in session:
        print("No user_id in session")
        return jsonify({'error': 'Unauthorized'}), 401

    try:
        data = request.get_json()
        print(f"Received data: {data}")
        prompt_content = data.get('content')

        if not prompt_content:
            print("No prompt content provided")
            return jsonify({'error': 'Prompt content is required'}), 400

        print(f"Creating task for user {session['user_id']}")
        task_id, prompt_id = create_task_prompt('Text Generation', prompt_content, session['user_id'])

        print(f"Task created successfully. Task ID: {task_id}, Prompt ID: {prompt_id}")
        return jsonify({
            'message': 'Text generation task created',
            'taskId': task_id,
            'promptId': prompt_id
        }), 201

    except Exception as e:
        print(f"Error in text generation: {str(e)}")
        print(f"Error type: {type(e)}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return jsonify({'error': 'Failed to process text generation task'}), 500

@app.route('/api/tasks/image-generation', methods=['POST'])
def image_generation():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    try:
        data = request.get_json()
        prompt_content = data.get('content')

        if not prompt_content:
            return jsonify({'error': 'Image prompt content is required'}), 400

        task_id, prompt_id = create_task_prompt('Image Generation', prompt_content, session['user_id'])

        return jsonify({
            'message': 'Image generation task created',
            'taskId': task_id,
            'promptId': prompt_id
        }), 201

    except Exception as e:
        print(f"Error in image generation: {str(e)}")
        return jsonify({'error': 'Failed to process image generation task'}), 500

@app.route('/api/tasks/code-assistant', methods=['POST'])
def code_assistant():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    try:
        data = request.get_json()
        prompt_content = data.get('content')

        if not prompt_content:
            return jsonify({'error': 'Code prompt content is required'}), 400

        task_id, prompt_id = create_task_prompt('Code Assistant', prompt_content, session['user_id'])

        return jsonify({
            'message': 'Code assistance task created',
            'taskId': task_id,
            'promptId': prompt_id
        }), 201

    except Exception as e:
        print(f"Error in code assistant: {str(e)}")
        return jsonify({'error': 'Failed to process code assistance task'}), 500

@app.route('/api/tasks/chat-conversation', methods=['POST'])
def chat_conversation():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    try:
        data = request.get_json()
        prompt_content = data.get('content')

        if not prompt_content:
            return jsonify({'error': 'Chat message content is required'}), 400

        task_id, prompt_id = create_task_prompt('Chat Conversation', prompt_content, session['user_id'])

        return jsonify({
            'message': 'Chat conversation task created',
            'taskId': task_id,
            'promptId': prompt_id
        }), 201

    except Exception as e:
        print(f"Error in chat conversation: {str(e)}")
        return jsonify({'error': 'Failed to process chat conversation task'}), 500

# API endpoint for generating recommendations
@app.route('/api/recommend', methods=['POST'])
def recommend():
    data = request.json
    input_text = data.get('input', '')
    selected_category = data.get('category', 'all')
    preferences = data.get('preferences', [])
    
    if not input_text or len(input_text.strip()) < 3:
        return jsonify({"recommendations": []})
    
    try:
        # If recommender is available, use it
        if recommender:
            # Get recommendations
            category = None if selected_category == 'all' else selected_category
            raw_recommendations = recommender.recommend(input_text, top_k=12, category=category)
            
            # If we have preferences, prioritize recommendations by category preference
            if preferences and len(raw_recommendations) > 5:
                # Categorize recommendations
                categorized_recs = {}
                for rec in raw_recommendations:
                    rec_category = recommender._categorize_prompt(rec)
                    if rec_category not in categorized_recs:
                        categorized_recs[rec_category] = []
                    categorized_recs[rec_category].append(rec)
                
                # Order recommendations by preference
                prioritized_recs = []
                for pref_category in preferences:
                    if pref_category in categorized_recs:
                        prioritized_recs.extend(categorized_recs[pref_category])
                
                # Add any remaining recommendations
                for cat, recs in categorized_recs.items():
                    if cat not in preferences:
                        prioritized_recs.extend(recs)
                
                # Use prioritized recommendations if we found any
                if prioritized_recs:
                    raw_recommendations = prioritized_recs
            
            # Format for frontend (only take top 5)
            formatted_recs = [
                {
                    "id": f"rec_{i}",
                    "text": rec,
                    "category": recommender._categorize_prompt(rec),
                    "score": 1.0 - (i * 0.1)
                }
                for i, rec in enumerate(raw_recommendations[:5])
            ]
            
            return jsonify({"recommendations": formatted_recs})
            
        # Fallback to basic recommendations
        return jsonify({"recommendations": generate_fallback_recommendations(input_text)})
    
    except Exception as e:
        print(f"Error generating recommendations: {str(e)}")
        return jsonify({"error": str(e), "recommendations": []})


def categorize_prompt(prompt):
    # Simple categorization function - replace with your actual implementation
    if re.search(r'\b(portrait|painting|art)\b', prompt, re.I):
        return 'Art & Portraits'
    elif re.search(r'\b(concept|design)\b', prompt, re.I):
        return 'Concept Design'
    elif re.search(r'\b(fantasy|magical|dragon)\b', prompt, re.I):
        return 'Fantasy'
    elif re.search(r'\b(landscape|nature|scenery)\b', prompt, re.I):
        return 'Landscapes'
    elif re.search(r'\b(animal|creature)\b', prompt, re.I):
        return 'Animals'
    else:
        return 'Other'

def rank_by_preferences(recommendations, preferences):
    # Score recommendations based on preferences
    scored_recs = []
    for rec in recommendations:
        score = 0
        for i, pref in enumerate(preferences):
            weight = len(preferences) - i  # Higher weights for higher ranked preferences
            
            # Check if preference keywords are in the recommendation
            if pref == 'background' and re.search(r'\b(background|scene|setting)\b', rec, re.I):
                score += weight * 2
            elif pref == 'character' and re.search(r'\b(character|person|figure|portrait)\b', rec, re.I):
                score += weight * 2
            elif pref == 'style' and re.search(r'\b(style|artistic|painting)\b', rec, re.I):
                score += weight * 2
            elif pref == 'color' and re.search(r'\b(color|palette|vibrant|tone)\b', rec, re.I):
                score += weight * 2
            elif pref == 'lighting' and re.search(r'\b(light|shadow|bright|dark)\b', rec, re.I):
                score += weight * 2
            elif pref == 'composition' and re.search(r'\b(composition|layout|arrangement)\b', rec, re.I):
                score += weight * 2
        
        scored_recs.append((rec, score))
    
    # Sort by score and return the recommendations
    scored_recs.sort(key=lambda x: x[1], reverse=True)
    return [rec for rec, _ in scored_recs]

def generate_fallback_recommendations(input_text):
    # Generate basic recommendations when the model is not available
    text_lower = input_text.lower()
    recommendations = []
    
    # Art-related recommendations
    if 'portrait' in text_lower or 'painting' in text_lower:
        recommendations.append({
            "id": "art_1",
            "text": "Create a portrait painting with vibrant colors and abstract elements",
            "category": "Art & Portraits",
            "score": 0.95
        })
        recommendations.append({
            "id": "art_2",
            "text": "Generate a digital painting with surrealist themes",
            "category": "Art & Portraits",
            "score": 0.92
        })
    
    # Fantasy-related recommendations
    if 'fantasy' in text_lower or 'magical' in text_lower or 'dragon' in text_lower:
        recommendations.append({
            "id": "fantasy_1",
            "text": "Create a fantasy scene with dragons and castle in the mountains",
            "category": "Fantasy",
            "score": 0.94
        })
        recommendations.append({
            "id": "fantasy_2",
            "text": "Generate an image of a magical forest with glowing elements",
            "category": "Fantasy",
            "score": 0.90
        })
    
    # Add default recommendations if none matched
    if not recommendations:
        recommendations.append({
            "id": "default_1",
            "text": "Create a futuristic cityscape with neon lights",
            "category": "Cityscape",
            "score": 0.85
        })
        recommendations.append({
            "id": "default_2",
            "text": "Generate an image of a sunset over the ocean",
            "category": "Landscape",
            "score": 0.82
        })
    
    return recommendations

@app.route('/api/categories', methods=['GET'])
def get_categories():
    return jsonify({"categories": categories})

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    print(f"Received registration data: {data}")
    
    if not all(key in data for key in ['name', 'email', 'password']):
        print(f"Missing fields in registration data. Received keys: {data.keys()}")
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = None
    cursor = None
    try:
        print("Attempting database connection...")
        conn = get_db_connection()
        if not conn:
            print("Database connection failed in registration")
            return jsonify({'error': 'Database connection failed'}), 500
            
        print("Creating database cursor...")
        cursor = conn.cursor(dictionary=True)
        
        # Check if email already exists
        print(f"Checking if email exists: {data['email']}")
        cursor.execute('SELECT * FROM User WHERE Email = %s', (data['email'],))
        if cursor.fetchone():
            print(f"Email already exists: {data['email']}")
            return jsonify({'error': 'Email already registered'}), 409
        
        # Hash password
        print("Hashing password...")
        hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        
        # Insert new user
        print("Inserting new user...")
        insert_query = 'INSERT INTO User (Name, Email, Password) VALUES (%s, %s, %s)'
        values = (data['name'], data['email'], hashed_password)
        print(f"Query: {insert_query}, Values: {values}")
        
        cursor.execute(insert_query, values)
        conn.commit()
        print("User successfully inserted")
        
        return jsonify({'message': 'Registration successful'}), 201
        
    except mysql.connector.Error as e:
        print(f'Database error in registration: {str(e)}')
        print(f'Error code: {e.errno}')
        print(f'SQLSTATE: {e.sqlstate}')
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    except Exception as e:
        print(f'Unexpected error in registration: {str(e)}')
        import traceback
        print(f'Traceback: {traceback.format_exc()}')
        return jsonify({'error': 'Registration failed'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'})

@app.route('/api/auth/check', methods=['GET'])
def check_auth():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database error'}), 500
            
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT UserID, Name, Email FROM User WHERE UserID = %s', (session['user_id'],))
        user = cursor.fetchone()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
            
        return jsonify({
            'id': user['UserID'],
            'name': user['Name'],
            'email': user['Email']
        })
    except Exception as e:
        print(f'Auth check error: {str(e)}')
        return jsonify({'error': 'Server error'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    
    if not all(key in data for key in ['email', 'password']):
        return jsonify({'error': 'Missing email or password'}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get user by email
        cursor.execute('SELECT * FROM User WHERE Email = %s', (data['email'],))
        user = cursor.fetchone()
        
        if user and bcrypt.check_password_hash(user['Password'], data['password']):
            session['user_id'] = user['UserID']
            return jsonify({
                'message': 'Login successful',
                'user': {
                    'id': user['UserID'],
                    'name': user['Name'],
                    'email': user['Email']
                }
            })
        else:
            return jsonify({'error': 'Invalid email or password'}), 401
            
    except Exception as e:
        print(f'Login error: {str(e)}')
        return jsonify({'error': 'Login failed'}), 500
    finally:
        cursor.close()
        conn.close()

# @app.route('/api/statistics', methods=['GET'])
# def get_statistics():
#     try:
#         print("Calculating statistics...")
        
#         # Count unique primary prompts, meaning it gets rid of the repeated ones 
#         primary_prompts = df['primary_prompt'].dropna().unique().tolist()
#         total_primary = len(primary_prompts)
#         print(total_primary)
        
#         # Count satellite prompts
#         satellite_cols = [col for col in df.columns if col.startswith('satellite_')]
#         total_satellite = df[satellite_cols].count().sum()
        
#         # Calculate average satellites per primary
#         avg_satellites = total_satellite / total_primary if total_primary > 0 else 0
        
#         # Category distribution
#         category_dist = {}
#         for prompt in primary_prompts:
#             category = categorize_prompt(prompt)
#             if category not in category_dist:
#                 category_dist[category] = 0
#             category_dist[category] += 1
        
#         # Prompt length distribution
#         length_dist = {
#             'Short (1-5 words)': 0,
#             'Medium (6-15 words)': 0,
#             'Long (16+ words)': 0
#         }
        
#         for prompt in primary_prompts:
#             word_count = len(prompt.split())
#             if word_count <= 5:
#                 length_dist['Short (1-5 words)'] += 1
#             elif word_count <= 15:
#                 length_dist['Medium (6-15 words)'] += 1
#             else:
#                 length_dist['Long (16+ words)'] += 1
        
#         return jsonify({
#             'totalPrimaryPrompts': total_primary,
#             'totalSatellitePrompts': int(total_satellite),
#             'avgSatellitesPerPrimary': float(avg_satellites),
#             'categoryDistribution': category_dist,
#             'promptLengthDistribution': length_dist
#         })
#     except Exception as e:
#         import traceback
#         print(f"Error calculating statistics: {str(e)}")
#         print(traceback.format_exc())  # Print full stack trace
        
#         # Return default statistics in case of error
#         return jsonify({
#             'totalPrimaryPrompts': 0,
#             'totalSatellitePrompts': 0,
#             'avgSatellitesPerPrimary': 0,
#             'categoryDistribution': {},
#             'promptLengthDistribution': {
#                 'Short (1-5 words)': 0, 
#                 'Medium (6-15 words)': 0, 
#                 'Long (16+ words)': 0
#             }
#         }), 200  # Force 200 OK status even on error


if __name__ == '__main__':
    app.run(debug=True, port=5000)