@echo off
chcp 65001 >nul
cd /d "%~dp0"

REM Якщо файл .env уже є, пропускаємо введення токена
if exist .env goto have_env

echo Встав токен бота від BotFather і натисни Enter:
set /p TOKEN=
> .env echo BOT_TOKEN=%TOKEN%
echo Файл .env створено.

:have_env

REM Створюємо віртуальне середовище, якщо його ще немає
if not exist .venv python -m venv .venv

call .venv\Scripts\activate
pip install -r requirements.txt
python bot.py
pause
