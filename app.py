# Core
import uuid

# Libraries
from flask import Flask, request, jsonify, abort

# Models
from models.tasks import Task

# Setup application
app: Flask = Flask(__name__)

tasks: list[Task] = []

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
