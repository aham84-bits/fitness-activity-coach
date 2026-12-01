import json

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


MODEL_NAME = "Qwen/Qwen2.5-3B-Instruct"


def validate_response(response: str) -> dict:
    result = json.loads(response)
    if not isinstance(result, dict) or not isinstance(result.get("intent"), str):
        raise ValueError(f"Expected a JSON object with an intent: {result!r}")

    result["intent"] = result["intent"].strip().upper()
    expected = {"intent": "LOG_ACTIVITY", "activity_type": "walking", "steps": 6000}
    if result != expected or type(result["steps"]) is not int:
        raise ValueError(f"Unexpected model output: {result!r}")
    return result


def load_generator():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Execution device: {device}", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        dtype=torch.float16 if device == "cuda" else "auto",
        device_map={"": device},
    )
    def generate(messages):
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(text, return_tensors="pt").to(model.device)
        outputs = model.generate(**inputs, max_new_tokens=100, do_sample=False)
        return tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)

    return generate


def main() -> None:
    messages = [
        {
            "role": "system",
            "content": (
                "Identify the intent and extract activity details. "
                "Return only JSON with intent, activity_type and steps. "
                "Set intent to the exact label LOG_ACTIVITY for an activity report. "
                "Use walking for walking activity. "
                'For example, I ran 1000 steps. becomes '
                '{"intent":"LOG_ACTIVITY","activity_type":"running","steps":1000}. '
                "Return steps as an integer. Do not wrap the JSON in Markdown."
            ),
        },
        {"role": "user", "content": "I walked 6000 steps today."},
    ]
    response = load_generator()(messages)

    print(json.dumps(validate_response(response), indent=4))
    print("Model test passed.")


if __name__ == "__main__":
    main()
