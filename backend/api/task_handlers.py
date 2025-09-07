from flask import Blueprint, request, jsonify, session
from database import get_db
import mysql.connector
from datetime import datetime
from auth import login_required
import pandas as pd
import os

# Load task-specific datasets
try:
    text_df = pd.read_csv('./datasets/text_prompts.csv')
    image_df = pd.read_csv('./datasets/image_prompts.csv')
    code_df = pd.read_csv('./datasets/code_prompts.csv')
    chat_df = pd.read_csv('./datasets/chat_prompts.csv')
    print("Loaded all task-specific datasets")
except Exception as e:
    print(f"Error loading datasets: {str(e)}")
    # Create empty dataframes
    text_df = pd.DataFrame(columns=['prompt'])
    image_df = pd.DataFrame(columns=['prompt'])
    code_df = pd.DataFrame(columns=['prompt'])
    chat_df = pd.DataFrame(columns=['prompt'])
    
    # Add some sample prompts
    text_df['prompt'] = [
        'Write a story about a magical forest',
        'Create a poem about the ocean',
        'Describe a futuristic city',
        'Write a dialogue between two time travelers'
    ]
    
    image_df['prompt'] = [
        'A serene landscape with mountains and a lake',
        'A cyberpunk city at night with neon lights',
        'A fantasy creature in a magical forest',
        'An abstract representation of emotions'
    ]
    
    code_df['prompt'] = [
        'Create a function to sort an array efficiently',
        'Implement a REST API endpoint',
        'Design a database schema for a social media app',
        'Write a machine learning model for text classification'
    ]
    
    chat_df['prompt'] = [
        'How would you explain quantum physics to a child?',
        'What are the best practices for sustainable living?',
        'Can you help me understand blockchain technology?',
        'What are the key principles of effective communication?'
    ]

task_handlers = Blueprint('task_handlers', __name__)

def create_task_prompt(task_type, prompt_content, user_id):
    """Helper function to create a task and its associated prompt"""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    try:
        cursor.execute('START TRANSACTION')

        # Create task
        cursor.execute(
            'INSERT INTO Task (UserID, Title, Status, Time) VALUES (%s, %s, %s, %s)',
            (user_id, task_type, 'in_progress', datetime.now())
        )
        task_id = cursor.lastrowid

        # Create prompt
        cursor.execute(
            'INSERT INTO Prompt (Content, Type, Category, Time) VALUES (%s, %s, %s, %s)',
            (prompt_content, task_type.lower().replace(' ', '_'), task_type, datetime.now())
        )
        prompt_id = cursor.lastrowid

        # Create task-prompt association
        cursor.execute(
            'INSERT INTO Task_Prompt (TaskID, PromptID) VALUES (%s, %s)',
            (task_id, prompt_id)
        )

        cursor.execute('COMMIT')
        return task_id, prompt_id

    except Exception as e:
        cursor.execute('ROLLBACK')
        raise e
    finally:
        cursor.close()

@task_handlers.route('/api/tasks/text-generation', methods=['POST'])
@login_required
def text_generation():
    try:
        data = request.get_json()
        prompt_content = data.get('content')

        if not prompt_content:
            return jsonify({'error': 'Prompt content is required'}), 400

        task_id, prompt_id = create_task_prompt('Text Generation', prompt_content, request.user_id)

        return jsonify({
            'message': 'Text generation task created',
            'taskId': task_id,
            'promptId': prompt_id
        }), 201

    except Exception as e:
        print(f"Error in text generation: {str(e)}")
        return jsonify({'error': 'Failed to process text generation task'}), 500

@task_handlers.route('/api/tasks/image-generation', methods=['POST'])
@login_required
def image_generation():
    try:
        data = request.get_json()
        prompt_content = data.get('content')

        if not prompt_content:
            return jsonify({'error': 'Image prompt content is required'}), 400

        task_id, prompt_id = create_task_prompt('Image Generation', prompt_content, request.user_id)

        return jsonify({
            'message': 'Image generation task created',
            'taskId': task_id,
            'promptId': prompt_id
        }), 201

    except Exception as e:
        print(f"Error in image generation: {str(e)}")
        return jsonify({'error': 'Failed to process image generation task'}), 500

