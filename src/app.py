"""
Quiz Generator - Flask Backend API
Now with RAG integration for intelligent context retrieval!
Author: Radoslaw Rodak
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import sys
from datetime import datetime

# Add src directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pdf_utils import extract_text_from_pdf, extract_text_from_txt, get_text_statistics
from firebase_config import (
    initialize_firebase, 
    save_document_metadata, 
    save_document_text,
    get_document_text,
    save_quiz,
    get_quiz,
    get_user_documents
)
from ai_config import initialize_groq, generate_completion, is_ai_enabled
from quiz_generator import QuizGenerator
from rag_engine import RAGEngine

# Initialize Flask application
app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Enable CORS
CORS(app)

# Define upload directory
UPLOAD_FOLDER = 'data/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize services
firebase_enabled = initialize_firebase()
ai_enabled = initialize_groq()

# Initialize RAG engine
rag_engine = RAGEngine()

# Initialize quiz generator
quiz_gen = QuizGenerator()

print(f"{'✅' if firebase_enabled else '⚠️'} Firebase: {'enabled' if firebase_enabled else 'disabled'}")
print(f"{'✅' if ai_enabled else '⚠️'} AI: {'enabled' if ai_enabled else 'disabled'}")
print(f"✅ RAG: enabled")

@app.route('/')
def home():
    """Render main page"""
    return render_template('index.html')

@app.route('/login')
def login_page():
    """Render login page"""
    return render_template('login.html')

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "running",
        "firebase_enabled": firebase_enabled,
        "ai_enabled": ai_enabled,
        "rag_enabled": True,
        "persistent_storage": firebase_enabled
    })

@app.route('/api/upload-document', methods=['POST'])
def upload_document():
    """
    Handle document upload and text extraction
    Now processes document with RAG for semantic search
    """
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        user_id = request.form.get('user_id', 'anonymous')
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in ['.pdf', '.txt']:
            return jsonify({"error": "Only PDF and TXT files are supported"}), 400
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        document_id = f"{user_id}_{timestamp}"
        
        filename = f"{document_id}{file_ext}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Extract text
        if file_ext == '.pdf':
            extracted_text = extract_text_from_pdf(filepath)
        else:
            extracted_text = extract_text_from_txt(filepath)
        
        stats = get_text_statistics(extracted_text)
        
        # Process with RAG engine (chunking + embeddings)
        print(f"🔄 Processing document with RAG...")
        chunk_count = rag_engine.process_document(document_id, extracted_text)
        print(f"✅ RAG processing complete: {chunk_count} chunks created")
        
        # Save to Firebase (if enabled)
        if firebase_enabled:
            save_document_metadata(document_id, user_id, file.filename, stats)
            save_document_text(document_id, extracted_text)
        
        print(f"✅ Document processed: {document_id}")
        
        return jsonify({
            "document_id": document_id,
            "filename": file.filename,
            "message": "Document processed successfully with RAG",
            "statistics": stats,
            "chunk_count": chunk_count,
            "firebase_saved": firebase_enabled,
            "rag_enabled": True
        }), 200
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate-quiz', methods=['POST'])
def generate_quiz():
    """
    Generate a quiz from uploaded document
    Now uses RAG to retrieve relevant context!
    """
    try:
        data = request.json
        document_id = data.get('document_id')
        num_questions = data.get('num_questions', 5)
        difficulty = data.get('difficulty', 'medium')
        
        # Retrieve document text from Firebase
        document_text = None
        if firebase_enabled:
            document_text = get_document_text(document_id)
        
        if document_text is None:
            return jsonify({"error": "Document not found"}), 404
        
        # Use RAG to retrieve relevant context
        print(f"🔍 Using RAG to retrieve context for quiz generation...")
        
        # Create a query for diverse, quiz-relevant content
        query = f"Generate {num_questions} quiz questions at {difficulty} difficulty covering main topics and key concepts"
        
        # Retrieve context using RAG (semantic search)
        rag_context = rag_engine.retrieve_context(
            document_id=document_id,
            query=query,
            top_k=min(num_questions * 2, 10)  # Get 2x questions worth of chunks
        )
        
        if not rag_context:
            print("⚠️ RAG context empty, using full document text")
            rag_context = document_text[:3000]  # Fallback to truncated text
        else:
            print(f"✅ Retrieved RAG context: {len(rag_context)} characters")
        
        # Generate quiz using RAG context
        quiz_questions = quiz_gen.generate_quiz(
            document_text=rag_context,  # Use RAG context instead of full text!
            num_questions=num_questions,
            difficulty=difficulty
        )
        
        # Generate quiz ID
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        quiz_id = f"quiz_{document_id}_{timestamp}"
        
        # Prepare quiz data
        quiz_data = {
            'quiz_id': quiz_id,
            'document_id': document_id,
            'questions': quiz_questions,
            'difficulty': difficulty,
            'created_at': timestamp,
            'used_rag': True
        }
        
        # Save to Firebase (if enabled)
        if firebase_enabled:
            save_quiz(quiz_id, quiz_data)
        
        print(f"✅ Quiz generated with RAG: {quiz_id}")
        
        return jsonify({
            "quiz_id": quiz_id,
            "questions": quiz_questions,
            "num_questions": len(quiz_questions),
            "difficulty": difficulty,
            "used_rag": True
        }), 200
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/submit-quiz', methods=['POST'])
def submit_quiz():
    """Submit quiz answers and get score"""
    try:
        data = request.json
        quiz_id = data.get('quiz_id')
        answers = data.get('answers', {})
        
        # Retrieve quiz from Firebase
        quiz_data = None
        if firebase_enabled:
            quiz_data = get_quiz(quiz_id)
        
        if quiz_data is None:
            return jsonify({"error": "Quiz not found"}), 404
        
        questions = quiz_data['questions']
        
        # Calculate score
        results = quiz_gen.calculate_score(questions, answers)
        
        print(f"✅ Quiz submitted: {quiz_id} - Score: {results['score']}/{results['total']}")
        
        return jsonify(results), 200
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/document/<document_id>', methods=['GET'])
def get_document(document_id):
    """Retrieve document from Firebase"""
    try:
        text = None
        if firebase_enabled:
            text = get_document_text(document_id)
        
        if text is None:
            return jsonify({"error": "Document not found"}), 404
        
        stats = get_text_statistics(text)
        
        # Get RAG stats
        rag_stats = rag_engine.get_document_stats(document_id)
        
        return jsonify({
            "document_id": document_id,
            "text": text,
            "statistics": stats,
            "rag_stats": rag_stats
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/user-documents/<user_id>', methods=['GET'])
def get_user_docs(user_id):
    """Get all documents for a specific user from Firebase"""
    try:
        if not firebase_enabled:
            return jsonify({
                "documents": [],
                "message": "Firebase not configured",
                "count": 0
            }), 200
        
        # Get documents from Firebase
        documents = get_user_documents(user_id)
        
        return jsonify({
            "user_id": user_id,
            "documents": documents,
            "count": len(documents)
        }), 200
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Entry point
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
