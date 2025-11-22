import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, send


app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})
# Для production укажите origins на ваш Netlify домен
socketio = SocketIO(app, cors_allowed_origins='*')


# Простая история в памяти (demo)
MAX_HISTORY = 200
history = []


@app.route('/')
def index():
    return jsonify({'ok': True, 'message': 'Simple chat backend'})


@app.route('/history')
def get_history():
    return jsonify(history[-MAX_HISTORY:])


@socketio.on('connect')
def handle_connect():
    print('client connected')


@socketio.on('disconnect')
def handle_disconnect():
    print('client disconnected')


@socketio.on('message')
def handle_message(msg):
    print('message', msg)


username = msg.get('username', 'Гость')[:50]
text = msg.get('text', '')[:2000]
time = msg.get('time')
entry = {'username': username, 'text': text, 'time': time}
history.append(entry)
# ограничиваем историю
if len(history) > MAX_HISTORY:
    del history[0]
# шлём всем
send(entry, broadcast=True)


if __name__ == '__main__':
# При деплое на Render используйте Procfile с gunicorn + eventlet.
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, host='0.0.0.0', port=port)