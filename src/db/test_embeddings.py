"""Test script for Voyage AI embeddings integration."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def test_api_key():
    """Test if Voyage API key is configured."""
    print("🔑 Testing API Key Configuration...")
    api_key = os.getenv("VOYAGE_API_KEY")
    
    if not api_key:
        print("❌ VOYAGE_API_KEY not found in environment variables")
        print("   Please set it in your .env file")
        return False
    
    print(f"✅ API key found: {api_key[:10]}...")
    return True


def test_embedding_service():
    """Test basic embedding service functionality."""
    print("\n🧪 Testing Embedding Service...")
    
    try:
        from embedding_service import VoyageEmbeddingService
        
        service = VoyageEmbeddingService()
        print("✅ Embedding service initialized")
        
        # Test query embedding
        print("\n   Testing query embedding...")
        query_emb = service.embed_query("Python developer with 5 years experience")
        print(f"   ✅ Query embedding generated: dimension={len(query_emb)}")
        print(f"      First 5 values: {query_emb[:5]}")
        
        # Test document embedding
        print("\n   Testing document embedding...")
        doc_emb = service.embed_document(
            "Senior Python Developer position requiring Django and PostgreSQL experience",
            auto_chunk=False
        )
        print(f"   ✅ Document embedding generated: dimension={len(doc_emb)}")
        print(f"      First 5 values: {doc_emb[:5]}")
        
        # Test batch embedding
        print("\n   Testing batch embedding...")
        batch_embs = service.embed_documents_batch([
            "Python developer",
            "JavaScript developer",
            "Data scientist"
        ])
        print(f"   ✅ Batch embeddings generated: {len(batch_embs)} documents")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Make sure voyageai is installed: pip install voyageai")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_job_portal_embeddings():
    """Test job portal embedding functions."""
    print("\n🏢 Testing Job Portal Embeddings...")
    
    try:
        from job_portal_embeddings import JobPortalEmbeddings
        
        embeddings = JobPortalEmbeddings()
        print("✅ Job portal embeddings initialized")
        
        # Test job posting embedding
        print("\n   Testing job posting embedding...")
        job_emb = embeddings.embed_job_posting(
            job_title="Senior Python Developer",
            job_description="Build scalable backend systems",
            required_skills=["Python", "Django", "PostgreSQL"],
            experience_level="senior"
        )
        print(f"   ✅ Job embedding generated: dimension={len(job_emb)}")
        
        # Test candidate profile embedding
        print("\n   Testing candidate profile embedding...")
        candidate_emb = embeddings.embed_candidate_profile(
            name="Test Candidate",
            current_title="Software Engineer",
            profile_summary="Experienced developer",
            skills=["Python", "Django"],
            years_of_experience=5.0
        )
        print(f"   ✅ Candidate embedding generated: dimension={len(candidate_emb)}")
        
        # Test search query embedding
        print("\n   Testing search query embedding...")
        search_emb = embeddings.embed_job_search_query(
            desired_role="Python Developer",
            desired_skills=["Python", "Django"]
        )
        print(f"   ✅ Search query embedding generated: dimension={len(search_emb)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_similarity():
    """Test embedding similarity."""
    print("\n📊 Testing Embedding Similarity...")
    
    try:
        from job_portal_embeddings import JobPortalEmbeddings
        import numpy as np
        
        embeddings = JobPortalEmbeddings()
        
        # Create similar embeddings
        job1 = embeddings.embed_job_posting(
            job_title="Python Developer",
            job_description="Backend development with Python and Django",
            required_skills=["Python", "Django"],
            experience_level="mid"
        )
        
        job2 = embeddings.embed_job_posting(
            job_title="Python Engineer",
            job_description="Backend engineering using Python and Django framework",
            required_skills=["Python", "Django", "REST APIs"],
            experience_level="mid"
        )
        
        job3 = embeddings.embed_job_posting(
            job_title="Frontend Developer",
            job_description="Build user interfaces with React and TypeScript",
            required_skills=["React", "TypeScript", "CSS"],
            experience_level="mid"
        )
        
        # Calculate cosine similarity
        similarity_1_2 = np.dot(job1, job2)
        similarity_1_3 = np.dot(job1, job3)
        
        print(f"   Similarity (Python jobs): {similarity_1_2:.4f}")
        print(f"   Similarity (Python vs Frontend): {similarity_1_3:.4f}")
        
        if similarity_1_2 > similarity_1_3:
            print("   ✅ Similar jobs have higher similarity score")
            return True
        else:
            print("   ⚠️  Unexpected similarity scores")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Run all tests."""
    print("="*60)
    print("VOYAGE AI EMBEDDINGS - TEST SUITE")
    print("="*60)
    
    results = []
    
    # Test 1: API Key
    results.append(("API Key Configuration", test_api_key()))
    
    # Test 2: Embedding Service
    if results[0][1]:  # Only if API key is configured
        results.append(("Embedding Service", test_embedding_service()))
        results.append(("Job Portal Embeddings", test_job_portal_embeddings()))
        results.append(("Similarity Calculation", test_similarity()))
    else:
        print("\n⚠️  Skipping remaining tests (API key not configured)")
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status}: {test_name}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print(f"\nTotal: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("\n🎉 All tests passed! Embedding system is ready to use.")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")


if __name__ == "__main__":
    main()
