import os
from flask import Flask, url_for, session, render_template, jsonify, request, redirect
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
import models
import ai_oracle

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Configure OAuth
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    access_token_url='https://accounts.google.com/o/oauth2/token',
    access_token_params=None,
    authorize_url='https://accounts.google.com/o/oauth2/auth',
    authorize_params=None,
    api_base_url='https://www.googleapis.com/oauth2/v1/',
    userinfo_endpoint='https://openidconnect.googleapis.com/v1/userinfo',
    client_kwargs={'scope': 'openid email profile'},
)

@app.route('/')
def index():
    decks = models.get_decks()
    return render_template('index.html', decks=decks)

@app.route('/draw')
def draw():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    deck_id = request.args.get('deck_id', type=int)
    num_cards = request.args.get('num_cards', default=1, type=int)

    # Draw cards and store them in the session
    cards = models.draw_cards(deck_id, num_cards)
    session['drawn_cards'] = [dict(c) for c in cards]

    # Return the cards to the frontend to be displayed
    return jsonify(session['drawn_cards'])

@app.route('/session', methods=['GET', 'POST'])
def manage_session():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    user_id = session['user']['id']
    if request.method == 'POST':
        # Create a new session
        session_id = models.create_chat_session(user_id)
        session['chat_session_id'] = session_id
        return jsonify({'session_id': session_id})

    # Get current session
    return jsonify({'session_id': session.get('chat_session_id')})


@app.route('/chat', methods=['POST'])
def chat():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    if 'chat_session_id' not in session:
        return jsonify({'error': 'No active session'}), 400

    user = session['user']
    chat_session_id = session['chat_session_id']
    user_message = request.json['message']

    # Enforce message limits
    message_count = models.get_session_message_count(chat_session_id)
    limit = 20 if user['subscription_tier'] == 'free' else 100
    if message_count >= limit:
        models.lock_session(chat_session_id)
        return jsonify({'reply': 'This session has reached its message limit and is now locked.'}), 403

    # Save user message
    models.save_message(chat_session_id, 'user', user_message)

    # Get conversation history for the AI
    conversation_history = models.get_messages(chat_session_id)

    # Get drawn cards from session and clear them after use
    drawn_cards = session.pop('drawn_cards', None)

    # Get AI response
    ai_response = ai_oracle.get_oracle_response(user_message, conversation_history, drawn_cards)

    # Save AI message
    models.save_message(chat_session_id, 'ai', ai_response)

    return jsonify({'reply': ai_response})


@app.route('/login')
def login():
    redirect_uri = url_for('authorize', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/authorize')
def authorize():
    token = google.authorize_access_token()
    user_info = google.get('userinfo').json()
    user = models.find_or_create_user(
        google_id=user_info['id'],
        name=user_info['name'],
        email=user_info['email'],
        profile_pic=user_info['picture']
    )
    session['user'] = dict(user)
    return redirect('/')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/history')
def history():
    if 'user' not in session:
        return redirect(url_for('login'))
    user_id = session['user']['id']
    sessions = models.get_user_sessions(user_id)
    return render_template('history.html', sessions=sessions)

@app.route('/session/<int:session_id>')
def view_session(session_id):
    if 'user' not in session:
        return redirect(url_for('login'))

    # Basic security check: ensure the session belongs to the current user
    chat_session = models.get_session(session_id)
    if not chat_session or chat_session['user_id'] != session['user']['id']:
        return "Unauthorized", 403

    messages = models.get_messages(session_id)
    return render_template('view_session.html', messages=messages)

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user' not in session:
        return redirect(url_for('login'))

    user_id = session['user']['id']
    if request.method == 'POST':
        new_tier = request.form['subscription_tier']
        if new_tier in ['free', 'paid']:
            models.update_user_subscription(user_id, new_tier)
            # Update user info in session
            session['user']['subscription_tier'] = new_tier
        return redirect(url_for('settings'))

    return render_template('settings.html', user=session['user'])


if __name__ == '__main__':
    app.run(debug=True)