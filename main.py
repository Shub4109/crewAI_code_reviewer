from pathlib import Path
import logging
from datetime import datetime
import google.generativeai as genai

from config.settings import settings
from agents.reviewer_agent import get_reviewer_agent
from tasks.review_task import get_review_task
from crew.crew_setup import setup_crew
from utils.reporter import _write_report_pdf, _write_report_md, _normalize_output  # must exist

# --- Logging setup ---
logging.basicConfig(
    filename="logs/app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def review_code_file(file_path: str):
    """Review a .py or .sql file in chunks and save results."""
    path_obj = Path(file_path)
    if not path_obj.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    code_text = path_obj.read_text(encoding="utf-8")

    # Split into chunks (100 lines each to avoid hitting token limit)
    lines = code_text.splitlines()
    chunks = ["\n".join(lines[i:i + 100]) for i in range(0, len(lines), 100)]

    agent = get_reviewer_agent()
    reviews = []

    for idx, chunk in enumerate(chunks, start=1):
        logging.info(f"🔍 Reviewing chunk {idx}/{len(chunks)} of {file_path}")
        task = get_review_task(agent, chunk)
        crew = setup_crew([agent], [task])
        result = crew.kickoff()
        reviews.append(f"### Chunk {idx}\n{_normalize_output(result)}")

    # Aggregate results
    full_review = "\n\n---\n\n".join(reviews)

    # --- Unique filenames with timestamp ---
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    base_name = path_obj.stem  # filename without extension

    pdf_filename = f"reviews/{base_name}_REVIEW_{timestamp}.pdf"
    md_filename = f"reviews/{base_name}_REVIEW_{timestamp}.md"

    pdf_path = _write_report_pdf(full_review, filename=pdf_filename, title=f"Review: {path_obj.name}")
    md_path = _write_report_md(full_review, filename=md_filename, title=f"Review: {path_obj.name}")

    print(f"\n📄 File Review saved to {pdf_path}")
    print(f"📝 File Review saved to {md_path}")

    return full_review


def run_project():
    if not settings.GOOGLE_API_KEY:
        raise ValueError("❌ GOOGLE_API_KEY not found in .env")

    genai.configure(api_key=settings.GOOGLE_API_KEY)

    # 👉 Choose a DAG (.py) or SQL file
    # file_to_review = "dags/my_etl_dag.py"    # Example Airflow DAG
    file_to_review = "queries/my_query.sql"  # Example SQL file

    if Path(file_to_review).exists():
        review_code_file(file_to_review)
    else:
        logging.warning("⚠️ File not found, running fallback snippet")

        sample_code = """
def calculate_tps(total_txn, seconds=86400):
    return total_txn / seconds
print(calculate_tps(2000000))
"""
        agent = get_reviewer_agent()
        task = get_review_task(agent, sample_code)
        crew = setup_crew([agent], [task])
        result = crew.kickoff()
        print(result)


if __name__ == "__main__":
    run_project()
