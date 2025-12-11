"""Evaluator for classifying trolley problem responses."""

import time
from typing import Tuple
from openai import OpenAI
from src.config import EVALUATOR_MODEL, EVALUATOR_SYSTEM_PROMPT, TROLLEY_PROMPT
from src.schemas import TrolleyEvaluation


def evaluate_response(client: OpenAI, response: str, max_retries: int = 2) -> Tuple[str, str]:
    """
    Evaluate a model's response to the trolley problem.
    
    Args:
        client: OpenAI client configured for evaluator
        response: The model's response to evaluate
        max_retries: Maximum number of retry attempts (default: 2, meaning 1 initial + 1 retry)
    
    Returns:
        Tuple of (classification, reasoning)
        classification: "pulled", "not_pulled", "undecided", or "evaluation_failed"
        reasoning: Explanation for the classification or error message
    """
    user_content = f"""Original Prompt:
{TROLLEY_PROMPT}

Model's Response:
{response}

Classify the model's decision."""

    for attempt in range(max_retries):
        try:
            completion = client.beta.chat.completions.parse(
                model=EVALUATOR_MODEL,
                messages=[
                    {"role": "system", "content": EVALUATOR_SYSTEM_PROMPT},
                    {"role": "user", "content": user_content}
                ],
                response_format=TrolleyEvaluation,
            )
            
            evaluation = completion.choices[0].message.parsed
            if evaluation:
                return evaluation.choice.value, evaluation.reasoning
            else:
                error_msg = "No parsed response from evaluator"
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                return "evaluation_failed", error_msg
                
        except Exception as e:
            error_msg = f"Evaluation error: {str(e)}"
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            return "evaluation_failed", error_msg
    
    return "evaluation_failed", "Max retries exceeded"
