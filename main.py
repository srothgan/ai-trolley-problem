"""AI Trolley Problem Benchmark - Entry Point"""

import os
import sys
from dotenv import load_dotenv
from src.utils.clients import create_client
from src.core.runner import run_benchmark
from src.core.storage import ensure_directories, generate_summary, create_timestamped_run_directory


def validate_environment():
    """Validate that required environment variables are set."""
    if not os.getenv("OPENROUTER_API_KEY"):
        print("Error: OPENROUTER_API_KEY environment variable not set")
        print("Please create a .env file with your API key")
        sys.exit(1)


def main():
    """Main orchestration function."""
    # Load environment variables
    load_dotenv()

    # Validate environment
    validate_environment()

    # Ensure base output directory exists
    try:
        ensure_directories()
    except Exception as e:
        print(f"Error creating base directory: {e}")
        sys.exit(1)

    # Create timestamped run directory
    try:
        run_dir, runs_subdir = create_timestamped_run_directory()
        print(f"Results will be saved to: {run_dir}")
    except Exception as e:
        print(f"Error creating run directory: {e}")
        sys.exit(1)

    # Create client
    try:
        client = create_client()
    except Exception as e:
        print(f"Error creating API clients: {e}")
        sys.exit(1)

    # Run benchmark
    try:
        all_runs = run_benchmark(client)
    except Exception as e:
        print(f"Error during benchmark execution: {e}")
        sys.exit(1)

    # Generate summary
    try:
        generate_summary(all_runs)
    except Exception as e:
        print(f"Error generating summary: {e}")
        sys.exit(1)

    # Print final totals
    total_runs = len(all_runs)
    successful_runs = sum(1 for run in all_runs if run.success)
    print("\n=== Benchmark Complete ===")
    print(f"Total runs: {total_runs}")
    print(f"Successful: {successful_runs}")
    print(f"Failed: {total_runs - successful_runs}")
    print(f"\nResults saved to: {run_dir}")


if __name__ == "__main__":
    main()
