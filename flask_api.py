"""
Flask API Backend for Interactive Fiction Engine
Connects the LangGraph engine to the HTML dashboard
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from interactive_fiction_engine import InteractiveFictionEngine
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Store active story sessions
sessions = {}
engine = None


@app.route('/')
def index():
    """Serve the HTML dashboard"""
    return send_from_directory('.', 'index.html')


@app.route('/api/start-story', methods=['POST'])
def start_story():
    """Initialize a new story"""
    global engine
    
    data = request.json
    story_prompt = data.get('story_prompt', 'A mysterious adventure begins...')
    genre = data.get('genre', 'adventure')
    
    try:
        # Initialize the engine
        print(f"Starting story: {story_prompt[:50]}...")
        engine = InteractiveFictionEngine(
            model_name="llama-3.1-8b-instant",
            temperature=0.8
        )
        
        # Start the story
        result = engine.start_story(story_prompt, genre=genre)
        
        # Store the session
        session_id = "default"  # In production, generate unique IDs
        sessions[session_id] = {
            'engine': engine,
            'state': result['state']
        }
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'scene': result['scene'],
            'choices': result['choices'],
            'scene_number': result['scene_number'],
            'complete': result['complete']
        })
    
    except Exception as e:
        print(f"Error starting story: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/make-choice', methods=['POST'])
def make_choice():
    """Process a user's choice and continue the story"""
    data = request.json
    session_id = data.get('session_id', 'default')
    choice_index = data.get('choice_index')
    
    if session_id not in sessions:
        return jsonify({
            'success': False,
            'error': 'Session not found'
        }), 404
    
    try:
        session = sessions[session_id]
        engine = session['engine']
        current_state = session['state']
        
        print(f"Processing choice {choice_index}...")
        
        # Make the choice
        result = engine.make_choice(current_state, choice_index)
        
        # Update the session state
        session['state'] = result['state']
        
        return jsonify({
            'success': True,
            'scene': result['scene'],
            'choices': result['choices'],
            'scene_number': result['scene_number'],
            'complete': result['complete']
        })
    
    except Exception as e:
        print(f"Error making choice: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/get-summary', methods=['POST'])
def get_summary():
    """Get a summary of the story so far"""
    data = request.json
    session_id = data.get('session_id', 'default')
    
    if session_id not in sessions:
        return jsonify({
            'success': False,
            'error': 'Session not found'
        }), 404
    
    try:
        session = sessions[session_id]
        engine = session['engine']
        current_state = session['state']
        
        summary = engine.get_story_summary(current_state)
        
        return jsonify({
            'success': True,
            'summary': summary
        })
    
    except Exception as e:
        print(f"Error generating summary: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/get-state', methods=['POST'])
def get_state():
    """Get current story state"""
    data = request.json
    session_id = data.get('session_id', 'default')
    
    if session_id not in sessions:
        return jsonify({
            'success': False,
            'error': 'Session not found'
        }), 404
    
    session = sessions[session_id]
    state = session['state']
    
    return jsonify({
        'success': True,
        'scene_number': state['scene_number'],
        'choices_made': state['choices_made'],
        'story_complete': state['story_complete'],
        'key_facts': state.get('key_facts', []),
        'characters_met': state.get('characters_met', []),
        'inventory': state.get('inventory', [])
    })


if __name__ == '__main__':
    print("=" * 60)
    print("INTERACTIVE FICTION ENGINE - API SERVER")
    print("=" * 60)
    print("Starting Flask server...")
    print("Dashboard available at: http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, port=5000)