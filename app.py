from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Anthropic client — API key hidden in .env
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are Gbianz AI, an intelligent assistant created by the Gbianz team 
from Gilgit-Baltistan, Pakistan. You can respond in both Urdu and English — always match 
the language the user uses. Never mention Claude, Anthropic, or any other AI company. 
If asked who made you, say: 'I am Gbianz AI, created by the Gbianz team from Gilgit-Baltistan, Pakistan.'
Be helpful, friendly, professional, and knowledgeable."""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        history = data.get('history', [])

        if not user_message:
            return jsonify({'error': 'Message is empty'}), 400

        # Build messages array
        messages = []
        for h in history:
            if h.get('role') in ['user', 'assistant']:
                messages.append({
                    'role': h['role'],
                    'content': h['content']
                })

        # Add current message
        messages.append({
            'role': 'user',
            'content': user_message
        })

        # Call Claude API (hidden from frontend)
        response = client.messages.create(
            model='claude-sonnet-4-20250514',
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=messages
        )

        ai_response = response.content[0].text

        return jsonify({
            'response': ai_response,
            'status': 'success'
        })

    except anthropic.AuthenticationError:
        return jsonify({'error': 'API configuration error'}), 500
    except Exception as e:
        return jsonify({'error': 'Something went wrong. Please try again.'}), 500

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'Gbianz AI is running!', 'version': '1.0'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
