import hashlib

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.agents.job_matcher import match_job
from app.db.database import get_db
from app.models.job import Job
from app.models.job_analysis import JobAnalysis
from app.schemas.job import JobCreate
from app.services.career_profile import candidate_dict, get_or_create_candidate
from app.services.linkedin_search import search_linkedin_jobs
from pydantic import BaseModel
from typing import Optional

class JobSearchRequest(BaseModel):
    keyword: str
    location: Optional[str] = "United States"

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("/analyze")
def analyze_job(payload: JobCreate, db: Session = Depends(get_db)):
    external_id = hashlib.sha256(
        f"{payload.company}|{payload.title}|{payload.url}|{payload.description}".encode()
    ).hexdigest()

    existing = db.scalar(
        select(Job).where(Job.external_id == external_id)
    )

    if existing:
        analysis = db.scalar(
            select(JobAnalysis).where(JobAnalysis.job_id == existing.id)
        )
        if analysis:
            return _response(existing, analysis)

    job = Job(
        source="manual",
        external_id=external_id,
        company=payload.company,
        title=payload.title,
        location=payload.location,
        description=payload.description,
        job_url=payload.url,
        salary_min=payload.salary_min,
        salary_max=payload.salary_max,
    )

    db.add(job)
    db.flush()

    candidate = get_or_create_candidate(db)

    result = match_job(
        candidate_dict(candidate),
        {
            "company": payload.company,
            "title": payload.title,
            "location": payload.location,
            "description": payload.description,
            "salary_min": payload.salary_min,
            "salary_max": payload.salary_max,
            "url": payload.url,
        },
    )

    analysis = JobAnalysis(
        job_id=job.id,
        match_score=result.match_score,
        technical_score=result.technical_score,
        experience_score=result.experience_score,
        domain_score=result.domain_score,
        architecture_score=result.architecture_score,
        leadership_score=result.leadership_score,
        cloud_score=result.cloud_score,
        location_score=result.location_score,
        matched_skills=result.matched_skills,
        missing_skills=result.missing_skills,
        strengths=result.strengths,
        risks=result.risks,
        recommendation=result.recommendation,
        reason=result.reason,
    )

    db.add(analysis)
    db.commit()
    db.refresh(job)
    db.refresh(analysis)

    return _response(job, analysis)


@router.post("/search")
def search_and_analyze_jobs(payload: JobSearchRequest, db: Session = Depends(get_db)):
    jobs_data = search_linkedin_jobs(payload.keyword, payload.location)
    results = []
    
    if jobs_data is None:
        jobs_data = []
        
    candidate = get_or_create_candidate(db)
    
    for job_info in jobs_data[:5]: # limit to top 5
        title = job_info.get("title", "")
        company = job_info.get("company", {}).get("name", "") if isinstance(job_info.get("company"), dict) else job_info.get("company", "")
        location = job_info.get("location", "")
        job_url = job_info.get("url", "")
        description = job_info.get("description", title)
        
        external_id = hashlib.sha256(
            f"{company}|{title}|{job_url}|{description}".encode()
        ).hexdigest()
        
        existing = db.scalar(select(Job).where(Job.external_id == external_id))
        if existing:
            analysis = db.scalar(select(JobAnalysis).where(JobAnalysis.job_id == existing.id))
            if analysis:
                results.append(_response(existing, analysis))
                continue
                
        job = Job(
            source="linkedin",
            external_id=external_id,
            company=company,
            title=title,
            location=location,
            description=description,
            job_url=job_url,
        )
        db.add(job)
        db.flush()
        
        result = match_job(
            candidate_dict(candidate),
            {
                "company": company,
                "title": title,
                "location": location,
                "description": description,
                "salary_min": None,
                "salary_max": None,
                "url": job_url,
            },
        )
        
        analysis = JobAnalysis(
            job_id=job.id,
            match_score=result.match_score,
            technical_score=result.technical_score,
            experience_score=result.experience_score,
            domain_score=result.domain_score,
            architecture_score=result.architecture_score,
            leadership_score=result.leadership_score,
            cloud_score=result.cloud_score,
            location_score=result.location_score,
            matched_skills=result.matched_skills,
            missing_skills=result.missing_skills,
            strengths=result.strengths,
            risks=result.risks,
            recommendation=result.recommendation,
            reason=result.reason,
        )
        db.add(analysis)
        db.commit()
        db.refresh(job)
        db.refresh(analysis)
        
        results.append(_response(job, analysis))
        
    return results

@router.get("")
def list_jobs(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Job, JobAnalysis)
        .join(JobAnalysis, Job.id == JobAnalysis.job_id)
        .order_by(desc(JobAnalysis.match_score))
    ).all()

    return [_response(job, analysis) for job, analysis in rows]


def _response(job: Job, analysis: JobAnalysis):
    return {
        "id": str(job.id),
        "company": job.company,
        "title": job.title,
        "location": job.location,
        "url": job.job_url,
        "salary_min": job.salary_min,
        "salary_max": job.salary_max,
        "match_score": analysis.match_score,
        "recommendation": analysis.recommendation,
        "technical_score": analysis.technical_score,
        "experience_score": analysis.experience_score,
        "domain_score": analysis.domain_score,
        "architecture_score": analysis.architecture_score,
        "leadership_score": analysis.leadership_score,
        "cloud_score": analysis.cloud_score,
        "location_score": analysis.location_score,
        "matched_skills": analysis.matched_skills,
        "missing_skills": analysis.missing_skills,
        "strengths": analysis.strengths,
        "risks": analysis.risks,
        "reason": analysis.reason,
    }
