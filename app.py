# Libraries
from flask import Flask

# Setup application
app: Flask = Flask(__name__)

@app.route('/welcome')
def welcome() -> str:
    return 'Welcome!'

if __name__ == '__main__':
    app.run(debug=True)
