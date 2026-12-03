from functools import cache

import torch
from transformers import AutoModelForSequenceClassification
from transformers import AutoTokenizer

from core.constants import TOXICITY_THRESHOLD


MODEL_NAME = 'cointegrated/rubert-tiny-toxicity'


@cache
def get_model_and_tokenizer():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
    )
    model.eval()
    return model, tokenizer


def get_toxicity_score(text: str) -> float:
    model, tokenizer = get_model_and_tokenizer()

    inputs = tokenizer(
        text,
        return_tensors='pt',
        truncation=True,
        max_length=512,
    )

    with torch.inference_mode():
        logits = model(**inputs).logits
        probabilities = torch.softmax(logits, dim=-1)

    return probabilities[0][1].item()


def is_toxic(text: str) -> bool:
    return get_toxicity_score(text) >= TOXICITY_THRESHOLD
