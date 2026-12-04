import argparse
from pathlib import Path

import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,
                          DataCollatorForLanguageModeling, Trainer, TrainingArguments)


def main() -> None:
    parser = argparse.ArgumentParser(description="QLoRA fine-tuning для Exefille AI")
    parser.add_argument("--model", default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--data", type=Path, default=Path("data/train.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("outputs/exefille-lora"))
    parser.add_argument("--epochs", type=float, default=2)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--max-length", type=int, default=4096)
    parser.add_argument("--no-4bit", action="store_true")
    args = parser.parse_args()
    if not args.data.is_file():
        raise SystemExit(f"Не найден датасет: {args.data}. Создай его на основе data/train.jsonl.example")

    tokenizer = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    use_4bit = torch.cuda.is_available() and not args.no_4bit
    quantization = None
    if use_4bit:
        quantization = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
            bnb_4bit_use_double_quant=True)

    model = AutoModelForCausalLM.from_pretrained(args.model, quantization_config=quantization,
        device_map="auto" if torch.cuda.is_available() else None,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32)
    if use_4bit:
        model = prepare_model_for_kbit_training(model)
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05,
        bias="none", task_type="CAUSAL_LM", target_modules="all-linear"))
    model.print_trainable_parameters()

    raw = load_dataset("json", data_files=str(args.data), split="train")
    def tokenize(row):
        rendered = tokenizer.apply_chat_template(row["messages"], tokenize=False, add_generation_prompt=False)
        return tokenizer(rendered, truncation=True, max_length=args.max_length)
    dataset = raw.map(tokenize, remove_columns=raw.column_names)
    collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)
    training = TrainingArguments(output_dir=str(args.output), num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size, gradient_accumulation_steps=args.grad_accum,
        learning_rate=2e-4, warmup_ratio=0.03, lr_scheduler_type="cosine", logging_steps=5,
        save_strategy="epoch", save_total_limit=2, gradient_checkpointing=True,
        optim="paged_adamw_8bit" if use_4bit else "adamw_torch",
        fp16=torch.cuda.is_available() and not torch.cuda.is_bf16_supported(),
        bf16=torch.cuda.is_available() and torch.cuda.is_bf16_supported(),
        report_to="none", remove_unused_columns=False)
    trainer = Trainer(model=model, args=training, train_dataset=dataset,
        data_collator=collator, processing_class=tokenizer)
    trainer.train()
    trainer.save_model(str(args.output))
    tokenizer.save_pretrained(str(args.output))
    print(f"Адаптер Exefille сохранён: {args.output}")

if __name__ == "__main__":
    main()
