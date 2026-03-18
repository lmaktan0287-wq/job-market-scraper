"""
Job Market Analysis
====================
Reads the final scraped dataset (data/final/jobs.csv) and produces:

1. Top skills across all job descriptions
2. Cities / regions with the most openings
3. Companies posting the most relevant roles
4. Count of internship / junior / entry-level positions
5. Most common job titles

Run:
    python analysis/job_analysis.py
    python analysis/job_analysis.py --input data/final/jobs.csv --output docs/report.md
"""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from datetime import datetime

# ── Configuration ──────────────────────────────────────────────────────────────
DEFAULT_INPUT = Path(__file__).parent.parent / "data" / "final" / "jobs.csv"
DEFAULT_OUTPUT = Path(__file__).parent.parent / "docs" / "analysis_report.md"
TOP_N = 15


# ── Data Loading ───────────────────────────────────────────────────────────────
def load_jobs(input_path: Path) -> list[dict]:
    """Load jobs from CSV, handling pipe-separated skills."""
    jobs = []
    with open(input_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Re-parse skills from pipe-separated string
            raw_skills = row.get("required_skills", "")
            if raw_skills:
                row["required_skills"] = [s.strip() for s in raw_skills.split("|") if s.strip()]
            else:
                row["required_skills"] = []
            jobs.append(row)
    return jobs


# ── Analysis Functions ─────────────────────────────────────────────────────────
def top_skills(jobs: list[dict], n: int = TOP_N) -> list[tuple[str, int]]:
    counter: Counter = Counter()
    for job in jobs:
        for skill in job.get("required_skills", []):
            if skill:
                counter[skill.lower()] += 1
    return counter.most_common(n)


def top_locations(jobs: list[dict], n: int = TOP_N) -> list[tuple[str, int]]:
    counter: Counter = Counter()
    for job in jobs:
        loc = job.get("location", "").strip()
        if loc and loc.lower() not in ("n/a", "", "none"):
            # Normalise: strip "hybrid —" prefix
            clean = re.sub(r"^hybrid\s*[—-]\s*", "", loc, flags=re.IGNORECASE).strip()
            counter[clean] += 1
    return counter.most_common(n)


def top_companies(jobs: list[dict], n: int = TOP_N) -> list[tuple[str, int]]:
    counter: Counter = Counter()
    for job in jobs:
        company = job.get("company_name", "").strip()
        if company:
            counter[company] += 1
    return counter.most_common(n)


def entry_level_count(jobs: list[dict]) -> dict:
    internships  = sum(1 for j in jobs if j.get("employment_type", "").lower() == "internship")
    entry        = sum(1 for j in jobs if j.get("experience_level", "").lower() == "entry-level")
    total        = len(jobs)
    return {
        "internships":   internships,
        "entry_level":   entry,
        "total_records": total,
        "entry_pct":     round((entry + internships) / total * 100, 1) if total else 0,
    }


def top_job_titles(jobs: list[dict], n: int = TOP_N) -> list[tuple[str, int]]:
    counter: Counter = Counter()
    for job in jobs:
        title = _normalise_title(job.get("job_title", ""))
        if title:
            counter[title] += 1
    return counter.most_common(n)


def _normalise_title(title: str) -> str:
    """Collapse minor title variations into a canonical form."""
    title = title.strip()
    title = re.sub(r"\b(I{1,3}|IV|V|1|2|3)\b", "", title).strip()
    # Remove seniority prefix for grouping
    title = re.sub(
        r"^(senior|sr\.?|junior|jr\.?|lead|staff|principal|associate)\s+",
        "",
        title,
        flags=re.IGNORECASE,
    ).strip()
    return title.title() if title else ""


def employment_type_breakdown(jobs: list[dict]) -> dict:
    counter: Counter = Counter()
    for job in jobs:
        emp_type = job.get("employment_type", "unknown").strip().lower()
        counter[emp_type] += 1
    return dict(counter.most_common())


def source_breakdown(jobs: list[dict]) -> dict:
    counter: Counter = Counter()
    for job in jobs:
        counter[job.get("source_type", "unknown")] += 1
    return dict(counter)


# ── Report Generation ──────────────────────────────────────────────────────────
def generate_markdown_report(jobs: list[dict], output_path: Path):
    """Write a structured Markdown report to docs/analysis_report.md."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    skills_data     = top_skills(jobs)
    locations_data  = top_locations(jobs)
    companies_data  = top_companies(jobs)
    entry_data      = entry_level_count(jobs)
    titles_data     = top_job_titles(jobs)
    emp_breakdown   = employment_type_breakdown(jobs)
    src_breakdown   = source_breakdown(jobs)

    lines = [
        "# Job Market Analysis Report",
        f"\n_Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}_",
        f"\n**Total job records analysed:** {entry_data['total_records']}",
        "\n---",

        "\n## 1. Top Skills in Demand",
        "\nThe following skills appear most frequently across all collected job descriptions:\n",
        "| Rank | Skill | Occurrences |",
        "|------|-------|-------------|",
    ]
    for rank, (skill, count) in enumerate(skills_data, 1):
        lines.append(f"| {rank} | {skill.title()} | {count} |")

    lines += [
        "\n## 2. Locations with Most Openings",
        "\n| Rank | Location | Job Count |",
        "|------|----------|-----------|",
    ]
    for rank, (loc, count) in enumerate(locations_data, 1):
        lines.append(f"| {rank} | {loc} | {count} |")

    lines += [
        "\n## 3. Most Active Hiring Companies",
        "\n| Rank | Company | Postings |",
        "|------|---------|----------|",
    ]
    for rank, (company, count) in enumerate(companies_data, 1):
        lines.append(f"| {rank} | {company} | {count} |")

    lines += [
        "\n## 4. Entry-Level & Internship Opportunities",
        f"\n- **Internships:** {entry_data['internships']}",
        f"- **Entry-level roles:** {entry_data['entry_level']}",
        f"- **Combined share:** {entry_data['entry_pct']}% of all listings",
    ]

    lines += [
        "\n## 5. Most Common Job Titles",
        "\n| Rank | Job Title | Count |",
        "|------|-----------|-------|",
    ]
    for rank, (title, count) in enumerate(titles_data, 1):
        lines.append(f"| {rank} | {title} | {count} |")

    lines += [
        "\n## 6. Employment Type Breakdown",
        "\n| Type | Count |",
        "|------|-------|",
    ]
    for emp_type, count in emp_breakdown.items():
        lines.append(f"| {emp_type.title()} | {count} |")

    lines += [
        "\n## 7. Data Source Breakdown",
        "\n| Source | Records |",
        "|--------|---------|",
    ]
    for src, count in src_breakdown.items():
        lines.append(f"| {src.title()} | {count} |")

    lines += [
        "\n---",
        "\n## Key Insights",
        "\n1. **Most in-demand skills:** "
        + ", ".join(s for s, _ in skills_data[:5])
        + " dominate job descriptions, indicating strong demand for these competencies.",
        "2. **Geographic concentration:** "
        + (locations_data[0][0] if locations_data else "N/A")
        + " leads in job volume, suggesting it is a primary hiring hub for this dataset.",
        "3. **Company hiring leaders:** "
        + ", ".join(c for c, _ in companies_data[:3])
        + " are among the most active recruiters.",
        "4. **Entry-level access:** "
        + f"{entry_data['entry_pct']}% of roles are accessible to junior candidates or interns.",
        "5. **Role families:** The most common titles reflect strong demand in "
        + (titles_data[0][0] if titles_data else "N/A")
        + "-type positions.",
    ]

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Report written to: {output_path}")


def print_summary(jobs: list[dict]):
    """Print a quick console summary."""
    print("\n" + "=" * 60)
    print("JOB MARKET ANALYSIS SUMMARY")
    print("=" * 60)

    print(f"\nTotal records: {len(jobs)}")

    print("\n── Top 10 Skills ──")
    for skill, count in top_skills(jobs, 10):
        print(f"  {skill:<30} {count}")

    print("\n── Top 5 Locations ──")
    for loc, count in top_locations(jobs, 5):
        print(f"  {loc:<40} {count}")

    print("\n── Top 5 Companies ──")
    for company, count in top_companies(jobs, 5):
        print(f"  {company:<35} {count}")

    entry = entry_level_count(jobs)
    print(f"\n── Entry-Level / Internships ──")
    print(f"  Internships:  {entry['internships']}")
    print(f"  Entry-level:  {entry['entry_level']}")
    print(f"  Combined:     {entry['entry_pct']}% of all listings")

    print("\n── Top 5 Job Titles ──")
    for title, count in top_job_titles(jobs, 5):
        print(f"  {title:<40} {count}")

    print("=" * 60 + "\n")


# ── CLI Entry Point ────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Analyse scraped job data")
    parser.add_argument("--input",  default=str(DEFAULT_INPUT),  help="Path to jobs.csv")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Path for Markdown report")
    args = parser.parse_args()

    input_path  = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        print("Run the Scrapy spider first to generate jobs.csv.")
        return

    jobs = load_jobs(input_path)
    print_summary(jobs)
    generate_markdown_report(jobs, output_path)


if __name__ == "__main__":
    main()
