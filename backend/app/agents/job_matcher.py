import json
from app.schemas.matching import JobMatch

def match_job(candidate: dict, job: dict) -> JobMatch:
    """
    Heuristic-based job matcher - no API credits needed.
    
    Scores jobs based on keyword matching and candidate profile alignment.
    This provides realistic evaluation without requiring OpenAI or Claude credits.
    """
    
    # Extract candidate info safely
    candidate_skills = set()
    skills_dict = candidate.get("skills", {})
    if isinstance(skills_dict, dict):
        for skill_category in skills_dict.values():
            if isinstance(skill_category, list):
                candidate_skills.update(s.lower() for s in skill_category)
    
    candidate_experience = float(candidate.get("years_experience", 0) or 0)
    candidate_locations = set(loc.lower() for loc in (candidate.get("target_locations", []) or []))
    candidate_salary = float(candidate.get("minimum_salary", 0) or 0)
    
    # Extract job info safely
    job_description = (job.get("description", "") or "") + " " + (job.get("title", "") or "")
    job_description = job_description.lower()
    job_location = (job.get("location", "") or "").lower()
    job_salary_min = job.get("salary_min")
    job_salary_max = job.get("salary_max")
    
    # Convert salary to float if present
    if job_salary_min is not None:
        job_salary_min = float(job_salary_min)
    if job_salary_max is not None:
        job_salary_max = float(job_salary_max)
    
    # Skill matching
    keywords_to_check = {
        "languages": ["python", "scala", "java", "sql", "go", "rust"],
        "big_data": ["spark", "hadoop", "kafka", "hive", "databricks"],
        "cloud": ["aws", "azure", "gcp", "cloud"],
        "data_platform": ["snowflake", "redshift", "bigquery", "glue"],
        "devops": ["kubernetes", "docker", "terraform", "jenkins"],
    }
    
    matched_skills = []
    missing_skills = []
    
    for category, keywords in keywords_to_check.items():
        for keyword in keywords:
            if keyword in job_description:
                if keyword in candidate_skills:
                    matched_skills.append(keyword.title())
                else:
                    missing_skills.append(keyword.title())
    
    # Remove duplicates
    matched_skills = list(set(matched_skills))
    missing_skills = list(set(missing_skills))
    
    # Score calculations
    technical_score = min(100, len(matched_skills) * 15) if matched_skills else 30
    
    experience_score = 100 if candidate_experience >= 10 else int((candidate_experience / 10.0) * 100) if candidate_experience > 0 else 20
    
    location_score = 100 if any(loc in job_location for loc in candidate_locations) else 50
    
    # Salary score
    if job_salary_min and candidate_salary and candidate_salary > 0:
        salary_score = 100 if job_salary_min >= candidate_salary else max(0, int((job_salary_min / candidate_salary) * 100))
    else:
        salary_score = 60
    
    domain_match = any(domain.lower() in job_description for domain in (candidate.get("domains", []) or []))
    domain_score = 80 if domain_match else 40
    
    leadership_score = 70 if candidate_experience >= 10 else 40
    
    cloud_score = 90 if any(cloud in candidate_skills for cloud in ["aws", "azure", "gcp"]) else 30
    
    architecture_score = 75 if any(skill in candidate_skills for skill in ["data modeling", "architecture", "design"]) else 50
    
    # Calculate overall match
    match_score = int(
        (technical_score * 0.25) +
        (experience_score * 0.20) +
        (domain_score * 0.15) +
        (location_score * 0.15) +
        (salary_score * 0.10) +
        (cloud_score * 0.10) +
        (architecture_score * 0.05)
    )
    
    # Determine recommendation
    if match_score >= 90:
        recommendation = "APPLY"
    elif match_score >= 80:
        recommendation = "REVIEW"
    elif match_score >= 70:
        recommendation = "MAYBE"
    else:
        recommendation = "REJECT"
    
    # Generate reason
    reason_parts = []
    if technical_score >= 80:
        reason_parts.append("Strong technical skills match")
    elif technical_score >= 60:
        reason_parts.append("Adequate technical skills")
    else:
        reason_parts.append("Limited technical skills match")
    
    if experience_score >= 80:
        reason_parts.append("Excellent experience level")
    
    if location_score >= 80:
        reason_parts.append("Preferred location match")
    
    if missing_skills:
        reason_parts.append(f"Missing: {', '.join(missing_skills[:3])}")
    
    reason = ". ".join(reason_parts) + "."
    
    # Strengths
    strengths = []
    if technical_score >= 80:
        strengths.append(f"Strong technical skills ({len(matched_skills)} matched)")
    if experience_score >= 80:
        strengths.append(f"Deep experience ({int(candidate_experience)}+ years)")
    if cloud_score >= 80:
        strengths.append("Cloud platform expertise")
    domains = candidate.get("domains", []) or []
    if domain_match and domains:
        strengths.append(f"Domain expertise in {domains[0]}")
    if location_score >= 80:
        strengths.append(f"Location preference match: {job_location}")
    
    if not strengths:
        strengths = ["Meets basic requirements"]
    
    # Risks
    risks = []
    if missing_skills:
        risks.append(f"Missing {len(missing_skills)} required skills")
    if experience_score < 50:
        risks.append("May be underqualified")
    if experience_score > 90 and match_score >= 80:
        risks.append("May be overqualified for the role")
    if salary_score < 50:
        risks.append("Salary expectations may exceed offer")
    
    if not risks:
        risks = ["No major concerns"]
    
    return JobMatch(
        match_score=match_score,
        technical_score=technical_score,
        experience_score=experience_score,
        domain_score=domain_score,
        architecture_score=architecture_score,
        leadership_score=leadership_score,
        cloud_score=cloud_score,
        location_score=location_score,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        strengths=strengths,
        risks=risks,
        recommendation=recommendation,
        reason=reason,
    )


