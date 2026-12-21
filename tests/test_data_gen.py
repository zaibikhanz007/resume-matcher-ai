from pathlib import Path

from matcher.data_gen import generate_dataset, generate_files


def test_same_seed_generates_identical_data():
    first = generate_dataset(seed=42)
    second = generate_dataset(seed=42)
    assert first == second
    assert len(first["candidates"]) == 300
    assert len(first["jobs"]) == 60
    assert len(first["outcomes"]) == 1200


def test_generated_jsonl_files_are_byte_identical(tmp_path: Path):
    first_dir = tmp_path / "first"
    second_dir = tmp_path / "second"
    generate_files(first_dir, seed=42)
    generate_files(second_dir, seed=42)

    for filename in ("candidates.jsonl", "jobs.jsonl", "outcomes.jsonl"):
        assert (first_dir / filename).read_bytes() == (second_dir / filename).read_bytes()


def test_outcomes_reference_existing_records():
    data = generate_dataset(seed=42)
    candidate_ids = {item["candidate_id"] for item in data["candidates"]}
    job_ids = {item["job_id"] for item in data["jobs"]}
    assert all(item["candidate_id"] in candidate_ids for item in data["outcomes"])
    assert all(item["job_id"] in job_ids for item in data["outcomes"])
    assert {item["shortlisted"] for item in data["outcomes"]} <= {0, 1}