@task_handlers.route('/api/tasks/code-assistant', methods=['POST'])
@login_required
def code_assistant():
    try:
        data = request.get_json()
        prompt_content = data.get('content')

        if not prompt_content:
            return jsonify({'error': 'Code prompt content is required'}), 400

        task_id, prompt_id = create_task_prompt('Code Assistant', prompt_content, request.user_id)

        return jsonify({
            'message': 'Code assistance task created',
            'taskId': task_id,
            'promptId': prompt_id
        }), 201

    except Exception as e:
        print(f"Error in code assistant: {str(e)}")
        return jsonify({'error': 'Failed to process code assistance task'}), 500

@task_handlers.route('/api/tasks/chat-conversation', methods=['POST'])
@login_required
def chat_conversation():
    try:
        data = request.get_json()
        prompt_content = data.get('content')

        if not prompt_content:
            return jsonify({'error': 'Chat prompt content is required'}), 400

        task_id, prompt_id = create_task_prompt('Chat Conversation', prompt_content, request.user_id)

        return jsonify({
            'message': 'Chat conversation task created',
            'taskId': task_id,
            'promptId': prompt_id
        }), 201

    except Exception as e:
        print(f"Error in chat conversation: {str(e)}")
        return jsonify({'error': 'Failed to process chat conversation task'}), 500

def generate_suggestions(df, input_prompt, num_per_chain=4):
    """Helper function to generate suggestions from a dataset"""
    try:
        # Sample prompts for each chain
        chain1 = df.sample(n=num_per_chain)['prompt'].tolist()
        chain2 = df.sample(n=num_per_chain)['prompt'].tolist()
        chain3 = df.sample(n=num_per_chain)['prompt'].tolist()
        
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

@task_handlers.route('/api/tasks/text-generation/suggest', methods=['POST'])
@login_required
def suggest_text_prompts():
    try:
        data = request.get_json()
        if not data or 'content' not in data:
            return jsonify({'error': 'Missing prompt content'}), 400

        satellites = generate_suggestions(text_df, data['content'])
        return jsonify({
            'satellites': satellites,
            'message': 'Text generation suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error in text suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500

@task_handlers.route('/api/tasks/image-generation/suggest', methods=['POST'])
@login_required
def suggest_image_prompts():
    try:
        data = request.get_json()
        if not data or 'content' not in data:
            return jsonify({'error': 'Missing prompt content'}), 400

        satellites = generate_suggestions(image_df, data['content'])
        return jsonify({
            'satellites': satellites,
            'message': 'Image generation suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error in image suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500

@task_handlers.route('/api/tasks/text-generation/suggest', methods=['POST'])
@login_required
def suggest_text_prompts():
    try:
        data = request.get_json()
        if not data or 'content' not in data:
            return jsonify({'error': 'Missing prompt content'}), 400

        satellites = generate_suggestions(text_df, data['content'])
        return jsonify({
            'satellites': satellites,
            'message': 'Text generation suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error in text suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500

@task_handlers.route('/api/tasks/code-assistant/suggest', methods=['POST'])
@login_required
def suggest_code_prompts():
    try:
        data = request.get_json()
        if not data or 'content' not in data:
            return jsonify({'error': 'Missing prompt content'}), 400

        satellites = generate_suggestions(code_df, data['content'])
        return jsonify({
            'satellites': satellites,
            'message': 'Code assistant suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error in code suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500

@task_handlers.route('/api/tasks/chat-conversation/suggest', methods=['POST'])
@login_required
def suggest_chat_prompts():
    try:
        data = request.get_json()
        if not data or 'content' not in data:
            return jsonify({'error': 'Missing prompt content'}), 400

        satellites = generate_suggestions(chat_df, data['content'])
        return jsonify({
            'satellites': satellites,
            'message': 'Chat conversation suggestions generated successfully'
        }), 200
    except Exception as e:
        print(f"Error in chat suggestions: {str(e)}")
        return jsonify({'error': 'Failed to generate suggestions'}), 500
