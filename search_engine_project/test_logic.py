from data_loader import DataLoader
from search_engine import SearchEngine
import pandas as pd

def test_system():
    print("--- Initializing Data ---")
    loader = DataLoader()
    docs, logs = loader.generate_data()
    print(f"Documents: {len(docs)}")
    print(f"Logs: {len(logs)}")

    engine = SearchEngine(docs, logs)

    query = "new" 
    # Matches: 
    # Tech: "Python 3.12 New Features"
    # Sports: "Premier League Transfer News", "New swimming records"
    
    print(f"\n--- Searching for '{query}' ---")
    
    # 1. Search for User A (Tech lover)
    print("\n[User A - Tech Lover]")
    results_a = engine.search(query)
    reranked_a = engine.personalized_rerank("User A", results_a)
    
    for doc in reranked_a[:3]:
        print(f"Doc: {doc['title']} | Cat: {doc['category']} | Rel: {doc['relevance_score']:.3f} | Int: {doc['interest_score']:.3f} | Final: {doc['final_score']:.3f}")

    # 2. Search for User B (Sports lover)
    print("\n[User B - Sports Lover]")
    results_b = engine.search(query) # Search results are same initially
    reranked_b = engine.personalized_rerank("User B", results_b)
    
    for doc in reranked_b[:3]:
        print(f"Doc: {doc['title']} | Cat: {doc['category']} | Rel: {doc['relevance_score']:.3f} | Int: {doc['interest_score']:.3f} | Final: {doc['final_score']:.3f}")

if __name__ == "__main__":
    test_system()
