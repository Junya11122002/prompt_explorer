from flask import Blueprint, request, jsonify
from database import get_db
import mysql.connector
from datetime import datetime
from auth import login_required

tasks = Blueprint('tasks', __name__)

@tasks.route('/api/tasks', methods=['POST'])
@login_required
def create_task():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    try:
        data = request.get_json()
        title = data.get('title')
        status = data.get('status', 'in_progress')
        user_id = request.user_id  # From login_required decorator

        if not title:
            return jsonify({'error': 'Title is required'}), 400

        # Insert task
        cursor.execute(
            'INSERT INTO Task (UserID, Title, Status, Time) VALUES (%s, %s, %s, %s)',
            (user_id, title, status, datetime.now())
        )
        db.commit()
        task_id = cursor.lastrowid

        return jsonify({
            'message': 'Task created successfully',
            'taskId': task_id
        }), 201

    except mysql.connector.Error as err:
        print(f"Database error: {err}")
        return jsonify({'error': 'Database error occurred'}), 500
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': 'An error occurred'}), 500
    finally:
        cursor.close()

@tasks.route('/api/tasks/<int:task_id>', methods=['GET'])
@login_required
def get_task(task_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    try:
        # Get task
        cursor.execute(
            'SELECT * FROM Task WHERE TaskID = %s AND UserID = %s',
            (task_id, request.user_id)
        )
        task = cursor.fetchone()

        if not task:
            return jsonify({'error': 'Task not found'}), 404

        # Get associated prompts
        cursor.execute(
            '''
            SELECT p.* FROM Prompt p
            JOIN Task_Prompt tp ON p.PromptID = tp.PromptID
            WHERE tp.TaskID = %s
            ''',
            (task_id,)
        )
        prompts = cursor.fetchall()

        task['prompts'] = prompts
        return jsonify(task), 200

    except mysql.connector.Error as err:
        print(f"Database error: {err}")
        return jsonify({'error': 'Database error occurred'}), 500
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': 'An error occurred'}), 500
    finally:
        cursor.close()

@tasks.route('/api/tasks/<int:task_id>', methods=['PUT'])
@login_required
def update_task(task_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    try:
        data = request.get_json()
        status = data.get('status')

        if not status:
            return jsonify({'error': 'Status is required'}), 400

        # Update task
        cursor.execute(
            'UPDATE Task SET Status = %s WHERE TaskID = %s AND UserID = %s',
            (status, task_id, request.user_id)
        )
        db.commit()

        if cursor.rowcount == 0:
            return jsonify({'error': 'Task not found'}), 404

        return jsonify({'message': 'Task updated successfully'}), 200

    except mysql.connector.Error as err:
        print(f"Database error: {err}")
        return jsonify({'error': 'Database error occurred'}), 500
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': 'An error occurred'}), 500
    finally:
        cursor.close()
