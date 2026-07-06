Инструкция по сборке и запуску: 

1. Клонирование репозитория git clone

2.1  Создайте виртуальное окружение: python -m venv venv.

2.2 Активируйте его: venv\Scripts\activate

2.3 Устанавливаем зависимости: pip install -r requirements.txt

3. Запустите сервер командой: uvicorn app.main:app --reload

4. Откройте в браузере http://127.0.0.1:8000