import os
import sys
import subprocess
import time

# Add the project root to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def test_imports():
    """Test if all required modules can be imported."""
    print("Testing imports...")
    try:
        from src.cv_parser.parser import CVParser
        print("✓ CV Parser imported successfully")
        
        from src.nlp_processor.embeddings import EmbeddingsGenerator
        print("✓ Embeddings Generator imported successfully")
        
        from src.nlp_processor.summarizer import Summarizer
        print("✓ Summarizer imported successfully")
        
        from src.matching_engine.matcher import TalentMatcher
        print("✓ Talent Matcher imported successfully")
        
        from src.database.mongodb_manager import MongoDBManager
        print("✓ MongoDB Manager imported successfully")
        
        from src.notifications.notifier import NotificationManager
        print("✓ Notification Manager imported successfully")
        
        return True
    except Exception as e:
        print(f"✗ Import failed: {str(e)}")
        return False

def test_cv_parser():
    """Test CV parser functionality."""
    print("\nTesting CV Parser...")
    try:
        from src.cv_parser.parser import CVParser
        
        cv_parser = CVParser()
        
        # Create a test resume file
        test_resume_path = "test_resume.txt"
        test_content = """
        John Doe
        Email: john.doe@example.com
        Phone: (555) 123-4567
        
        EXPERIENCE:
        Software Developer at Tech Corp (2020-2023)
        - Developed web applications using Python and JavaScript
        - Worked with databases and APIs
        
        EDUCATION:
        Bachelor of Science in Computer Science
        University of Technology (2016-2020)
        
        SKILLS:
        Python, JavaScript, SQL, React, Django, Machine Learning
        """
        
        with open(test_resume_path, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        # Parse the test resume
        parsed_data = cv_parser.parse_cv(test_resume_path)
        
        print(f"✓ Name extracted: {parsed_data['name']}")
        print(f"✓ Skills found: {len(parsed_data['skills'])} skills")
        print(f"✓ Contact info: {parsed_data['contact_info']}")
        
        # Clean up
        os.remove(test_resume_path)
        
        return True
    except Exception as e:
        print(f"✗ CV Parser test failed: {str(e)}")
        return False

def test_nlp_components():
    """Test NLP components."""
    print("\nTesting NLP Components...")
    try:
        from src.nlp_processor.embeddings import EmbeddingsGenerator
        from src.nlp_processor.summarizer import Summarizer
        
        # Test embeddings
        embeddings_gen = EmbeddingsGenerator()
        test_text = "This is a test text for embedding generation."
        embeddings = embeddings_gen.generate_embeddings([test_text])
        print(f"✓ Embeddings generated: shape {embeddings.shape}")
        
        # Test summarizer
        summarizer = Summarizer()
        long_text = """
        This is a longer text that needs to be summarized. It contains multiple sentences
        and provides information about various topics. The summarizer should be able to
        extract the key points and create a concise summary of the main content.
        This text is used for testing purposes to ensure the summarization functionality
        works correctly in our TalentMatch NLP system.
        """
        summary = summarizer.summarize_text(long_text)
        print(f"✓ Text summarized: {summary[:100]}...")
        
        return True
    except Exception as e:
        print(f"✗ NLP Components test failed: {str(e)}")
        return False

def test_matching_engine():
    """Test matching engine."""
    print("\nTesting Matching Engine...")
    try:
        from src.matching_engine.matcher import TalentMatcher
        from src.cv_parser.parser import CVParser
        
        talent_matcher = TalentMatcher()
        cv_parser = CVParser()
        
        # Create test data
        test_resumes = [
            {
                "id": 1,
                "name": "Alice Smith",
                "skills": ["python", "machine learning", "sql"],
                "full_text": "Alice Smith is a data scientist with expertise in Python, machine learning, and SQL databases."
            },
            {
                "id": 2,
                "name": "Bob Johnson",
                "skills": ["javascript", "react", "node.js"],
                "full_text": "Bob Johnson is a frontend developer specializing in JavaScript, React, and Node.js applications."
            }
        ]
        
        # Add resumes to index
        talent_matcher.add_resumes_to_index(test_resumes)
        print(f"✓ Added {len(test_resumes)} test resumes to index")
        
        # Test matching
        job_description = "We are looking for a Python developer with machine learning experience."
        matches = talent_matcher.find_matching_candidates(job_description, k=2)
        
        print(f"✓ Found {len(matches)} matches")
        for match in matches:
            print(f"  - {match['name']}: {match['similarity_percentage']:.1f}%")
        
        return True
    except Exception as e:
        print(f"✗ Matching Engine test failed: {str(e)}")
        return False

def test_api_endpoints():
    """Test API endpoints."""
    print("\nTesting API Endpoints...")
    try:
        import requests
        import time
        
        # Wait a moment for the API to be ready
        time.sleep(2)
        
        # Test health endpoint
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✓ Health endpoint working")
        else:
            print(f"✗ Health endpoint failed: {response.status_code}")
            return False
        
        # Test root endpoint
        response = requests.get("http://localhost:8000/", timeout=5)
        if response.status_code == 200:
            print("✓ Root endpoint working")
        else:
            print(f"✗ Root endpoint failed: {response.status_code}")
            return False
        
        return True
    except Exception as e:
        print(f"✗ API test failed: {str(e)}")
        print("Note: Make sure the API server is running (python run_api.py)")
        return False

def run_all_tests():
    """Run all integration tests."""
    print("=" * 50)
    print("TalentMatch NLP - Integration Tests")
    print("=" * 50)
    
    tests = [
        ("Import Tests", test_imports),
        ("CV Parser Tests", test_cv_parser),
        ("NLP Components Tests", test_nlp_components),
        ("Matching Engine Tests", test_matching_engine),
        ("API Endpoints Tests", test_api_endpoints)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 30)
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 50)
    print("TEST RESULTS SUMMARY")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "PASSED" if result else "FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nTotal: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("\n🎉 All tests passed! The system is ready for use.")
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed. Please check the errors above.")
    
    return passed == len(tests)

if __name__ == "__main__":
    run_all_tests()

