#!/usr/bin/env python3
"""
Generates a clean, analytics-ready recruitment dataset for the
dashboard - one row per application, already modeled the way a BI tool
would want it (this is the "downstream of the cleaning pipeline" stage;
see the sql-recruitment-analytics project for the raw-to-clean step).

Stdlib only, fixed seed => reproducible.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(99)

OUT_DIR = Path(__file__).parent

DEPARTMENTS = ["Engineering", "Sales", "Marketing", "Data & Analytics",
               "Customer Support", "Product", "Finance", "HR"]
POSITIONS = {
    "Engineering": ["Backend Engineer", "Frontend Engineer", "QA Engineer", "DevOps Engineer"],
    "Sales": ["Account Executive", "Sales Development Rep", "Sales Manager"],
    "Marketing": ["Marketing Specialist", "Content Marketer", "Growth Marketer"],
    "Data & Analytics": ["Data Analyst", "Data Engineer", "BI Analyst"],
    "Customer Support": ["Support Specialist", "Support Team Lead"],
    "Product": ["Product Manager", "Product Designer"],
    "Finance": ["Financial Analyst", "Accountant"],
    "HR": ["Recruiter", "HR Generalist"],
}
LOCATIONS = ["Belgrade", "Novi Sad", "Nis", "Remote", "Zagreb"]
SOURCES = ["LinkedIn", "Referral", "Job Board", "Agency", "Career Site"]
RECRUITERS = ["Milica Stanic", "Nikola Rakic", "Jovana Simic", "Petar Lukic", "Ana Vujic"]
FIRST_NAMES = ["Ana", "Marko", "Jovana", "Nikola", "Milica", "Stefan", "Ivana", "Aleksandar",
               "Jelena", "Petar", "Marija", "Luka", "Teodora", "Nemanja", "Sara", "Vuk"]
LAST_NAMES = ["Jovanovic", "Petrovic", "Nikolic", "Markovic", "Ilic", "Stojanovic",
              "Kovacevic", "Pavlovic", "Djordjevic", "Popovic"]


def rand_date(start: date, end: date) -> date:
    return start + timedelta(days=random.randint(0, (end - start).days))


rows = []
start_range = date(2024, 1, 1)
end_range = date(2025, 12, 31)

for i in range(1, 1401):
    dept = random.choice(DEPARTMENTS)
    applied_date = rand_date(start_range, end_range)
    source = random.choice(SOURCES)
    recruiter = random.choice(RECRUITERS)

    outcome_roll = random.random()
    reached_screening = outcome_roll >= 0.35
    reached_interview = outcome_roll >= 0.60
    reached_offer = outcome_roll >= 0.80
    hired = outcome_roll >= 0.90

    days_to_hire = None
    hire_date = ""
    cost_of_hire = ""
    starting_salary = ""
    if hired:
        days_to_hire = random.randint(18, 55)
        hire_date = (applied_date + timedelta(days=days_to_hire)).isoformat()
        cost_of_hire = random.randint(300, 2200)
        starting_salary = random.randint(1200, 4500)

    interview_score = round(random.uniform(4.0, 9.5), 1) if reached_interview else ""

    rows.append({
        "application_id": i,
        "candidate_name": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
        "department": dept,
        "position_title": random.choice(POSITIONS[dept]),
        "location": random.choice(LOCATIONS),
        "source": source,
        "recruiter": recruiter,
        "applied_date": applied_date.isoformat(),
        "reached_screening": reached_screening,
        "reached_interview": reached_interview,
        "reached_offer": reached_offer,
        "hired": hired,
        "hire_date": hire_date,
        "days_to_hire": days_to_hire if days_to_hire is not None else "",
        "cost_of_hire": cost_of_hire,
        "starting_salary": starting_salary,
        "interview_score": interview_score,
    })

path = OUT_DIR / "recruitment_data.csv"
with open(path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print(f"wrote {len(rows)} rows -> {path}")
