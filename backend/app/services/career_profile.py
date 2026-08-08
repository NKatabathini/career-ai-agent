from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.candidate import Candidate


def get_or_create_candidate(db: Session) -> Candidate:
    candidate = db.scalar(select(Candidate).limit(1))

    if candidate:
        return candidate

    candidate = Candidate(
        name="Naresh Katabathini",
        current_title="Senior Data Engineer",
        current_company="LSEG",
        years_experience=11,
        location="Hyderabad",
        target_locations=[
            "Hyderabad",
            "Bengaluru",
            "Pune",
            "Chennai",
            "Remote India",
        ],
        target_roles=[
            "Staff Data Engineer",
            "Principal Data Engineer",
            "Lead Data Engineer",
            "Data Platform Architect",
            "Cloud Data Architect",
            "Data Architect",
            "Senior Data Architect",
            "Engineering Manager - Data",
        ],
        domains=[
            "Financial Services",
            "FinTech",
            "Capital Markets",
            "Telecom",
            "Healthcare",
        ],
        minimum_salary=5000000,
        skills={
            "languages": ["Python", "Scala", "Java", "SQL"],
            "big_data": [
                "Apache Spark",
                "PySpark",
                "Hadoop",
                "Hive",
                "Kafka",
                "Oozie",
                "Sqoop",
                "YARN",
                "Tez",
            ],
            "cloud": ["AWS", "Azure", "GCP"],
            "data_platform": [
                "Snowflake",
                "Snowpark",
                "Databricks",
                "AWS Glue",
                "S3",
                "Lambda",
                "IAM",
            ],
            "engineering": [
                "ETL",
                "Data Modeling",
                "Performance Tuning",
                "CI/CD",
                "Jenkins",
                "GitHub",
            ],
        },
    )

    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    return candidate


def candidate_dict(candidate: Candidate) -> dict:
    return {
        "name": candidate.name,
        "current_title": candidate.current_title,
        "current_company": candidate.current_company,
        "years_experience": candidate.years_experience,
        "location": candidate.location,
        "target_locations": candidate.target_locations,
        "target_roles": candidate.target_roles,
        "minimum_salary": candidate.minimum_salary,
        "domains": candidate.domains,
        "skills": candidate.skills,
    }
