# Core
import time
import uuid

# Libraries
from flask import Flask, request, jsonify, abort

# Models
from models.tasks import Task

# Setup application
app: Flask = Flask(__name__)

tasks: list[Task] = []

# POST
@app.post('/tasks')
def create_task():
    body = request.get_json()

    normalized_params = _validate_and_normalize_create_task_params(body)

    new_task: Task = Task(
        id=uuid.uuid4(),
        title=normalized_params['title'],
        description=normalized_params.get('description')
    )

    tasks.append(new_task)

    return jsonify({ 'message': 'New task successfully created' }), 201

# LIST
@app.get('/tasks')
def list_tasks():
    return jsonify(
        [task.__dict__ for task in tasks if task.deleted_at == None],
    ), 200

# GET TASK
@app.get('/tasks/<id_task>')
def get_task(id_task):
    task: Task | None = next(
        (item for item in tasks if str(item.id) == id_task and item.deleted_at == None),
        None,
    )

    if not task:
        abort(404, description=f'Resource not found: {id_task}')

    return jsonify(task.__dict__), 200

# UPDATE
@app.put('/tasks/<id_task>')
def update_task(id_task):
    task: Task | None = next(
        (item for item in tasks if str(item.id) == id_task),
        None,
    )

    if not task:
        abort(404, description=f'Task not found: {id_task}')

    body = request.get_json()
    normalized_params = _validate_and_normalize_update_task_params(body)

    task.title = normalized_params['title']
    task.description = normalized_params.get('description')
    task.completed_at = int(time.time()) if normalized_params.get('completed') else None
    task.updated_at = int(time.time())

    return jsonify({'message': 'Task successfully udpated'}), 200

# DELETE
@app.delete('/tasks/<id_task>')
def delete_task(id_task):
    task: Task | None = next(
        (item for item in tasks if str(item.id) == id_task),
        None,
    )

    if not task:
        abort(404, description=f'Task not found: {id_task}')

    task.deleted_at = int(time.time())

    return jsonify({'message': 'Task successfully deleted'}), 200

def _validate_and_normalize_create_task_params(body):
    normalized_params = {}

    if not body:
        abort(400, description='Request body is required')

    title = body.get('title')
    description = body.get('description')

    if not title:
        abort(400, description='Missing required field: title')
    if not isinstance(title, str):
        abort(400, description='Invalid type: title must be a string')
    if description is not None and not isinstance(description, str):
        abort(400, description='Invalid type: description must be a string')

    if description is not None:
        normalized_params['description'] = description

    normalized_params['title'] = title

    return normalized_params

def _validate_and_normalize_update_task_params(body):
    normalized_params = {}

    if not body:
        abort(400, description='Request body is required')

    title = body.get('title')
    description = body.get('description')
    completed = body.get('completed')

    if not title:
        abort(400, description='Missing required field: title')
    if not isinstance(title, str):
        abort(400, description='Invalid type: title must be a string')
    if description is not None and not isinstance(description, str):
        abort(400, description='Invalid type: description must be a string')
    if completed is not None and not isinstance(completed, bool):
        abort(400, description='Invalid type: completed must be a bool')

    if description is not None:
        normalized_params['description'] = description
    if completed is not None:
        normalized_params['completed'] = completed

    normalized_params['title'] = title

    return normalized_params    

if __name__ == '__main__':
    app.run(debug=True)
