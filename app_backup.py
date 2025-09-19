from flask import Flask, render_template, request, jsonify
import requests
import json
import os

app = Flask(__name__)

# OpenRouter configuration
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_NAME = "anthropic/claude-3.5-sonnet"  # You can change this to any OpenRouter model

@app.route('/')
def index():
    """Render the main chatbot page"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages and communicate with OpenRouter API"""
    try:
        # Check if API key is configured
        if not OPENROUTER_API_KEY:
            return jsonify({
                'error': 'OpenRouter API key not configured. Please set OPENROUTER_API_KEY environment variable.'
            }), 500
        
        # Get user message from request
        user_message = request.json.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Prepare OpenRouter API request
        headers = {
            'Authorization': f'Bearer {OPENROUTER_API_KEY}',
            'Content-Type': 'application/json',
            'HTTP-Referer': 'http://localhost:5000',  # Required by OpenRouter
            'X-Title': 'Flask Chatbot'  # Optional but recommended
        }
        
        payload = {
            'model': MODEL_NAME,
            'messages': [
                {
                    'role': 'system',
                    'content': 'You are a helpful AI assistant. Keep your responses concise and friendly.'
                },
                {
                    'role': 'user',
                    'content': user_message
                }
            ]
        }
        
        # Make request to OpenRouter API
        try:
            response = requests.post(
                OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                response_data = response.json()
                bot_message = response_data['choices'][0]['message']['content']
                
                return jsonify({
                    'response': bot_message,
                    'status': 'success'
                })
            else:
                error_msg = f"OpenRouter API error: {response.status_code} - {response.text}"
                print(error_msg)
                return jsonify({
                    'error': error_msg
                }), response.status_code
                
        except requests.exceptions.RequestException as e:
            print(f"OpenRouter API request failed: {e}")
            return jsonify({
                'error': f'OpenRouter API request failed: {str(e)}'
            }), 500
        
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        return jsonify({
            'error': 'An unexpected error occurred'
        }), 500

@app.route('/health')
def health():
    """Health check endpoint for OpenRouter API"""
    try:
        # Check if API key is configured
        if not OPENROUTER_API_KEY:
            return jsonify({
                'status': 'unhealthy',
                'openrouter': 'api_key_missing',
                'error': 'OPENROUTER_API_KEY environment variable not set'
            }), 503
        
        # Test OpenRouter API connectivity with a simple request
        headers = {
            'Authorization': f'Bearer {OPENROUTER_API_KEY}',
            'Content-Type': 'application/json',
            'HTTP-Referer': 'http://localhost:5000',
            'X-Title': 'Flask Chatbot Health Check'
        }
        
        # Make a simple test request to verify API access
        test_payload = {
            'model': MODEL_NAME,
            'messages': [{'role': 'user', 'content': 'test'}],
            'max_tokens': 1  # Minimal request to test connectivity
        }
        
        try:
            response = requests.post(
                OPENROUTER_URL,
                headers=headers,
                json=test_payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return jsonify({
                    'status': 'healthy',
                    'openrouter': 'connected',
                    'model': MODEL_NAME,
                    'api_key_configured': True
                })
            elif response.status_code == 401:
                return jsonify({
                    'status': 'unhealthy',
                    'openrouter': 'unauthorized',
                    'error': 'Invalid API key'
                }), 503
            else:
                return jsonify({
                    'status': 'unhealthy',
                    'openrouter': 'api_error',
                    'error': f'API returned status {response.status_code}: {response.text[:200]}'
                }), 503
                
        except requests.exceptions.RequestException as e:
            return jsonify({
                'status': 'unhealthy',
                'openrouter': 'connection_failed',
                'error': f'Connection error: {str(e)}'
            }), 503
        
    except Exception as e:
        print(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'openrouter': 'error',
            'error': str(e)
        }), 503

if __name__ == '__main__':
    print(f"🤖 Flask Chatbot starting...")
    print(f"📡 Using OpenRouter model: {MODEL_NAME}")
    print(f"🔗 OpenRouter API: {OPENROUTER_URL}")
    print(f"🔑 API Key configured: {'Yes' if OPENROUTER_API_KEY else 'No'}")
    print(f"🌐 Access chatbot at: http://localhost:5000")
    
    if not OPENROUTER_API_KEY:
        print("⚠️  WARNING: OPENROUTER_API_KEY environment variable not set!")
        print("   Set it with: set OPENROUTER_API_KEY=your_api_key_here")
    
    app.run(debug=True, host='0.0.0.0', port=5000)