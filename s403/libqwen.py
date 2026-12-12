from transformers import AutoModelForCausalLM
from transformers import AutoTokenizer
import torch

model = AutoModelForCausalLM.from_pretrained(
    "../transformers/qwen2.5",
    gguf_file="qwen2.5-1.5b-instruct-q4_k_m.gguf",
)

tokenizer = AutoTokenizer.from_pretrained(
    "../transformers/qwen2.5",
    local_files_only=True
)

def ask(prompt, max_tokens=1024):
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    outputs = model.generate(
        **inputs,
        max_new_tokens=max_tokens
    )
    response = tokenizer.decode(outputs, skip_special_tokens=True)
    return response[0]

def ask2(prompt, system="", max_tokens=128):
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt}
    ]

    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(
        text,
        return_tensors="pt"
    ).to(model.device)

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            do_sample=False
        )

    tokens = outputs[0, inputs["input_ids"].shape[1]:]

    return tokenizer.decode(
        tokens,
        skip_special_tokens=True
    ).strip()