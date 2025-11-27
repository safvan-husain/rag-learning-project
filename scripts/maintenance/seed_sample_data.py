"""Seed sample data for testing (without embeddings for now)."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from job_portal import MongoDBConnection, CompanyStore, JobSeekerStore


def seed_companies():
    """Insert sample company job postings."""
    print("Seeding company data...")
    
    with MongoDBConnection(database_name="job_portal") as conn:
        company_store = CompanyStore(conn.get_collection("companies"))
        
        # Sample companies (using dummy embeddings - replace with real ones)
        companies = [
            {
                "company_id": "comp_001",
                "company_name": "TechCorp",
                "job_title": "Senior Python Developer",
                "job_description": "Looking for experienced Python developer with Django expertise",
                "job_requirements_embedding": [0.1] * 1024,  # Dummy embedding
                "company_size": "51-200",
                "location": "San Francisco, CA",
                "industry": "Technology",
                "remote_policy": "hybrid",
                "required_skills": ["Python", "Django", "PostgreSQL"],
                "experience_level": "senior",
                "salary_range": {"min": 120000, "max": 180000}
            },
            {
                "company_id": "comp_002",
                "company_name": "DataCo",
                "job_title": "Machine Learning Engineer",
                "job_description": "Build ML models for production systems",
                "job_requirements_embedding": [0.2] * 1024,
                "company_size": "201-500",
                "location": "New York, NY",
                "industry": "Technology",
                "remote_policy": "remote",
                "required_skills": ["Python", "TensorFlow", "PyTorch"],
                "experience_level": "mid",
                "salary_range": {"min": 130000, "max": 200000}
            },
            {
                "company_id": "comp_003",
                "company_name": "StartupXYZ",
                "job_title": "Full Stack Developer",
                "job_description": "Join our fast-growing startup",
                "job_requirements_embedding": [0.15] * 1024,
                "company_size": "11-50",
                "location": "Austin, TX",
                "industry": "Technology",
                "remote_policy": "hybrid",
                "required_skills": ["JavaScript", "React", "Node.js"],
                "experience_level": "mid",
                "salary_range": {"min": 90000, "max": 140000}
            }
        ]
        
        for company in companies:
            job_id = company_store.store_job_posting(**company)
            print(f"  ✓ Created job: {company['job_title']} at {company['company_name']}")
        
        print(f"✓ Seeded {len(companies)} job postings")


def seed_job_seekers():
    """Insert sample job seeker profiles."""
    print("\nSeeding job seeker data...")
    
    with MongoDBConnection(database_name="job_portal") as conn:
        jobseeker_store = JobSeekerStore(conn.get_collection("job_seekers"))
        
        # Sample job seekers (using dummy embeddings)
        seekers = [
            {
                "user_id": "user_001",
                "name": "Alice Johnson",
                "profile_summary": "Senior Python developer with 6 years experience in web development",
                "profile_embedding": [0.12] * 1024,
                "years_of_experience": 6.0,
                "skills": ["Python", "Django", "React", "PostgreSQL"],
                "desired_location": "San Francisco, CA",
                "desired_remote_policy": "hybrid",
                "desired_salary_min": 130000,
                "education_level": "bachelors",
                "current_title": "Senior Software Engineer"
            },
            {
                "user_id": "user_002",
                "name": "Bob Smith",
                "profile_summary": "ML engineer passionate about deep learning and NLP",
                "profile_embedding": [0.22] * 1024,
                "years_of_experience": 4.0,
                "skills": ["Python", "TensorFlow", "PyTorch", "NLP"],
                "desired_location": "Remote",
                "desired_remote_policy": "remote",
                "desired_salary_min": 140000,
                "education_level": "masters",
                "current_title": "ML Engineer"
            },
            {
                "user_id": "user_003",
                "name": "Carol Davis",
                "profile_summary": "Full stack developer with startup experience",
                "profile_embedding": [0.18] * 1024,
                "years_of_experience": 3.5,
                "skills": ["JavaScript", "React", "Node.js", "MongoDB"],
                "desired_location": "Austin, TX",
                "desired_remote_policy": "hybrid",
                "desired_salary_min": 100000,
                "education_level": "bachelors",
                "current_title": "Full Stack Developer"
            }
        ]
        
        for seeker in seekers:
            profile_id = jobseeker_store.store_profile(**seeker)
            print(f"  ✓ Created profile: {seeker['name']} - {seeker['current_title']}")
        
        print(f"✓ Seeded {len(seekers)} job seeker profiles")


def verify_data():
    """Verify seeded data."""
    print("\nVerifying data...")
    
    with MongoDBConnection(database_name="job_portal") as conn:
        companies_count = conn.get_collection("companies").count_documents({})
        seekers_count = conn.get_collection("job_seekers").count_documents({})
        
        print(f"  Companies: {companies_count} documents")
        print(f"  Job Seekers: {seekers_count} documents")
        
        # Show sample
        print("\nSample company:")
        sample_company = conn.get_collection("companies").find_one()
        if sample_company:
            print(f"  {sample_company['job_title']} at {sample_company['company_name']}")
        
        print("\nSample job seeker:")
        sample_seeker = conn.get_collection("job_seekers").find_one()
        if sample_seeker:
            print(f"  {sample_seeker['name']} - {sample_seeker['current_title']}")


if __name__ == "__main__":
    print("=" * 60)
    print("Seeding Sample Data")
    print("=" * 60)
    print()
    
    seed_companies()
    seed_job_seekers()
    verify_data()
    
    print("\n" + "=" * 60)
    print("Sample data seeded successfully!")
    print("\nNote: Embeddings are dummy values (all 0.1, 0.2, etc.)")
    print("For real vector search, generate actual embeddings using:")
    print("  - OpenAI embeddings")
    print("  - Sentence Transformers")
    print("  - Cohere embeddings")
    print("=" * 60)
