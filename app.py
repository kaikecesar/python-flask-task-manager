# Core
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

    normalized_params = __validate_and_normalize_create_task_params(body)

    new_task: Task = Task(
        id=uuid.uuid4(),
        title=normalized_params['title'],
        description=normalized_params.get('description', '')
    )

    tasks.append(new_task)

    return jsonify({
        'message': 'New task successfully created',
        'status': 201,
    })

# LIST
@app.get('/tasks')
def list_tasks():
    return jsonify([task.__dict__ for task in tasks]), 200

# GET TASK
@app.get('/tasks/<id_task>')
def get_task(id_task):
    if not isinstance(id_task, str):
        abort(400, description='Invalid type: id_task must be a string')

    task: Task | None = next((item for item in tasks if str(item.id) == id_task), None)

    if not task:
        abort(404, description=f'Resource not found: {id_task}')

    return jsonify(task.__dict__), 200

def __validate_and_normalize_create_task_params(body):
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

if __name__ == '__main__':
    app.run(debug=True)
