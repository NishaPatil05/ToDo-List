from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your secret key here'

# File to store tasks
TASKS_FILE = 'tasks.json'

def load_tasks():
   
    if os.path.exists(TASKS_FILE):
        try:
            with open(TASKS_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []

def save_tasks(tasks):
    
    try:
        with open(TASKS_FILE, 'w') as f:
            json.dump(tasks, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving tasks: {e}")
        return False

@app.route('/')
def index():
    
    tasks = load_tasks()
    return render_template('index.html', tasks=tasks)

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    
    tasks = load_tasks()
    return jsonify(tasks)

@app.route('/api/tasks', methods=['POST'])
def add_task():
    
    data = request.get_json()
    
    if not data or 'description' not in data:
        return jsonify({'error': 'Task description is required'}), 400
    
    description = data['description'].strip()
    if not description:
        return jsonify({'error': 'Task description cannot be empty'}), 400
    
    tasks = load_tasks()
    
    # Generate new ID
    new_id = max([task['id'] for task in tasks], default=0) + 1
    
    new_task = {
        'id': new_id,
        'description': description,
        'completed': False,
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    tasks.append(new_task)
    
    if save_tasks(tasks):
        return jsonify(new_task), 201
    else:
        return jsonify({'error': 'Failed to save task'}), 500

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """API endpoint to update a task (toggle completion)"""
    tasks = load_tasks()
    
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if not task:
        return jsonify({'error': f'Task with ID {task_id} not found'}), 404
    
    data = request.get_json()
    
    if 'completed' in data:
        task['completed'] = data['completed']
    
    if 'description' in data:
        description = data['description'].strip()
        if description:
            task['description'] = description
    
    if save_tasks(tasks):
        return jsonify(task)
    else:
        return jsonify({'error': 'Failed to update task'}), 500

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
   
    tasks = load_tasks()
    
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if not task:
        return jsonify({'error': f'Task with ID {task_id} not found'}), 404
    
    tasks = [t for t in tasks if t['id'] != task_id]
    
    if save_tasks(tasks):
        return jsonify({'message': 'Task deleted successfully', 'task': task})
    else:
        return jsonify({'error': 'Failed to delete task'}), 500

@app.route('/api/tasks/stats', methods=['GET'])
def get_stats():
   
    tasks = load_tasks()
    total = len(tasks)
    completed = len([t for t in tasks if t['completed']])
    pending = total - completed
    
    return jsonify({
        'total': total,
        'completed': completed,
        'pending': pending
    })

@app.errorhandler(404)
def not_found(error):
   
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Create tasks file if it doesn't exist
    if not os.path.exists(TASKS_FILE):
        save_tasks([])
    
    
    
    app.run(debug=True, host='0.0.0.0', port=5000)