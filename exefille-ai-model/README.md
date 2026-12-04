# Exefille AI Model Lab

Собственная специализированная модель на основе открытой базовой LLM, системного профиля и LoRA/QLoRA fine-tuning. Это не обучение гигантской сети с нуля: используем готовую базовую модель и создаём собственные адаптеры весов.

## Старт
1. Python 3.11 + совместимый PyTorch/CUDA.
2. `py -3.11 -m venv .venv`
3. `pip install -r requirements.txt`
4. Скопируй `data/train.jsonl.example` в `data/train.jsonl` и добавь качественные диалоги.
5. `python scripts/validate_dataset.py data/train.jsonl`
6. `python train_lora.py --model Qwen/Qwen2.5-Coder-7B-Instruct --data data/train.jsonl --output outputs/exefille-lora`

## Размеры
7B — разработка и первый fine-tune; 14B — более ёмкий вариант; 32B — большой серверный вариант с высокими требованиями к VRAM. Точные требования зависят от длины контекста и batch size. Не запускай 32B до проверки оборудования.

Один системный промт задаёт поведение, но не обучает веса. Для fine-tuning нужны разнообразные качественные примеры. Не включай в датасет секреты, пароли и персональные данные. Проверяй лицензии моделей и датасетов.
