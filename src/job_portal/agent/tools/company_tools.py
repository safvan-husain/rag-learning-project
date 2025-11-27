"""LangChain tools for companies."""
import os
from typing import List, Dict, Any, Optional
from langchain_core.tools import tool

try:
    from ...infrastructure.mongodb.connection import MongoDBConnection
    from ...repositories.jobseeker_repository import JobSeekerStore
    from ...services.embeddings.job_portal_embeddings import JobPortalEmbeddings
except ImportError:
    from job_portal.infrastructure.mongodb.connection import MongoDBConnection
    from job_portal.repositories.jobseeker_repository import JobSeekerStore
    from job_portal.services.embeddings.job_portal_embeddings import JobPortalEmbeddings


# Initialize services (lazy loading)
_db_connection = None
_jobseeker_store = None
_embeddings = None


def _get_jobseeker_store() -> JobSeekerStore:
    """Get or create job seeker store instance."""
    global _db_connection, _jobseeker_store
    if _jobseeker_store is None:
        _db_connection = MongoDBConnection()
        collection = _db_connection.get_collection("job_seekers")
        _jobseeker_store = JobSeekerStore(collection)
    return _jobseeker_store


def _get_embeddings() -> JobPortalEmbeddings:
    """Get or create embeddings service instance."""
    global _embeddings
    if _embeddings is None:
        _embeddings = JobPortalEmbeddings()
    return _embeddings


@tool
def search_candidates(job_requirements: str, limit: int = 5) -> str:
    """
    Search for candidates that match the given job requirements.
    
    Use this tool when a company wants to find matching candidates for a job opening.
    The tool performs vector similarity search to find the best matches.
    
    Args:
        job_requirements: Job requirements as natural language text (e.g., "Senior Python developer with ML experience")
        limit: Maximum number of results to return (default: 5)
        
    Returns:
        Formatted string with matching candidates including name, title, experience,
        and similarity score.
    """
    try:
        # Generate embedding for requirements
        embeddings = _get_embeddings()
        requirements_embedding = embeddings.embed_search_query(job_requirements)
        
        # Search for matching candidates
        jobseeker_store = _get_jobseeker_store()
        results = jobseeker_store.vector_search(
            query_vector=requirements_embedding,
            limit=limit,
            num_candidates=limit * 10,
            vector_field="profile_embedding"
        )
        
        if not results:
            return "No matching candidates found."
        
        # Format results
        output = f"Found {len(results)} matching candidate(s):\n\n"
        for i, candidate in enumerate(results, 1):
            score = candidate.get('score', 0)
            output += f"{i}. {candidate.get('name', 'Unknown')}\n"
            output += f"   Title: {candidate.get('current_title', 'N/A')}\n"
            output += f"   Experience: {candidate.get('years_of_experience', 0)} years\n"
            output += f"   Location: {candidate.get('desired_location', 'N/A')}\n"
            output += f"   Remote Preference: {candidate.get('desired_remote_policy', 'N/A')}\n"
            output += f"   Education: {candidate.get('education_level', 'N/A')}\n"
            output += f"   Match Score: {score:.3f}\n"
            output += f"   ID: {candidate.get('_id')}\n\n"
        
        return output
        
    except Exception as e:
        return f"Error searching for candidates: {str(e)}"


@tool
def get_candidate_details(candidate_id: str) -> str:
    """
    Get detailed information about a specific candidate.
    
    Use this tool when you need to retrieve full details about a candidate
    after finding them through search.
    
    Args:
        candidate_id: The MongoDB ObjectId of the candidate document
        
    Returns:
        Formatted string with complete candidate profile details.
    """
    try:
        jobseeker_store = _get_jobseeker_store()
        candidate = jobseeker_store.get_by_id(candidate_id)
        
        if not candidate:
            return f"Candidate with ID {candidate_id} not found."
        
        # Format detailed output
        output = f"Candidate: {candidate.get('name', 'Unknown')}\n"
        output += f"Current Title: {candidate.get('current_title', 'N/A')}\n"
        output += f"Experience: {candidate.get('years_of_experience', 0)} years\n"
        output += f"Education: {candidate.get('education_level', 'N/A')}\n"
        output += f"Desired Location: {candidate.get('desired_location', 'N/A')}\n"
        output += f"Remote Preference: {candidate.get('desired_remote_policy', 'N/A')}\n"
        output += f"Availability: {candidate.get('availability', 'N/A')}\n"
        
        salary = candidate.get('desired_salary_min')
        if salary:
            output += f"Desired Salary: ${salary:,.0f}+\n"
        
        skills = candidate.get('skills', [])
        if skills:
            output += f"Skills: {', '.join(skills)}\n"
        
        industries = candidate.get('industries_of_interest', [])
        if industries:
            output += f"Industries of Interest: {', '.join(industries)}\n"
        
        output += f"\nProfile Summary:\n{candidate.get('profile_summary', 'N/A')}\n"
        
        return output
        
    except Exception as e:
        return f"Error retrieving candidate details: {str(e)}"


@tool
def compare_candidates(candidate_ids: str) -> str:
    """
    Compare multiple candidates side-by-side.
    
    Use this tool when a company wants to compare different candidates for a position.
    Provide candidate IDs as a comma-separated string.
    
    Args:
        candidate_ids: Comma-separated list of candidate MongoDB ObjectIds (e.g., "id1,id2,id3")
        
    Returns:
        Formatted comparison table of the candidates.
    """
    try:
        # Parse candidate IDs
        ids = [id.strip() for id in candidate_ids.split(',')]
        
        if len(ids) < 2:
            return "Please provide at least 2 candidate IDs to compare."
        
        if len(ids) > 5:
            return "Maximum 5 candidates can be compared at once."
        
        # Fetch all candidates
        jobseeker_store = _get_jobseeker_store()
        candidates = []
        for candidate_id in ids:
            candidate = jobseeker_store.get_by_id(candidate_id)
            if candidate:
                candidates.append(candidate)
        
        if not candidates:
            return "No valid candidates found with the provided IDs."
        
        # Format comparison
        output = f"Comparing {len(candidates)} candidates:\n\n"
        
        for i, candidate in enumerate(candidates, 1):
            output += f"{'='*60}\n"
            output += f"Candidate {i}: {candidate.get('name', 'Unknown')}\n"
            output += f"{'='*60}\n"
            output += f"Title: {candidate.get('current_title', 'N/A')}\n"
            output += f"Experience: {candidate.get('years_of_experience', 0)} years\n"
            output += f"Education: {candidate.get('education_level', 'N/A')}\n"
            output += f"Location: {candidate.get('desired_location', 'N/A')}\n"
            output += f"Remote: {candidate.get('desired_remote_policy', 'N/A')}\n"
            output += f"Availability: {candidate.get('availability', 'N/A')}\n"
            
            salary = candidate.get('desired_salary_min')
            if salary:
                output += f"Desired Salary: ${salary:,.0f}+\n"
            
            skills = candidate.get('skills', [])
            if skills:
                output += f"Skills: {', '.join(skills[:5])}\n"
            
            output += "\n"
        
        return output
        
    except Exception as e:
        return f"Error comparing candidates: {str(e)}"
