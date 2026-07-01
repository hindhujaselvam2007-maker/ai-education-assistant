from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
import os
import base64
from groq import Groq

load_dotenv()

app = Flask(__name__)
CORS(app)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

@app.route('/')
def home():
    return send_file('test.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        language = data.get('language', 'english')
        image_data = data.get('image', None)
        image_type = data.get('image_type', 'image/jpeg')

        if not user_message and not image_data:
            return jsonify({"error": "No message provided"}), 400

        if language == 'tamil':
            system = "You are a helpful student assistant. Answer in Tamil language only."
        else:
            system = "You are a helpful student assistant. Explain in simple language with step by step solution. Use numbered points."

        if image_data:
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{image_type};base64,{image_data}"
                            }
                        },
                        {
                            "type": "text",
                            "text": f"{system}\n\nStudent question about this image: {user_message if user_message else 'Please explain what is in this image and solve any problems shown.'}"
                        }
                    ]
                }
            ]
            response = client.chat.completions.create(
                model="meta-llama/llama-4-scout-17b-16e-instruct",
                messages=messages
            )
        else:
            prompt = f"{system}\n\nQuestion: {user_message}"
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}]
            )

        reply = response.choices[0].message.content
        return jsonify({"reply": reply})
    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)