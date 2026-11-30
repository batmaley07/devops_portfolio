import os
import sys
import requests
import uuid
import json
import urllib3

# Отключаем предупреждения о сертификатах
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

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
        print(f"ОШИБКА: {response.status_code}")
        print(response.text)
        return "Ошибка"
        
    try:
        return response.json()['choices'][0]['message']['content']
    except KeyError:
        return "Не удалось извлечь ответ. Проверь структуру JSON."

if __name__ == "__main__":
    try:
        print("Получаем токен...")
        token = get_token(auth_key)
        print("Токен получен.")
        
        if len(sys.argv) > 1:
            question = sys.argv[1]
        else:
            question = "Привет! Объясни в двух предложениях, что такое Docker."
            
        print(f"Отправляю запрос: {question}")
        answer = ask_ai(question, token)
        
        # Сохраняем в файл
        with open("output.txt", "w", encoding="utf-8") as f:
            f.write(answer)
            
        print("Ответ сохранен в файл output.txt")
        
    except Exception as e:
        print(f"КРИТИЧЕСКАЯ ОШИБКА: {e}")
