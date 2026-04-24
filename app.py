# Core
import time
import uuid
import json

# Libraries
from flask import Flask, request, jsonify, abort

# Models
from models.tasks import Task

# Setup application
app: Flask = Flask(__name__)

# Load database
DATABASE_URL: str = 'database/db.json'

class Database():
    @staticmethod
    def build_database():
        print('Called first')
        try:
            with open(DATABASE_URL, "x") as database_file:
                json.dump({}, database_file, indent=4)
        except FileExistsError:
            print(f'[DEBUG] File building - File {DATABASE_URL} already exists')

    @staticmethod
    def read(table_name):
        with open(DATABASE_URL, 'r') as database_file:
            data = json.load(database_file)
            if data.get(table_name) is None:
                with open(DATABASE_URL, 'w') as database_file:
                    data[table_name] = []
                    json.dump(data, database_file, indent=4)
                    return data[table_name]
            else:
                return data[table_name]

    @staticmethod
    def save(table_name, data):
        read_data = None

        with open(DATABASE_URL, 'r') as database_file:
            read_data = json.load(database_file)

        with open(DATABASE_URL, 'w') as database_file:
            read_data[table_name] = data
            json.dump(read_data, database_file, indent=4)


Database.build_database()
connection = Database()
tasks: list[Task] = connection.read('tasks')

# POST
@app.post('/tasks')
def create_task():
    body = request.get_json()

    normalized_params = _validate_and_normalize_create_task_params(body)

    new_task: Task = Task(
        id=str(uuid.uuid4()),
        title=normalized_params['title'],
        description=normalized_params.get('description')
    )

    tasks.append(new_task)

    connection.save('tasks', [task.__dict__ for task in tasks])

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

    task.title = normalized_params.get('title') if normalized_params.get('title') else task.title
    task.description = normalized_params.get('description') if normalized_params.get('description') else task.description
    task.completed_at = int(time.time()) if normalized_params.get('completed') else task.completed_at
    task.updated_at = int(time.time())

    connection.save('tasks', [task.__dict__ for task in tasks])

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

    connection.save('tasks', [task.__dict__ for task in tasks])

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

    if title is not None and not isinstance(title, str):
        abort(400, description='Invalid type: title must be a string')
    if description is not None and not isinstance(description, str):
        abort(400, description='Invalid type: description must be a string')
    if completed is not None and not isinstance(completed, bool):
        abort(400, description='Invalid type: completed must be a bool')

    if description is not None:
        normalized_params['description'] = description
    if completed is not None:
        normalized_params['completed'] = completed
    if title is not None:
        normalized_params['title'] = title

    return normalized_params

if __name__ == '__main__':
    app.run(debug=True)
