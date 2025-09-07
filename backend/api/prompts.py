from flask import Blueprint, request, jsonify
from database import get_db
import mysql.connector
from datetime import datetime
from auth import login_required

prompts = Blueprint('prompts', __name__)

@prompts.route('/api/prompts', methods=['POST'])
@login_required
def create_prompt():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    try:
        data = request.get_json()
        content = data.get('content')
        prompt_type = data.get('type')
        category = data.get('category')
        task_id = data.get('taskId')

        if not all([content, prompt_type, category]):
            return jsonify({'error': 'Content, type, and category are required'}), 400

        # Start transaction
        cursor.execute('START TRANSACTION')

        # Insert prompt
        cursor.execute(
            'INSERT INTO Prompt (Content, Type, Category, Time) VALUES (%s, %s, %s, %s)',
            (content, prompt_type, category, datetime.now())
        )
        prompt_id = cursor.lastrowid

        # If task_id is provided, create task-prompt association
        if task_id:
            try:
                cursor.execute(
                    'INSERT INTO Task_Prompt (TaskID, PromptID) VALUES (%s, %s)',
                    (task_id, prompt_id)
                )
            except mysql.connector.Error as err:
                if err.errno == 1452:  # Foreign key constraint error
                    cursor.execute('ROLLBACK')
                    return jsonify({'error': 'Invalid task ID'}), 400
                raise

        # Commit transaction
        cursor.execute('COMMIT')

        return jsonify({
            'message': 'Prompt saved successfully',
            'promptId': prompt_id
        }), 201

    except mysql.connector.Error as err:
        cursor.execute('ROLLBACK')
        print(f"Database error: {err}")
        return jsonify({'error': 'Database error occurred'}), 500
    except Exception as e:
        cursor.execute('ROLLBACK')
        print(f"Error: {e}")
        return jsonify({'error': 'An error occurred'}), 500
    finally:
        cursor.close()

@prompts.route('/api/prompts/<int:prompt_id>', methods=['GET'])
@login_required
def get_prompt(prompt_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    try:
        # Get prompt and its associated task
        cursor.execute(
            '''
            SELECT p.*, t.TaskID, t.Title as TaskTitle 
            FROM Prompt p
            LEFT JOIN Task_Prompt tp ON p.PromptID = tp.PromptID
            LEFT JOIN Task t ON tp.TaskID = t.TaskID
            WHERE p.PromptID = %s
            ''',
            (prompt_id,)
        )
        prompt = cursor.fetchone()

        if not prompt:
            return jsonify({'error': 'Prompt not found'}), 404

        return jsonify(prompt), 200

    except mysql.connector.Error as err:
        print(f"Database error: {err}")
        return jsonify({'error': 'Database error occurred'}), 500
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': 'An error occurred'}), 500
    finally:
        cursor.close()
