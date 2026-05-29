"""
Firebase Configuration Module
Initializes Firebase Admin SDK and provides database access
"""

import firebase_admin
from firebase_admin import credentials, firestore, auth
import os
from dotenv import load_dotenv
import json

# Load environment variables from .env file
load_dotenv()

# Global variable to track if Firebase is initialized
_firebase_initialized = False
# Global Firestore client
_db = None


def initialize_firebase():
    """
    Initialize Firebase Admin SDK with credentials from environment variables
    This should be called once at application startup
    
    Returns:
        bool: True if initialization successful, False otherwise
    """
    global _firebase_initialized, _db
    
    # Check if already initialized
    if _firebase_initialized:
        print("ℹ️ Firebase already initialized")
        return True
    
    try:
        # Get Firebase configuration from environment variables
        project_id = os.getenv('FIREBASE_PROJECT_ID')
        private_key_id = os.getenv('FIREBASE_PRIVATE_KEY_ID')
        private_key = os.getenv('FIREBASE_PRIVATE_KEY')
        client_email = os.getenv('FIREBASE_CLIENT_EMAIL')
        client_id = os.getenv('FIREBASE_CLIENT_ID')
        
        # Validate that all required credentials are present
        if not all([project_id, private_key_id, private_key, client_email, client_id]):
            print("⚠️ Firebase credentials not found in environment variables")
            print("ℹ️ Running in development mode without Firebase")
            return False
        
        # Replace escaped newlines in private key
        private_key = private_key.replace('\\n', '\n')
        
        # Create credentials dictionary
        cred_dict = {
            "type": "service_account",
            "project_id": project_id,
            "private_key_id": private_key_id,
            "private_key": private_key,
            "client_email": client_email,
            "client_id": client_id,
            "auth_uri": os.getenv('FIREBASE_AUTH_URI', 'https://accounts.google.com/o/oauth2/auth'),
            "token_uri": os.getenv('FIREBASE_TOKEN_URI', 'https://oauth2.googleapis.com/token'),
            "auth_provider_x509_cert_url": os.getenv('FIREBASE_AUTH_PROVIDER_X509_CERT_URL', 
                                                      'https://www.googleapis.com/oauth2/v1/certs'),
            "client_x509_cert_url": os.getenv('FIREBASE_CLIENT_X509_CERT_URL')
        }
        
        # Initialize Firebase Admin SDK
        cred = credentials.Certificate(cred_dict)
        firebase_admin.initialize_app(cred)
        
        # Initialize Firestore database client
        _db = firestore.client()
        
        # Mark as initialized
        _firebase_initialized = True
        
        print(f"✅ Firebase initialized successfully for project: {project_id}")
        return True
        
    except Exception as e:
        print(f"❌ Error initializing Firebase: {str(e)}")
        print("ℹ️ Running in development mode without Firebase")
        return False


def get_db():
    """
    Get Firestore database client
    
    Returns:
        firestore.Client: Firestore client instance or None if not initialized
    """
    global _db
    
    if not _firebase_initialized:
        print("⚠️ Firebase not initialized. Call initialize_firebase() first")
        return None
    
    return _db


def save_document_metadata(document_id, user_id, filename, text_stats):
    """
    Save document metadata to Firestore
    
    Args:
        document_id (str): Unique document identifier
        user_id (str): User who uploaded the document
        filename (str): Original filename
        text_stats (dict): Statistics about extracted text
        
    Returns:
        bool: True if saved successfully, False otherwise
    """
    try:
        db = get_db()
        
        if db is None:
            print("ℹ️ Skipping Firestore save (Firebase not configured)")
            return False
        
        # Create document data
        doc_data = {
            'document_id': document_id,
            'user_id': user_id,
            'filename': filename,
            'uploaded_at': firestore.SERVER_TIMESTAMP,
            'word_count': text_stats.get('word_count', 0),
            'character_count': text_stats.get('character_count', 0),
            'line_count': text_stats.get('line_count', 0),
            'status': 'processed'
        }
        
        # Save to Firestore
        db.collection('documents').document(document_id).set(doc_data)
        
        print(f"✅ Document metadata saved to Firestore: {document_id}")
        return True
        
    except Exception as e:
        print(f"❌ Error saving to Firestore: {str(e)}")
        return False


