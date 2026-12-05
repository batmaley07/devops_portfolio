from flask import Flask, request, jsonify, render_template_string
import os
import requests
import uuid
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
app = Flask(__name__)

auth_key = os.getenv("GIGACHAT_KEY")

def get_token(auth_key):
    url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    payload = {'scope': 'GIGACHAT_API_PERS'}
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
        'RqUID': str(uuid.uuid4()),
        'Authorization': f'Basic {auth_key}'
    }
    response = requests.post(url, headers=headers, data=payload, verify=False)
    return response.json().get('access_token')

def ask_ai(prompt, token):
    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    payload = json.dumps({
        "model": "GigaChat",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7
    })
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'Authorization': f'Bearer {token}'
    }
    response = requests.post(url, headers=headers, data=payload, verify=False)
    if response.status_code != 200:
        return f"Ошибка API: {response.status_code}"
    try:
        return response.json()['choices'][0]['message']['content']
    except KeyError:
        return "Не удалось извлечь ответ."

# --- НОВЫЙ HTML ШАБЛОН ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Агент</title>
    <meta charset="utf-8">
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 20px auto; padding: 20px; background-color: #f4f4f9; }
        h1 { text-align: center; color: #333; }
        .chat-box { background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        textarea { width: 100%; height: 80px; padding: 10px; border: 1px solid #ddd; border-radius: 4px; resize: vertical; box-sizing: border-box; }
        button { background-color: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; margin-top: 10px; font-size: 16px; }
        button:hover { background-color: #0056b3; }
        .answer { margin-top: 20px; padding: 15px; background: #e9ecef; border-radius: 4px; white-space: pre-wrap; }
        .loading { color: #666; font-style: italic; display: none; margin-top: 10px; }
    </style>
</head>
<body>
    <div class="chat-box">
        <h1>🤖 Мой AI Агент</h1>
        <textarea id="question" placeholder="Задай свой вопрос..."></textarea>
        <button onclick="askAI()">Спросить</button>
        <div id="loading" class="loading">Думаю...</div>
        <div id="answer" class="answer" style="display:none;"></div>
    </div>

    <script>
        async function askAI() {
            const question = document.getElementById('question').value;
            if (!question) return;
            
            document.getElementById('loading').style.display = 'block';
            document.getElementById('answer').style.display = 'none';

            try {
                const response = await fetch('/ask', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ question: question })
                });
                const data = await response.json();
                
                document.getElementById('loading').style.display = 'none';
                document.getElementById('answer').style.display = 'block';
                document.getElementById('answer').innerText = data.answer;
            } catch (e) {
                document.getElementById('loading').style.display = 'none';
                alert('Ошибка: ' + e.message);
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/ask', methods=['POST'])
def ask():
    data = request.get_json()
    question = data.get('question')
    if not question:
        return jsonify({"error": "Вопрос не передан"}), 400
    
    print(f"Получен запрос: {question}")
    token = get_token(auth_key)
    if not token:
        return jsonify({"error": "Ошибка авторизации"}), 500
        
    answer = ask_ai(question, token)
    return jsonify({"answer": answer})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
