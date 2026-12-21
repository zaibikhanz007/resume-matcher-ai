"""Deterministic synthetic data generator for Resume Matcher AI."""

from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SEED = 42
BASE_TIME = datetime(2026, 6, 1, 9, 0, tzinfo=timezone.utc)

SKILLS = [
    "Python", "python ", "JavaScript", " javascript", "React", "react ",
    "Node.js", "NodeJS", "node js", "FastAPI", "fast api", "Django",
    "SQL", "PostgreSQL", "Postgres", "Docker", "Git", "AWS", "Machine Learning",
    "machine learning ", "Pandas", "NumPy", " scikit-learn", "HTML", "CSS",
    "Tailwind CSS", "Laravel", "PHP", "Java", "C++", "REST API",
]
CITIES = ["Lahore", "Karachi", "Islamabad", "Rawalpindi", "Faisalabad",
          "Multan", "Peshawar", "Quetta", "Bahawalpur", "Remote"]
JOB_TEMPLATES = [
    ("Python Developer", ["Python", "SQL"], ["Docker", "FastAPI"]),
    ("Frontend Developer", ["JavaScript", "React"], ["HTML", "CSS", "Tailwind CSS"]),
    ("Backend Developer", ["Python", "REST API"], ["PostgreSQL", "Docker"]),
    ("Full Stack Developer", ["JavaScript", "Node.js"], ["React", "SQL"]),
    ("Data Analyst", ["Python", "SQL"], ["Pandas", "NumPy"]),
    ("Machine Learning Engineer", ["Python", "Machine Learning"], ["Pandas", "scikit-learn"]),
    ("PHP Laravel Developer", ["PHP", "Laravel"], ["MySQL", "JavaScript"]),
    ("DevOps Engineer", ["Docker", "Git"], ["AWS", "Linux"]),
    ("Java Developer", ["Java", "SQL"], ["Docker", "REST API"]),
    ("API Developer", ["Python", "FastAPI"], ["PostgreSQL", "Docker"]),
]


def _timestamp(rng: random.Random, start: datetime, end: datetime) -> str:
    seconds = int((end - start).total_seconds())
    return (start + timedelta(seconds=rng.randint(0, seconds))).isoformat().replace("+00:00", "Z")


def generate_dataset(seed: int = SEED) -> dict[str, list[dict[str, Any]]]:
    """Return candidates, jobs and application outcomes using an isolated RNG."""
    rng = random.Random(seed)

    candidates = []
    for i in range(1, 301):
        # Include a meaningful number of fresh graduates / sparse profiles.
        years_exp = rng.choices([0, 1, 2, 3, 4, 5, 6, 7, 8], weights=[28, 18, 15, 12, 9, 7, 5, 3, 3])[0]
        skill_count = rng.randint(1, 2) if years_exp == 0 else rng.randint(2, 7)
        raw_skills = rng.sample(SKILLS, k=skill_count)
        name = f"Candidate {i:03d}"
        skill_text = ", ".join(raw_skills)
        resume_text = (
            f"{name} is a {'fresh graduate' if years_exp == 0 else f'professional with {years_exp} years of experience'}. "
            f"Skills include {skill_text}. Interested in software and technology roles."
        )
        candidates.append({
            "candidate_id": f"C{i:04d}",
            "city": rng.choice(CITIES),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text,
        })

    jobs = []
    for i in range(1, 61):
        title, required, preferred = JOB_TEMPLATES[(i - 1) % len(JOB_TEMPLATES)]
        # Small variations keep the generated postings from being identical.
        required_skills = list(required)
        preferred_skills = list(preferred)
        if rng.random() < 0.35:
            required_skills.append(rng.choice(["Git", "Docker", "JavaScript", "SQL"]))
        jobs.append({
            "job_id": f"J{i:03d}",
            "title": title if i <= len(JOB_TEMPLATES) else f"{title} {((i - 1) // len(JOB_TEMPLATES)) + 1}",
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "created_at": _timestamp(rng, BASE_TIME, BASE_TIME + timedelta(days=150)),
        })

    candidate_ids = [c["candidate_id"] for c in candidates]
    job_ids = [j["job_id"] for j in jobs]
    outcomes = []
    for i in range(1, 1201):
        candidate_id = rng.choice(candidate_ids)
        job_id = rng.choice(job_ids)
        candidate = candidates[int(candidate_id[1:]) - 1]
        job = jobs[int(job_id[1:]) - 1]
        candidate_skills = {s.strip().lower() for s in candidate["raw_skills"]}
        required_skills = {s.strip().lower() for s in job["required_skills"]}
        overlap = len(candidate_skills & required_skills)
        # Synthetic label: skill overlap and experience influence, with noise.
        probability = min(0.92, 0.08 + 0.22 * overlap + 0.035 * min(candidate["years_exp"], 6))
        shortlisted = int(rng.random() < probability)
        outcomes.append({
            "candidate_id": candidate_id,
            "job_id": job_id,
            "applied_at": _timestamp(rng, BASE_TIME, BASE_TIME + timedelta(days=182)),
            "shortlisted": shortlisted,
        })

    return {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}


def write_jsonl(records: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def generate_files(output_dir: Path, seed: int = SEED) -> dict[str, int]:
    dataset = generate_dataset(seed)
    for name, records in dataset.items():
        write_jsonl(records, output_dir / f"{name}.jsonl")
    return {name: len(records) for name, records in dataset.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate deterministic synthetic resume-matching data.")
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--output-dir", type=Path, default=Path("data/synthetic"))
    args = parser.parse_args()
    counts = generate_files(args.output_dir, args.seed)
    print(f"Generated dataset with seed={args.seed}: " +
          ", ".join(f"{name}={count}" for name, count in counts.items()))


if __name__ == "__main__":
    main()
