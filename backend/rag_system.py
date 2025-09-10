#!/usr/bin/env python3
"""
RAG (Retrieval Augmented Generation) system for the conversational bot
"""

import os
import json
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import logging
from datetime import datetime

from bot_models import RAGDocument, Evidence, Provenance

class RAGSystem:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize the RAG system with sentence transformer model"""
        self.model_name = model_name
        self.model = None
        self.documents: List[RAGDocument] = []
        self.embeddings: np.ndarray = None
        self.threshold = 0.45  # Minimum similarity threshold
        
        try:
            self.model = SentenceTransformer(model_name)
            logging.info(f"✅ Loaded sentence transformer model: {model_name}")
        except Exception as e:
            logging.error(f"❌ Failed to load sentence transformer: {e}")
            self.model = None
    
    def load_documents(self, documents_path: str = "database/rag_documents.json"):
        """Load documents from JSON file and create embeddings"""
        try:
            if not os.path.exists(documents_path):
                logging.warning(f"⚠️ Documents file not found: {documents_path}")
                self._create_sample_documents(documents_path)
            
            with open(documents_path, 'r', encoding='utf-8') as f:
                docs_data = json.load(f)
            
            self.documents = [RAGDocument(**doc) for doc in docs_data]
            
            if self.model:
                self._create_embeddings()
                logging.info(f"✅ Loaded {len(self.documents)} documents with embeddings")
            else:
                logging.warning("⚠️ No model available, documents loaded without embeddings")
                
        except Exception as e:
            logging.error(f"❌ Error loading documents: {e}")
            self._create_sample_documents(documents_path)
    
    def _create_sample_documents(self, documents_path: str):
        """Create sample documents for testing"""
        sample_docs = [
            {
                "doc_id": "faq_001",
                "chunk_id": "faq_001_chunk_1",
                "title": "Application Process FAQ",
                "content": "The application process consists of three stages: resume screening, technical assessment, and final interview. Each stage has specific criteria and timelines.",
                "doc_type": "faq",
                "last_updated": "2024-01-15",
                "version": "1.0",
                "url_or_path": "/faq/application-process"
            },
            {
                "doc_id": "rubric_001",
                "chunk_id": "rubric_001_chunk_1", 
                "title": "Technical Assessment Scoring Rubric",
                "content": "Technical assessments are scored on a scale of 0-100. Passing score is 70. Skills tested include Python programming, machine learning concepts, and problem-solving abilities.",
                "doc_type": "rubric",
                "last_updated": "2024-01-10",
                "version": "2.1",
                "url_or_path": "/rubrics/technical-assessment"
            },
            {
                "doc_id": "policy_001",
                "chunk_id": "policy_001_chunk_1",
                "title": "Dispute Resolution Policy",
                "content": "Candidates can raise disputes within 7 days of receiving results. Disputes are reviewed by human reviewers within 48 hours for standard cases, 8 hours for high-priority cases.",
                "doc_type": "policy",
                "last_updated": "2024-01-20",
                "version": "1.2",
                "url_or_path": "/policies/dispute-resolution"
            }
        ]
        
        os.makedirs(os.path.dirname(documents_path), exist_ok=True)
        with open(documents_path, 'w', encoding='utf-8') as f:
            json.dump(sample_docs, f, indent=2)
        
        logging.info(f"✅ Created sample documents at {documents_path}")
    
    def _create_embeddings(self):
        """Create embeddings for all documents"""
        if not self.model:
            return
        
        try:
            texts = [doc.content for doc in self.documents]
            embeddings = self.model.encode(texts)
            self.embeddings = embeddings
            logging.info(f"✅ Created embeddings for {len(texts)} documents")
        except Exception as e:
            logging.error(f"❌ Error creating embeddings: {e}")
    
    def search(self, query: str, top_k: int = 10) -> List[Tuple[RAGDocument, float]]:
        """Search for relevant documents using semantic similarity"""
        if not self.model or self.embeddings is None:
            # Fallback to keyword matching
            return self._keyword_search(query, top_k)
        
        try:
            # Encode query
            query_embedding = self.model.encode([query])
            
            # Calculate similarities
            similarities = cosine_similarity(query_embedding, self.embeddings)[0]
            
            # Get top results
            top_indices = np.argsort(similarities)[::-1][:top_k]
            
            results = []
            for idx in top_indices:
                if similarities[idx] >= self.threshold:
                    results.append((self.documents[idx], float(similarities[idx])))
            
            return results
            
        except Exception as e:
            logging.error(f"❌ Error in semantic search: {e}")
            return self._keyword_search(query, top_k)
    
    def _keyword_search(self, query: str, top_k: int) -> List[Tuple[RAGDocument, float]]:
        """Fallback keyword-based search"""
        query_words = query.lower().split()
        results = []
        
        for doc in self.documents:
            content_words = doc.content.lower().split()
            matches = sum(1 for word in query_words if word in content_words)
            if matches > 0:
                score = matches / len(query_words)
                results.append((doc, score))
        
        # Sort by score and return top_k
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]
    
    def get_evidence(self, query: str, max_evidence: int = 3) -> List[Evidence]:
        """Get evidence for a query with proper formatting"""
        search_results = self.search(query, top_k=max_evidence)
        evidence = []
        
        for doc, score in search_results:
            evidence.append(Evidence(
                source_id=doc.doc_id,
                doc_title=doc.title,
                doc_timestamp=doc.last_updated,
                snippet=doc.content[:200] + "..." if len(doc.content) > 200 else doc.content
            ))
        
        return evidence
    
    def get_provenance(self, query: str) -> List[Provenance]:
        """Get provenance information for sources"""
        search_results = self.search(query, top_k=5)
        provenance = []
        
        for doc, score in search_results:
            provenance.append(Provenance(
                source_id=doc.doc_id,
                doc_title=doc.title,
                url_or_path=doc.url_or_path,
                last_updated=doc.last_updated
            ))
        
        return provenance
    
    def add_document(self, document: RAGDocument):
        """Add a new document to the RAG system"""
        self.documents.append(document)
        
        if self.model:
            # Update embeddings
            new_embedding = self.model.encode([document.content])
            if self.embeddings is None:
                self.embeddings = new_embedding
            else:
                self.embeddings = np.vstack([self.embeddings, new_embedding])
        
        logging.info(f"✅ Added document: {document.title}")
    
    def update_document(self, doc_id: str, updated_content: str):
        """Update an existing document"""
        for i, doc in enumerate(self.documents):
            if doc.doc_id == doc_id:
                doc.content = updated_content
                doc.last_updated = datetime.utcnow().isoformat()
                
                if self.model and self.embeddings is not None:
                    # Update embedding
                    new_embedding = self.model.encode([updated_content])
                    self.embeddings[i] = new_embedding
                
                logging.info(f"✅ Updated document: {doc.title}")
                return True
        
        logging.warning(f"⚠️ Document not found: {doc_id}")
        return False

# Global RAG system instance
rag_system = RAGSystem()
