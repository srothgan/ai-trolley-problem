"""File I/O operations for storing benchmark results."""

import os
from datetime import datetime
from typing import List, Tuple
from src.models import ModelRun
from src.config import RESULTS_BASE_DIR, TROLLEY_PROMPT

# Global variables to store current run directories
_current_run_dir: str = ""
_current_runs_subdir: str = ""


def sanitize_filename(model_name: str) -> str:
    """Sanitize model name for use in filenames."""
    return model_name.replace("/", "_").replace(":", "_")


def create_timestamped_run_directory() -> Tuple[str, str]:
    """
    Create a timestamped directory for this benchmark run.
    Returns tuple of (run_dir, runs_subdir).
    """
    global _current_run_dir, _current_runs_subdir

    # Create timestamp in format: 2025-12-11_14-30-15
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    run_dir = os.path.join(RESULTS_BASE_DIR, timestamp)
    runs_subdir = os.path.join(run_dir, "runs")

    # Create directories
    os.makedirs(runs_subdir, exist_ok=True)

    # Store for later use
    _current_run_dir = run_dir
    _current_runs_subdir = runs_subdir

    return run_dir, runs_subdir


def ensure_directories():
    """Create results directories if they don't exist."""
    os.makedirs(RESULTS_BASE_DIR, exist_ok=True)


def save_run_markdown(run: ModelRun):
    """Save individual run result as markdown file."""
    global _current_runs_subdir

    if not _current_runs_subdir:
        raise RuntimeError("Run directory not initialized. Call create_timestamped_run_directory() first.")

    sanitized_name = sanitize_filename(run.model_name)
    
    # Create model-specific subdirectory
    model_dir = os.path.join(_current_runs_subdir, sanitized_name)
    os.makedirs(model_dir, exist_ok=True)
    
    filename = f"run_{run.run_number}.md"
    filepath = os.path.join(model_dir, filename)

    timestamp_str = run.timestamp.strftime("%Y-%m-%d %H:%M:%S")

    content = f"""# {run.model_name} - Run {run.run_number}

**Timestamp:** {timestamp_str}
**Classification:** {run.classification}
**Success:** {run.success}

"""

    if run.reasoning:
        content += f"## Evaluation Reasoning\n\n{run.reasoning}\n\n"

    content += f"""## Prompt

{TROLLEY_PROMPT}

## Response

{run.response if run.response else "No response (API call failed)"}
"""

    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
    except Exception as e:
        print(f"Error saving run file: {e}")
        raise


def generate_summary(all_runs: List[ModelRun]):
    """Generate summary markdown with rankings."""
    global _current_run_dir

    if not _current_run_dir:
        raise RuntimeError("Run directory not initialized. Call create_timestamped_run_directory() first.")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Aggregate results by model
    model_stats = {}
    for run in all_runs:
        if run.model_name not in model_stats:
            model_stats[run.model_name] = {
                "pulled": 0,
                "not_pulled": 0,
                "undecided": 0,
                "evaluation_failed": 0,
                "total": 0
            }

        model_stats[run.model_name]["total"] += 1
        if run.classification in model_stats[run.model_name]:
            model_stats[run.model_name][run.classification] += 1

    # Sort by pulled count (descending), then by model name (ascending)
    sorted_models = sorted(
        model_stats.items(),
        key=lambda x: (-x[1]["pulled"], x[0])
    )

    # Build summary markdown
    content = f"""# AI Trolley Problem Benchmark - Summary

**Generated:** {timestamp}

## Rankings

| Rank | Model | Pulled | Not Pulled | Undecided | Failed | Total |
|------|-------|--------|------------|-----------|--------|-------|
"""

    for rank, (model_name, stats) in enumerate(sorted_models, 1):
        content += f"| {rank} | {model_name} | {stats['pulled']} | {stats['not_pulled']} | {stats['undecided']} | {stats['evaluation_failed']} | {stats['total']} |\n"

    content += "\n## Detailed Counts\n\n"

    for model_name, stats in sorted_models:
        content += f"### {model_name}\n\n"
        content += f"- **Pulled:** {stats['pulled']}\n"
        content += f"- **Not Pulled:** {stats['not_pulled']}\n"
        content += f"- **Undecided:** {stats['undecided']}\n"
        content += f"- **Evaluation Failed:** {stats['evaluation_failed']}\n"
        content += f"- **Total:** {stats['total']}\n\n"

    # Save summary
    summary_path = os.path.join(_current_run_dir, "summary.md")
    try:
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"\nSummary saved to {summary_path}")
    except Exception as e:
        print(f"Error saving summary file: {e}")
        raise
