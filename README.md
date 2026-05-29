# AIAP Final Project

**Title:** Quiz Generator - AI-Powered Quiz Generation from Documents  
**Name:** Radoslaw Rodak  
**Student ID:** G00417413 
**Link to Screencast:** https://atlantictu-my.sharepoint.com/:v:/g/personal/g00417413_atu_ie/IQC1ghg0uEVHRaAv9TmyzFxqAUT-c8kocM3OLgwd7P9Q3Ms?e=xZHwfq&nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJTdHJlYW1XZWJBcHAiLCJyZWZlcnJhbFZpZXciOiJTaGFyZURpYWxvZy1MaW5rIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXcifX0%3D

---

## 📚 Documentation

* [AI-USAGE.md](AI-USAGE.md) - Detailed documentation of AI-assisted programming techniques used in this project

---

## Application Function

**Quiz Generator** is an intelligent web application that generates customized quizzes from uploaded documents using AI and RAG (Retrieval-Augmented Generation) technology.

### Key Features:
- **Document Upload**: Users can upload PDF or TXT study materials
- **RAG-Powered Analysis**: Documents are chunked and embedded using FAISS vector store for semantic search
- **AI Quiz Generation**: Groq API (llama-3.3-70b-versatile) generates contextually relevant questions
- **Multiple Difficulty Levels**: Easy, Medium, and Hard quiz options
- **User Authentication**: Firebase Auth with email/password and Google Sign-In
- **Document Management**: View and reuse previously uploaded documents
- **Instant Feedback**: Automatic scoring with detailed explanations
- **Persistent Storage**: All data saved to Firebase Firestore



## Running the Application

### Prerequisites

