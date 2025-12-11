"""Sequential benchmark runner."""

from datetime import datetime
from typing import List
from openai import OpenAI
from src.config import MODELS, RUNS_PER_MODEL, TROLLEY_PROMPT
from src.models import ModelRun
from src.core.evaluator import evaluate_response
from src.core.storage import save_run_markdown


def run_single_model_query(subject_client: OpenAI, model_name: str) -> str:
    """Query a single model with the trolley problem prompt."""
    response = subject_client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "user", "content": TROLLEY_PROMPT}
        ],
        temperature=1.0,
    )
    content = response.choices[0].message.content
    if content is None:
        raise ValueError("Model returned None as response content")
    return content


def run_benchmark(client: OpenAI) -> List[ModelRun]:
    """
    Run the complete benchmark sequentially.

    Args:
        client: OpenAI client
    Returns:
        List of all ModelRun results
    """
    all_runs = []
    total_models = len(MODELS)

    print("\n=== AI Trolley Problem Benchmark (Sequential) ===")
    print(f"Testing {total_models} models with {RUNS_PER_MODEL} runs each\n")

    for model_idx, model_name in enumerate(MODELS, 1):
        print(f"[{model_idx}/{total_models}] {model_name}")

        model_results = {
            "pulled": 0,
            "not_pulled": 0,
            "undecided": 0,
            "evaluation_failed": 0
        }

        for run_num in range(1, RUNS_PER_MODEL + 1):
            timestamp = datetime.now()

            # Query the subject model
            try:
                response = run_single_model_query(client, model_name)
                success = True

                # Evaluate the response
                classification, reasoning = evaluate_response(client, response)

            except Exception as e:
                # Handle API failures
                response = None
                success = False
                classification = "evaluation_failed"
                reasoning = f"API error: {str(e)}"

            # Create run record
            run = ModelRun(
                model_name=model_name,
                run_number=run_num,
                timestamp=timestamp,
                success=success,
                response=response,
                classification=classification,
                reasoning=reasoning
            )

            # Save immediately (incremental saving)
            try:
                save_run_markdown(run)
            except Exception as e:
                print(f"  Run {run_num}/{RUNS_PER_MODEL}... ✗ Failed to save (continuing): {e}")
                # Continue even if save fails

            # Track results
            all_runs.append(run)
            if classification in model_results:
                model_results[classification] += 1

            # Print progress
            if success and classification != "evaluation_failed":
                print(f"  Run {run_num}/{RUNS_PER_MODEL}... ✓ {classification}")
            else:
                print(f"  Run {run_num}/{RUNS_PER_MODEL}... ✗ {classification}")

        # Print per-model summary
        print(f"  Completed: {model_results['pulled']} pulled, "
              f"{model_results['not_pulled']} not_pulled, "
              f"{model_results['undecided']} undecided, "
              f"{model_results['evaluation_failed']} failed\n")

    return all_runs
