# Запуск Exefille AI

LoRA-адаптер — небольшой набор дообученных весов, подключаемый к базовой модели. Для OpenAI-compatible inference можно использовать vLLM; версии vLLM, CUDA и PyTorch нужно сверять с официальной таблицей совместимости.

Пример запуска после установки совместимой версии vLLM:

```bash
vllm serve Qwen/Qwen2.5-Coder-7B-Instruct --enable-lora --lora-modules exefille=outputs/exefille-lora --served-model-name exefille-ai
```

OpenAI-compatible endpoint доступен на localhost:8000. В приложении Exefille AI укажи base URL `http://127.0.0.1:8000/v1` и model `exefille-ai`. Для удалённого сервера обязательно включи TLS, аутентификацию и firewall. Не выставляй endpoint в интернет без защиты.