def save_document_text(document_id, text):
    """
    Save full document text to Firestore
    Stored separately from metadata for efficiency
    
    Args:
        document_id (str): Unique document identifier
        text (str): Extracted document text
        
    Returns:
        bool: True if saved successfully, False otherwise
    """
    try:
        db = get_db()
        
        if db is None:
            print("ℹ️ Skipping text save (Firebase not configured)")
            return False
        
        # Save text to document_texts collection
        db.collection('document_texts').document(document_id).set({
            'document_id': document_id,
            'text': text,
            'saved_at': firestore.SERVER_TIMESTAMP
        })
        
        print(f"✅ Document text saved to Firestore: {document_id}")
        return True
        
    except Exception as e:
        print(f"❌ Error saving document text: {str(e)}")
        return False


def get_document_text(document_id):
    """
    Retrieve document text from Firestore
    
    Args:
        document_id (str): Unique document identifier
        
    Returns:
        str: Document text or None if not found
    """
    try:
        db = get_db()
        
        if db is None:
            print("ℹ️ Firebase not configured")
            return None
        
        # Retrieve from Firestore
        doc = db.collection('document_texts').document(document_id).get()
        
        if not doc.exists:
            print(f"⚠️ Document text not found: {document_id}")
            return None
        
        text = doc.to_dict().get('text')
        print(f"✅ Document text retrieved: {document_id}")
        return text
        
    except Exception as e:
        print(f"❌ Error retrieving document text: {str(e)}")
        return None


def save_quiz(quiz_id, quiz_data):
    """
    Save quiz to Firestore
    
    Args:
        quiz_id (str): Unique quiz identifier
        quiz_data (dict): Quiz data including questions, difficulty, etc.
        
    Returns:
        bool: True if saved successfully, False otherwise
    """
    try:
        db = get_db()
        
        if db is None:
            print("ℹ️ Skipping quiz save (Firebase not configured)")
            return False
        
        # Save to Firestore
        db.collection('quizzes').document(quiz_id).set(quiz_data)
        
        print(f"✅ Quiz saved to Firestore: {quiz_id}")
        return True
        
    except Exception as e:
        print(f"❌ Error saving quiz: {str(e)}")
        return False


def get_quiz(quiz_id):
    """
    Retrieve quiz from Firestore
    
    Args:
        quiz_id (str): Unique quiz identifier
        
    Returns:
        dict: Quiz data or None if not found
    """
    try:
        db = get_db()
        
        if db is None:
            print("ℹ️ Firebase not configured")
            return None
        
        # Retrieve from Firestore
        doc = db.collection('quizzes').document(quiz_id).get()
        
        if not doc.exists:
            print(f"⚠️ Quiz not found: {quiz_id}")
            return None
        
        quiz_data = doc.to_dict()
        print(f"✅ Quiz retrieved: {quiz_id}")
        return quiz_data
        
    except Exception as e:
        print(f"❌ Error retrieving quiz: {str(e)}")
        return None


def get_user_documents(user_id, limit=10):
    """
    Retrieve all documents uploaded by a specific user
    
    Args:
        user_id (str): User identifier
        limit (int): Maximum number of documents to retrieve
        
    Returns:
        list: List of document dictionaries or empty list if error
    """
    try:
        db = get_db()
        
        if db is None:
            return []
        
        # Query Firestore for user's documents
        docs_ref = db.collection('documents').where('user_id', '==', user_id).limit(limit)
        docs = docs_ref.stream()
        
        # Convert to list
        documents = []
        for doc in docs:
            doc_dict = doc.to_dict()
            documents.append(doc_dict)
        
        print(f"✅ Retrieved {len(documents)} documents for user: {user_id}")
        return documents
        
    except Exception as e:
        print(f"❌ Error retrieving documents: {str(e)}")
        return []
