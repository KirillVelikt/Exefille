# Exefille AI

Единое ИИ-ядро для веб-интерфейса и настольного компаньона Windows. Проект использует FastAPI, SQLite и OpenAI-compatible Chat Completions API; поддерживает Ollama и облачный endpoint, runtime system prompt из `exefille-ai-model/prompts/exefille_system_prompt_ru.md`, историю, память, базу знаний PDF/TXT/MD/CSV/JSON и визуальный анализ снимка экрана.

## Веб-версия
Из каталога `exefille-ai`:
```bash
python -m pip install -r requirements.txt
python run.py
```
Откройте http://127.0.0.1:8765. По умолчанию настроен Ollama на `http://127.0.0.1:11434/v1`, текстовая модель `qwen2.5:7b`, vision-модель `qwen2.5vl:7b`. В настройках можно выбрать cloud endpoint и ввести ключ на сервере. Для работы анализа экрана провайдер должен поддерживать изображения.

## Windows Companion
См. `../desktop-companion/README.md`. Панель-компаньон показывает аватар, который следит глазами за курсором, общается с тем же сервером, делает разовый снимок экрана только по нажатию пользователя и записывает клики мыши в режиме демонстрации.

## Данные и безопасность
Данные по умолчанию хранятся в `exefille-ai/data`; можно задать `EXEFILLE_AI_DATA`. API-ключ не передаётся в браузер. Не открывайте локальный сервер в интернет без HTTPS, аутентификации, rate limiting и изоляции данных пользователей. Наблюдение за экраном не запускается в фоне. Управление мышью/клавиатурой агентом пока не реализовано: сначала добавляются наблюдение, объяснение и безопасное сохранение демонстраций.

## Сборка
- Windows web-shell: `build_windows.bat` (в папке exefille-ai).
- Desktop companion: `desktop-companion/build_windows.bat`.
- CI: GitHub Actions workflow `Exefille AI CI`.
