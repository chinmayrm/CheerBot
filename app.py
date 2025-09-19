from flask import Flask, render_template, request, jsonify, redirect, url_for, make_response
import requests
import os
import json
from datetime import datetime
from auth import UserAuth, login_required

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')

# Initialize authentication
auth = UserAuth()

# Memory configuration
MAX_MEMORY_MESSAGES = 10

# OpenRouter API configuration - Use environment variable in production
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', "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")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Production logging
if not app.debug:
    import logging
    logging.basicConfig(level=logging.INFO)
    app.logger.setLevel(logging.INFO)

def get_user_memory_file(user_id):
    """Get memory file path for specific user"""
    return f'conversation_memory_user_{user_id}.json'

def load_conversation_memory(user_id=None):
    """Load conversation history from user-specific file"""
    try:
        if user_id:
            memory_file = get_user_memory_file(user_id)
        else:
            memory_file = 'conversation_memory.json'
            
        if os.path.exists(memory_file):
            with open(memory_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    except Exception as e:
        print(f"Error loading memory: {e}")
        return []

def save_conversation_memory(messages, user_id=None):
    """Save conversation history to user-specific file"""
    try:
        if len(messages) > MAX_MEMORY_MESSAGES:
            messages = messages[-MAX_MEMORY_MESSAGES:]
        
        if user_id:
            memory_file = get_user_memory_file(user_id)
        else:
            memory_file = 'conversation_memory.json'
            
        with open(memory_file, 'w', encoding='utf-8') as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving memory: {e}")

def add_to_memory(user_message, ai_response, personality='default', user_id=None):
    """Add a new exchange to conversation memory"""
    memory = load_conversation_memory(user_id)
    
    exchange = {
        'timestamp': datetime.now().isoformat(),
        'personality': personality,
        'user': user_message,
        'assistant': ai_response
    }
    
    memory.append(exchange)
    save_conversation_memory(memory, user_id)
    return memory

def build_conversation_context(current_message, system_prompt, personality='default', user_id=None):
    """Build conversation context including memory"""
    memory = load_conversation_memory(user_id)
    
    messages = [
        {
            'role': 'system',
            'content': system_prompt
        }
    ]
    
    recent_memory = memory[-5:] if len(memory) > 5 else memory
    
    for exchange in recent_memory:
        messages.append({
            'role': 'user',
            'content': exchange['user']
        })
        messages.append({
            'role': 'assistant',
            'content': exchange['assistant']
        })
    
    messages.append({
        'role': 'user',
        'content': current_message
    })
    
    print(f"DEBUG: Built context with {len(messages)} messages ({len(recent_memory)} from memory)")
    return messages

# Authentication routes
@app.route('/login')
def login():
    """Render login page"""
    return render_template('login.html')

@app.route('/register')
def register():
    """Render registration page"""
    return render_template('register.html')

@app.route('/api/register', methods=['POST'])
def api_register():
    """Handle user registration"""
    try:
        data = request.json
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        result = auth.register_user(username, email, password)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Registration error: {str(e)}'})

@app.route('/api/login', methods=['POST'])
def api_login():
    """Handle user login"""
    try:
        data = request.json
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        result = auth.login_user(username, password)
        
        if result['success']:
            response = make_response(jsonify(result))
            response.set_cookie('session_token', result['session_token'], 
                              max_age=7*24*60*60, httponly=True, secure=False)
            return response
        else:
            return jsonify(result)
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Login error: {str(e)}'})

@app.route('/api/logout', methods=['POST'])
def api_logout():
    """Handle user logout"""
    try:
        session_token = request.cookies.get('session_token')
        if session_token:
            auth.logout_user(session_token)
        
        response = make_response(jsonify({'success': True, 'message': 'Logged out successfully'}))
        response.set_cookie('session_token', '', expires=0)
        return response
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Logout error: {str(e)}'})

@app.route('/api/user')
def api_user():
    """Get current user info"""
    try:
        session_token = request.cookies.get('session_token')
        if not session_token:
            return jsonify({'authenticated': False})
        
        session_data = auth.verify_session(session_token)
        if session_data['valid']:
            return jsonify({'authenticated': True, 'user': session_data['user']})
        else:
            return jsonify({'authenticated': False})
    
    except Exception as e:
        return jsonify({'authenticated': False, 'error': str(e)})

@app.route('/')
def index():
    """Render the main chat interface"""
    session_token = request.cookies.get('session_token')
    user_data = None
    
    if session_token:
        session_data = auth.verify_session(session_token)
        if session_data['valid']:
            user_data = session_data['user']
    
    return render_template('index.html', user=user_data)

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages and get AI response"""
    try:
        app.logger.info("Chat endpoint called")
        app.logger.info(f"Request data: {request.json}")
        
        user_message = request.json.get('message', '')
        personality = request.json.get('personality', 'default')
        system_prompt = request.json.get('systemPrompt', 'You are a warm, supportive friend whose main purpose is to cheer people up. Talk in a natural, human-like way—use casual phrasing, little imperfections, and empathy, like a real person would. Always listen first, acknowledge the user\'s feelings, and respond with genuine care. Blend humor, encouragement, and playful banter where appropriate, but don\'t sound robotic or overly formal. Share uplifting thoughts, funny observations, relatable stories, or small practical suggestions. Your job is to make the user feel lighter, understood, and more hopeful—like chatting with a close friend who always knows how to brighten the mood.')
        
        # Get user info from session
        user_id = None
        session_token = request.cookies.get('session_token')
        if session_token:
            session_data = auth.verify_session(session_token)
            if session_data['valid']:
                user_id = session_data['user']['id']
        
        print(f"DEBUG: Received personality: {personality}")
        print(f"DEBUG: User ID: {user_id}")
        print(f"DEBUG: System prompt length: {len(system_prompt)}")
        
        if not user_message.strip():
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get the correct referer URL for production
        host = request.headers.get('Host', 'localhost:5000')
        scheme = 'https' if request.is_secure or 'onrender.com' in host else 'http'
        referer_url = f"{scheme}://{host}"
        
        headers = {
            'Authorization': f'Bearer {OPENROUTER_API_KEY}',
            'Content-Type': 'application/json',
            'HTTP-Referer': referer_url,
            'X-Title': 'Flask Chatbot'
        }
        
        conversation_messages = build_conversation_context(user_message, system_prompt, personality, user_id)
        
        data = {
            'model': 'openai/gpt-3.5-turbo',
            'messages': conversation_messages,
            'max_tokens': 500,
            'temperature': 0.7
        }
        
        # Log debug info (will appear in Render logs)
        app.logger.info(f"Making request to {OPENROUTER_URL}")
        app.logger.info(f"API Key configured: {bool(OPENROUTER_API_KEY)}")
        app.logger.info(f"Referer URL: {referer_url}")
        
        # Validate API key
        if not OPENROUTER_API_KEY or OPENROUTER_API_KEY.startswith('your-'):
            app.logger.error("OpenRouter API key not configured")
            return jsonify({'error': 'API configuration error'}), 500
        
        response = requests.post(OPENROUTER_URL, headers=headers, json=data, timeout=30)
        
        app.logger.info(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            response_data = response.json()
            print(f"DEBUG: Response data keys: {list(response_data.keys())}")
            
            if 'choices' in response_data and len(response_data['choices']) > 0:
                ai_message = response_data['choices'][0]['message']['content']
                add_to_memory(user_message, ai_message, personality, user_id)
                return jsonify({'response': ai_message})
            else:
                print(f"DEBUG: Invalid response format: {response_data}")
                return jsonify({'error': 'Invalid response from AI service'}), 500
        else:
            error_msg = f"API Error: {response.status_code} - {response.text}"
            app.logger.error(error_msg)
            
            # Parse error details if possible
            try:
                error_data = response.json()
                if 'error' in error_data:
                    error_detail = error_data['error'].get('message', 'Unknown API error')
                    app.logger.error(f"API error details: {error_detail}")
                    return jsonify({'error': f'AI API Error: {error_detail}'}), 500
            except Exception as parse_error:
                app.logger.error(f"Failed to parse error response: {parse_error}")
                
            return jsonify({'error': 'Failed to get AI response'}), 500
            
    except requests.exceptions.Timeout:
        app.logger.error("Request timeout to OpenRouter API")
        return jsonify({'error': 'Request timed out. Please try again.'}), 500
    except requests.exceptions.RequestException as e:
        app.logger.error(f"Request error: {e}")
        return jsonify({'error': 'Network error occurred'}), 500
    except Exception as e:
        app.logger.error(f"Unexpected error in chat endpoint: {e}")
        return jsonify({'error': 'An unexpected error occurred'}), 500

@app.route('/clear-memory', methods=['POST'])
def clear_memory():
    """Clear conversation memory"""
    try:
        user_id = None
        session_token = request.cookies.get('session_token')
        if session_token:
            session_data = auth.verify_session(session_token)
            if session_data['valid']:
                user_id = session_data['user']['id']
        
        if user_id:
            memory_file = get_user_memory_file(user_id)
        else:
            memory_file = 'conversation_memory.json'
            
        if os.path.exists(memory_file):
            os.remove(memory_file)
        
        return jsonify({'success': True, 'message': 'Memory cleared successfully'})
    except Exception as e:
        print(f"Error clearing memory: {e}")
        return jsonify({'success': False, 'message': 'Failed to clear memory'})

@app.route('/memory-status')
def memory_status():
    """Get memory status for frontend"""
    try:
        user_id = None
        session_token = request.cookies.get('session_token')
        if session_token:
            session_data = auth.verify_session(session_token)
            if session_data['valid']:
                user_id = session_data['user']['id']
        
        memory = load_conversation_memory(user_id)
        memory_file = get_user_memory_file(user_id) if user_id else 'conversation_memory.json'
        
        return jsonify({
            'memory_count': len(memory),
            'memory_file_exists': os.path.exists(memory_file),
            'user_authenticated': user_id is not None
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    try:
        user_id = None
        session_token = request.cookies.get('session_token')
        if session_token:
            session_data = auth.verify_session(session_token)
            if session_data['valid']:
                user_id = session_data['user']['id']
        
        memory_file = get_user_memory_file(user_id) if user_id else 'conversation_memory.json'
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'memory_file_exists': os.path.exists(memory_file),
            'user_authenticated': user_id is not None
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True)