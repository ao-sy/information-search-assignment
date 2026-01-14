import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class SearchEngine:
    def __init__(self, documents_df, user_logs_df):
        """
        Initialize the search engine.
        :param documents_df: DataFrame containing document data.
        :param user_logs_df: DataFrame containing user interaction logs.
        """
        self.documents = documents_df
        self.user_logs = user_logs_df
        
        # Initialize Vectorizer
        # Using 'english' stop words to remove common words
        self.vectorizer = TfidfVectorizer(stop_words='english')
        
        # Fit and transform the document content to create the document-term matrix
        # We combine title and content for better retrieval context
        self.documents['text_for_vectorization'] = self.documents['title'] + " " + self.documents['content']
        self.tfidf_matrix = self.vectorizer.fit_transform(self.documents['text_for_vectorization'])
        
    def search(self, query, top_k=10):
        """
        Perform keyword-based search using TF-IDF and Cosine Similarity.
        :param query: User query string.
        :param top_k: Number of top results to return.
        :return: List of dictionaries containing document details and relevance scores.
        """
        # Transform the query to the same vector space
        query_vec = self.vectorizer.transform([query])
        
        # Calculate cosine similarity between query and all documents
        # flatten() converts the result from [[score1, score2...]] to [score1, score2...]
        similarity_scores = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # Get top_k indices sorted by score descending
        # argsort returns indices of sorted elements, we take the last k and reverse them
        top_indices = similarity_scores.argsort()[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if similarity_scores[idx] > 0: # Filter out zero relevance if desired, but keeping all for now
                doc = self.documents.iloc[idx].to_dict()
                doc['relevance_score'] = float(similarity_scores[idx])
                # Initialize interest score as 0 for later
                doc['interest_score'] = 0.0 
                doc['final_score'] = doc['relevance_score'] # Default final score
                results.append(doc)
                
        return results

    def personalized_rerank(self, user_id, retrieved_docs):
        """
        Re-rank retrieved documents based on user history.
        :param user_id: ID of the current user.
        :param retrieved_docs: List of documents returned by search().
        :return: Re-ranked list of documents.
        """
        # 1. Build User Profile
        user_clicks = self.user_logs[self.user_logs['user_id'] == user_id]
        
        if user_clicks.empty:
            # Cold start: No history, return original order
            return retrieved_docs
        
        # Get IDs of clicked documents
        clicked_doc_ids = user_clicks['doc_id'].unique()
        
        # Find indices of these docs in the main dataframe (to get their vectors)
        # We need to map doc_id to the matrix index
        # Assuming documents dataframe index aligns with matrix index (0 to N-1)
        # self.documents index was reset or is default RangeIndex 0..19
        
        clicked_indices = self.documents.index[self.documents['doc_id'].isin(clicked_doc_ids)].tolist()
        
        if not clicked_indices:
             return retrieved_docs

        # Calculate User Vector (Mean of clicked doc vectors)
        # slicing the sparse matrix
        clicked_vectors = self.tfidf_matrix[clicked_indices]
        # Calculate mean along axis 0 (rows) - resulting in a 1xV matrix
        user_profile_vector = np.mean(clicked_vectors, axis=0)
        
        # Convert matrix to array if necessary, though cosine_similarity handles it
        user_profile_vector = np.asarray(user_profile_vector)

        # 2. Calculate Interest Similarity for each retrieved doc
        for doc in retrieved_docs:
            # Find the vector for this specific doc
            # We need to find the original index of this doc in the TF-IDF matrix
            # Since retrieved_docs contains data from self.documents, we can lookup by doc_id
            original_idx = self.documents.index[self.documents['doc_id'] == doc['doc_id']][0]
            doc_vector = self.tfidf_matrix[original_idx]
            
            # Compute similarity
            interest_sim = cosine_similarity(user_profile_vector, doc_vector)[0][0]
            doc['interest_score'] = float(interest_sim)
            
            # 3. Compute Final Score
            # Formula: 0.7 * Search_Relevance + 0.3 * User_Interest_Similarity
            doc['final_score'] = 0.7 * doc['relevance_score'] + 0.3 * doc['interest_score']

        # 4. Sort by Final Score
        reranked_docs = sorted(retrieved_docs, key=lambda x: x['final_score'], reverse=True)
        
        return reranked_docs

    def add_log(self, user_id, doc_id):
        """
        Add a new interaction log to the system.
        :param user_id: ID of the user performing the action.
        :param doc_id: ID of the document interacted with.
        """
        new_log = pd.DataFrame([{
            "user_id": user_id,
            "doc_id": doc_id,
            "interaction_type": "click",
            "timestamp": pd.Timestamp.now()
        }])
        # Append to the existing logs DataFrame
        self.user_logs = pd.concat([self.user_logs, new_log], ignore_index=True)
