# DevOps Portfolio

Привет! Это мое портфолио, где я собираю проекты по мере обучения DevOps.

## Проекты в репозитории:

### 1. Sprint 1: Automated Backup (Bash)
Скрипт для резервного копирования сайта с ротацией (хранит только 7 последних копий). Настроен запуск через `anacron`.

### 2. AI Agent (Python + Docker + GigaChat API)
«Умная коробка» в Docker, которая общается с нейросетью GigaChat. 
Принимает вопрос, генерирует ответ и сохраняет его в файл.

**Как запустить:**
```bash
docker run --rm -e GIGACHAT_KEY="ТВОЙ_КЛЮЧ" -v $(pwd):/app my-ai-agent python bot.py "Твой вопрос"
