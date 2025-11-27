"""LangChain tools for job seekers."""
import os
from typing import List, Dict, Any, Optional
from langchain_core.tools import tool

try:
    from ...infrastructure.mongodb.connection import MongoDBConnection
    from ...repositories.company_repository import CompanyStore
    from ...services.embeddings.job_portal_embeddings import JobPortalEmbeddings
except ImportError:
    from job_portal.infrastructure.mongodb.connection import MongoDBConnection
    from job_portal.repositories.company_repository import CompanyStore
    from job_portal.services.embeddings.job_portal_embeddings import JobPortalEmbeddings


# Initialize services (lazy loading)
_db_connection = None
_company_store = None
_embeddings = None


def _get_company_store() -> CompanyStore:
    """Get or create company store instance."""
    global _db_connection, _company_store
    if _company_store is None:
        _db_connection = MongoDBConnection()
        collection = _db_connection.get_collection("companies")
        _company_store = CompanyStore(collection)
    return _company_store


def _get_embeddings() -> JobPortalEmbeddings:
    """Get or create embeddings service instance."""
    global _embeddings
    if _embeddings is None:
        _embeddings = JobPortalEmbeddings()
    return _embeddings


@tool
def search_jobs(requirements: str, limit: int = 5) -> str:
    """
    Search for job postings that match the given requirements.
    
    Use this tool when a job seeker wants to find matching companies and job opportunities.
    The tool performs vector similarity search to find the best matches.
    
    Args:
        requirements: Job requirements as natural language text (e.g., "Python developer with 5 years experience")
        limit: Maximum number of results to return (default: 5)
        
    Returns:
        Formatted string with matching job postings including company name, job title, 
        location, and similarity score.
    """
    try:
        # Generate embedding for requirements
        embeddings = _get_embeddings()
        requirements_embedding = embeddings.embed_search_query(requirements)
        
        # Search for matching companies
        company_store = _get_company_store()
        results = company_store.vector_search(
            query_vector=requirements_embedding,
            limit=limit,
            num_candidates=limit * 10,
            vector_field="requirements_embedding"
        )
        
        if not results:
            return "No matching job postings found."
        
        # Format results
        output = f"Found {len(results)} matching job posting(s):\n\n"
        for i, job in enumerate(results, 1):
            score = job.get('score', 0)
            output += f"{i}. {job.get('company_name', 'Unknown Company')}\n"
            output += f"   Job: {job.get('job_title', 'N/A')}\n"
            output += f"   Location: {job.get('location', 'N/A')}\n"
            output += f"   Remote: {job.get('remote_policy', 'N/A')}\n"
            output += f"   Experience: {job.get('experience_level', 'N/A')}\n"
            output += f"   Match Score: {score:.3f}\n"
            output += f"   ID: {job.get('_id')}\n\n"
        
        return output
        
    except Exception as e:
        return f"Error searching for jobs: {str(e)}"


@tool
def get_company_details(company_id: str) -> str:
    """
    Get detailed information about a specific company and job posting.
    
    Use this tool when you need to retrieve full details about a company
    after finding it through search.
    
    Args:
        company_id: The MongoDB ObjectId of the company document
        
    Returns:
        Formatted string with complete company and job posting details.
    """
    try:
        company_store = _get_company_store()
        company = company_store.get_by_id(company_id)
        
        if not company:
            return f"Company with ID {company_id} not found."
        
        # Format detailed output
        output = f"Company: {company.get('company_name', 'Unknown')}\n"
        output += f"Job Title: {company.get('job_title', 'N/A')}\n"
        output += f"Company Size: {company.get('company_size', 'N/A')}\n"
        output += f"Industry: {company.get('industry', 'N/A')}\n"
        output += f"Location: {company.get('location', 'N/A')}\n"
        output += f"Remote Policy: {company.get('remote_policy', 'N/A')}\n"
        output += f"Experience Level: {company.get('experience_level', 'N/A')}\n"
        
        salary = company.get('salary_range')
        if salary:
            output += f"Salary Range: ${salary.get('min', 0):,.0f} - ${salary.get('max', 0):,.0f}\n"
        
        skills = company.get('required_skills', [])
        if skills:
            output += f"Required Skills: {', '.join(skills)}\n"
        
        output += f"\nJob Description:\n{company.get('job_description', 'N/A')}\n"
        
        return output
        
    except Exception as e:
        return f"Error retrieving company details: {str(e)}"


@tool
def compare_companies(company_ids: str) -> str:
    """
    Compare multiple companies side-by-side.
    
    Use this tool when a job seeker wants to compare different job opportunities.
    Provide company IDs as a comma-separated string.
    
    Args:
        company_ids: Comma-separated list of company MongoDB ObjectIds (e.g., "id1,id2,id3")
        
    Returns:
        Formatted comparison table of the companies.
    """
    try:
        # Parse company IDs
        ids = [id.strip() for id in company_ids.split(',')]
        
        if len(ids) < 2:
            return "Please provide at least 2 company IDs to compare."
        
        if len(ids) > 5:
            return "Maximum 5 companies can be compared at once."
        
        # Fetch all companies
        company_store = _get_company_store()
        companies = []
        for company_id in ids:
            company = company_store.get_by_id(company_id)
            if company:
                companies.append(company)
        
        if not companies:
            return "No valid companies found with the provided IDs."
        
        # Format comparison
        output = f"Comparing {len(companies)} job opportunities:\n\n"
        
        for i, company in enumerate(companies, 1):
            output += f"{'='*60}\n"
            output += f"Option {i}: {company.get('company_name', 'Unknown')}\n"
            output += f"{'='*60}\n"
            output += f"Job Title: {company.get('job_title', 'N/A')}\n"
            output += f"Location: {company.get('location', 'N/A')}\n"
            output += f"Remote: {company.get('remote_policy', 'N/A')}\n"
            output += f"Experience: {company.get('experience_level', 'N/A')}\n"
            output += f"Company Size: {company.get('company_size', 'N/A')}\n"
            output += f"Industry: {company.get('industry', 'N/A')}\n"
            
            salary = company.get('salary_range')
            if salary:
                output += f"Salary: ${salary.get('min', 0):,.0f} - ${salary.get('max', 0):,.0f}\n"
            
            skills = company.get('required_skills', [])
            if skills:
                output += f"Skills: {', '.join(skills[:5])}\n"
            
            output += "\n"
        
        return output
        
    except Exception as e:
        return f"Error comparing companies: {str(e)}"