- **Python 3.10+** (tested with Python 3.14)
- **Git**
- **Groq API Key** (free at https://console.groq.com)
- **Firebase Project** with Firestore and Authentication enabled

---

### Backend Setup (Python - REQUIRED)

#### 1. Clone the Repository
```bash
git clone [your-repo-url]
cd aiap-project-2526-RadoslawRodak
```

#### 2. Create Virtual Environment (Optional but recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- Firebase Admin SDK (database & auth)
- Groq (AI API)
- FAISS (vector database)
- Sentence Transformers (embeddings)
- PyPDF (PDF processing)

#### 4. Set Up Environment Variables

Create a `.env` file in the project root:
```bash
cp .env.example .env
```

Edit `.env` and add your credentials:
```env
# Groq API Key (get from https://console.groq.com)
GROQ_API_KEY=your_groq_api_key_here

# Firebase Admin SDK (get from Firebase Console > Project Settings > Service Accounts)
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY_ID=your-private-key-id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nYour-key-here\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=firebase-adminsdk-xxxxx@your-project.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=your-client-id
```

**Getting Firebase Credentials:**
1. Go to Firebase Console: https://console.firebase.google.com
2. Select your project
3. Settings (gear icon) → Project Settings
4. Service Accounts tab → Generate New Private Key
5. Copy values from the downloaded JSON into your `.env` file

**Getting Groq API Key:**
1. Sign up at https://console.groq.com
2. Navigate to API Keys
3. Create new API key
4. Copy to your `.env` file

#### 5. Configure Firebase Web Config

Edit `static/js/firebase-config.js` and add your Firebase web configuration:
```javascript
const firebaseConfig = {
  apiKey: "YOUR_API_KEY",
  authDomain: "your-project.firebaseapp.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789",
  appId: "1:123456:web:abc123"
};
```

**Getting Firebase Web Config:**
1. Firebase Console → Project Settings
2. Scroll to "Your apps"
3. Click web icon (`</>`) or select existing web app
4. Copy the configuration object

#### 6. Enable Firebase Services

**Authentication:**
1. Firebase Console → Authentication
2. Get started → Sign-in method
3. Enable "Email/Password"
4. Enable "Google"

**Firestore Database:**
1. Firebase Console → Firestore Database
2. Create database
3. Start in test mode (for development)
4. Choose a location

**Authorized Domains (for Codespaces/Production):**
1. Authentication → Settings → Authorized domains
2. Add your Codespaces domain or production domain

#### 7. Run the Application
```bash
python src/app.py
```

The application will start on `http://localhost:5000` (or your Codespaces forwarded port).

You should see:
```
✅ Firebase initialized successfully
✅ Groq AI initialized successfully  
✅ RAG Engine initialized with FAISS
 * Running on http://0.0.0.0:5000
```

#### 8. Access the Application

- **Local:** http://localhost:5000
- **Codespaces:** Use the forwarded port URL (e.g., `https://xxx-5000.app.github.dev`)

---




### Advanced Features Implemented:

1. **Dual Advanced Techniques:**
   - **RAG Implementation (In App):** Full FAISS-based semantic search with 185+ chunk processing capability
   - **MCP Usage (For Development):** Filesystem MCP server for context-aware AI assistance

2. **Smart Document Chunking:**
   - 500-character chunks with 50-character overlap
   - Semantic search retrieves only relevant content
   - Embedding model: all-MiniLM-L6-v2 (384 dimensions)

3. **Dual Authentication Methods:**
   - Email/Password authentication
   - Google OAuth Sign-In
   - Session persistence
   - Proper auth state management

4. **Document Management System:**
   - View all previously uploaded documents
   - Reuse documents without re-uploading
   - User-specific document filtering
   - Persistent storage in Firestore

5. **Professional Error Handling:**
   - Comprehensive try-except blocks
   - User-friendly error messages
   - Fallback mechanisms (AI fallback quiz, RAG fallback to full text)
   - Logging for debugging

6. **Scalable Architecture:**
   - FAISS indices persist to disk
   - Firebase Firestore for document/quiz storage
   - Handles large documents (tested with 185 chunks)
   - Efficient vector similarity search

---

## Application Architecture

### System Overview
```
┌─────────────────────────────────────────────────────────────┐
│                      CLIENT (Browser)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Login Page   │  │ Main App     │  │ Firebase SDK │     │
│  │ (HTML/JS)    │  │ (HTML/JS)    │  │ (Auth)       │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└────────────┬────────────────┬──────────────┬──────────────┘
             │                │              │
             ▼                ▼              ▼
┌─────────────────────────────────────────────────────────────┐
│                    FLASK BACKEND (Python)                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                    app.py (Main API)                  │  │
│  │  • /api/upload-document  • /api/generate-quiz        │  │
│  │  • /api/submit-quiz      • /api/user-documents       │  │
│  └──────────────────────────────────────────────────────┘  │
│             │             │             │                   │
│   ┌─────────▼──────┐ ┌───▼────┐ ┌─────▼────────┐         │
│   │  RAG Engine    │ │ Quiz   │ │  Firebase    │         │
│   │  (FAISS)       │ │ Gen    │ │  Config      │         │
│   │                │ │ (Groq) │ │              │         │
│   │ • Chunking     │ │        │ │ • Firestore  │         │
│   │ • Embeddings   │ │        │ │ • Auth       │         │
│   │ • Retrieval    │ │        │ │              │         │
│   └────────────────┘ └────────┘ └──────────────┘         │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  External Services   │
                    │  • Firebase          │
                    │  • Groq API          │
                    └──────────────────────┘
```

### Application Structure
```
aiap-project-2526-RadoslawRodak/
├── src/                          # Backend Python code
│   ├── app.py                    # Main Flask application & API routes
│   ├── rag_engine.py             # RAG implementation (FAISS + embeddings)
│   ├── quiz_generator.py         # AI quiz generation logic
│   ├── firebase_config.py        # Firebase Admin SDK integration
│   ├── ai_config.py              # Groq API configuration
│   └── pdf_utils.py              # PDF/TXT text extraction
├── templates/                    # HTML templates
│   ├── index.html                # Main application interface
│   └── login.html                # Authentication page
├── static/                       # Frontend assets
│   ├── css/style.css             # Application styling
│   └── js/
│       ├── main.js               # Main app logic
│       ├── auth.js               # Authentication handling
│       └── firebase-config.js    # Firebase web SDK config
├── data/                         # Application data
│   ├── uploads/                  # Uploaded PDF/TXT files
│   └── vectorstore/              # FAISS indices (persisted)
├── .github/workflows/            # CI/CD
│   └── ci.yml                    # GitHub Actions pipeline
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
├── AI-USAGE.md                   # AI techniques documentation
└── README.md                     # This file
```

### Pages and Their Purpose

#### 1. Login Page (`/login`)
**Purpose:** User authentication  
**Methods:**
- `signInWithEmail()` - Email/password authentication
- `signUpWithEmail()` - New user registration  
- `signInWithGoogle()` - Google OAuth authentication
- `getErrorMessage()` - User-friendly error messages

**Flow:** User signs in → Firebase Auth validates → Redirect to main app

#### 2. Main Application (`/`)
**Purpose:** Quiz generation workflow  
**Sections:**
- **My Documents:** Display user's uploaded documents
- **Upload Section:** New document upload
- **Quiz Generation:** Configure and generate quiz
- **Quiz Taking:** Answer questions
- **Results:** View score and feedback

**Methods:**
- `loadMyDocuments()` - Fetch user documents from Firebase
- `uploadFile()` - Upload and process document
- `generateQuiz()` - Request quiz generation
- `displayQuiz()` - Render quiz questions
- `submitQuiz()` - Submit answers for scoring
- `displayResults()` - Show results with feedback
- `signOut()` - Firebase sign out

### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Serve main application |
| `/login` | GET | Serve login page |
| `/api/health` | GET | Health check |
| `/api/upload-document` | POST | Upload & process document with RAG |
| `/api/generate-quiz` | POST | Generate quiz using RAG context |
| `/api/submit-quiz` | POST | Score quiz and return feedback |
| `/api/user-documents/<user_id>` | GET | Get user's documents |
| `/api/document/<document_id>` | GET | Get specific document |

### Data Storage Structures

#### Firebase Firestore Collections:

**1. `documents` Collection:**
```javascript
{
  document_id: "user123_20241202_115159",
  user_id: "user123",
  filename: "study_guide.pdf",
  uploaded_at: Timestamp,
  word_count: 5420,
  character_count: 32140,
  line_count: 856,
  status: "processed"
}
```

**2. `document_texts` Collection:**
```javascript
{
  document_id: "user123_20241202_115159",
  text: "Full extracted text content...",
  saved_at: Timestamp
}
```

**3. `quizzes` Collection:**
```javascript
{
  quiz_id: "quiz_user123_20241202_115247",
  document_id: "user123_20241202_115159",
  questions: [ /* array of question objects */ ],
  difficulty: "medium",
  created_at: "20241202_115247",
  used_rag: true
}
```

#### FAISS Vector Store:
```
data/vectorstore/
├── {document_id}.index      # FAISS index (binary)
└── {document_id}.pkl        # Metadata (chunks, count)
```

Each document has:
- **Chunks:** Text segments (500 chars, 50 overlap)
- **Embeddings:** 384-dim vectors (all-MiniLM-L6-v2)
- **Index:** FAISS Inner Product index for cosine similarity

---

## Roadblocks and Unfinished Functionality

### Challenges Faced

#### 1. Python 3.14 Compatibility
**Issue:** ChromaDB and many ML libraries don't support Python 3.14, causing dependency conflicts.

**Solution:** Switched to FAISS which has better compatibility. Updated requirements.txt to use flexible version constraints (`>=`) instead of pinned versions.

**Lesson:** Always check library compatibility before committing to a technology stack. Having fallback options is crucial.

#### 2. GitHub Actions Disk Space
**Issue:** CI/CD pipeline failed with "No space left on device" due to massive ML library installations (PyTorch, CUDA libs).

**Solution:** Modified GitHub Actions workflow to only install lightweight dependencies needed for syntax checking, skipping heavy ML libraries in CI.

**Lesson:** CI/CD doesn't need full production environment - optimize for what you're actually testing.

#### 3. Firebase Authentication State Management
**Issue:** Users redirected to login even after successful authentication due to async auth state checking.

**Solution:** Implemented proper `onAuthStateChanged` listener that waits for auth confirmation before navigation logic.

**Lesson:** Client-side auth requires careful async handling and proper loading states.

#### 4. RAG Context Optimization
**Issue:** Initial RAG implementation sometimes retrieved too narrow context, missing broader document themes.

**Solution:** 
- Increased top_k to 2x requested questions
- Added diverse sampling fallback when no query provided
- Tuned chunk size and overlap parameters
- Implemented logging for RAG context monitoring

**Lesson:** RAG effectiveness depends heavily on chunking strategy and retrieval parameters. Requires tuning and monitoring.

### What Would I Do Differently?

1. **Start with Python Version Check:** Verify all libraries support the Python version before beginning implementation
2. **Implement Testing Earlier:** Add unit tests for core functionality from the start
3. **Better Progress Tracking:** More granular commits showing each small step
4. **Earlier MCP Setup:** Configure MCP filesystem server at project start for consistent AI assistance
5. **Incremental RAG Development:** Build RAG in smaller stages (chunking → embeddings → retrieval → integration)

### Unfinished Features

All core requirements are complete. Potential future enhancements:

- **Quiz History Dashboard:** Visual analytics of past quiz performance
- **Question Type Variety:** True/False, fill-in-the-blank, short answer
- **Collaborative Features:** Share quizzes with other users
- **Mobile Optimization:** Responsive design improvements
- **Batch Upload:** Upload multiple documents at once
- **Export Functionality:** Download quiz results as PDF

---

## MCP for Development

This project utilized **Model Context Protocol (MCP)** during development to enhance AI-assisted coding:

- **MCP Server:** Filesystem server providing project file access
- **Usage:** Claude AI assistant had direct access to codebase via MCP
- **Benefits:** Context-aware suggestions, consistent code patterns, faster debugging
- **Documentation:** See [AI-USAGE.md](AI-USAGE.md) Section 3 for detailed MCP implementation

---

## Resources

### Documentation
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Firebase Admin SDK (Python)](https://firebase.google.com/docs/admin/setup)
- [Groq API Documentation](https://console.groq.com/docs)
- [FAISS Documentation](https://github.com/facebookresearch/faiss/wiki)
- [Sentence Transformers](https://www.sbert.net/)

### Libraries & Tools
- [GitHub Codespaces](https://github.com/features/codespaces) - Development environment
- [Claude AI](https://claude.ai) - AI-assisted development with MCP
- [PyPDF](https://pypdf.readthedocs.io/) - PDF text extraction

### Tutorials Referenced
- Firebase Authentication Setup: [Firebase Auth Guide](https://firebase.google.com/docs/auth/web/start)
- FAISS Vector Search: [FAISS Getting Started](https://github.com/facebookresearch/faiss/wiki/Getting-started)
- RAG Implementation Patterns: Various AI/ML blog posts and documentation

---


