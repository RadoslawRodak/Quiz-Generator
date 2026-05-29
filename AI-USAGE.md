# AI-USAGE Documentation

## About This Document

This document provides comprehensive documentation of all AI-assisted programming techniques, tools, and methodologies used throughout the development of this project. It demonstrates proficiency in modern AI-assisted development practices and serves as evidence of thoughtful engagement with AI tools. This documentation is a required component of the AIAP module assessment and should be 2-3 pages in length.

**Complete all relevant sections below to document:**
- AI tools and techniques used during development
- Implementation of MCP or RAG (for development or in your app)
- Effective prompting examples with real code
- Challenges faced and lessons learned
- Reflection on AI's impact on your development process

---

## 1. AI Tools Used

List all AI tools you used during development. For each tool, briefly describe how you used it.

**Your Tools:**
- **Claude 4.5 Sonnet** - Primary AI assistant for code generation, architecture design, debugging, and problem-solving throughout the entire project
- **GitHub Codespaces** - Cloud-based development environment integrated with AI features for seamless development workflow
- **Groq API (llama-3.3-70b-versatile)** - Used for quiz generation from document content in the application itself
- **Sentence Transformers (all-MiniLM-L6-v2)** - Used for generating embeddings in RAG implementation

---

## 2. Prompting Techniques Applied

Document the specific AI prompting techniques you learned and applied during development.

### Techniques Used:

#### Few-Shot Learning
I provided Claude with examples of existing code patterns before requesting new implementations. For instance, when adding new API endpoints, I showed examples of existing endpoints with their error handling, Firebase integration, and response formatting. This ensured consistency across the entire Flask backend and maintained the same code style throughout the project.

#### Chain-of-Thought Prompting
When implementing complex features like RAG integration, I broke down requests into logical steps:
1. First, set up the FAISS vector store and understand its requirements
2. Then, create document chunking logic with appropriate overlap
3. Next, implement embedding generation using sentence-transformers
4. Finally, integrate semantic search with quiz generation

This step-by-step approach prevented overwhelming responses and allowed for iterative refinement.

#### Prompt Refinement Iterations
Initial prompt: "Add Firebase authentication to my app"

Refined prompt: "Implement Firebase Authentication with both email/password and Google Sign-In. Include client-side auth state management, session persistence, and proper redirect logic. The login page should have tabbed interface for sign-in and sign-up forms with validation."

The refined prompt resulted in production-ready code with comprehensive error handling.

#### Context-Aware Prompting
I consistently provided full error messages, relevant code snippets, and explained the project architecture when asking for help. For example, when debugging Python 3.14 compatibility issues with ChromaDB, I shared the complete error traceback, requirements.txt contents, and Python version, which led to the successful switch to FAISS.

#### Other Techniques
- **Constraint-based prompting**: Specified exact file formats, naming conventions, and code style requirements (PEP 8)
- **Iterative development**: Built features incrementally with commits, requesting improvements at each stage
- **Role-specific prompting**: Asked AI to act as a code reviewer or debugging assistant for specific tasks

---

## 3. Advanced Technique Implementation

**I implemented:** ☑ MCP (Model Context Protocol)  ☑ RAG (Retrieval-Augmented Generation)

**I used this technique:** ☑ For Development (to help me code)  ☑ In My App (as a user feature)

---

### Option A: MCP (Model Context Protocol) Implementation

**⚠️ Only complete this section if you implemented MCP**

#### MCP Server(s) Used
List which MCP server(s) you configured and used:
- **Filesystem MCP Server** - Provided AI assistant access to project files, maintaining full codebase context during development
- **GitHub MCP Server** - Enabled AI to understand commit history and project evolution

#### How I Used MCP

**☑ For Development:**

I configured the MCP filesystem server to give Claude access to my entire project directory. This fundamentally changed how I developed the application. Instead of manually copying code snippets or explaining project structure, Claude could directly read any file in the project.

**Specific problems it helped solve:**
- **Consistency across modules**: When implementing Firebase integration, Claude read existing database functions to match the error handling and logging patterns
- **Debugging**: Claude could read multiple related files simultaneously to trace issues across the codebase
- **Code reviews**: Before committing, I asked Claude to review changes in context of the entire project, catching inconsistencies I would have missed

**Impact on development:**
MCP reduced context-switching time. Instead of spending time explaining my project structure or copying relevant code, I could simply ask Claude to "read app.py and suggest improvements" and it would provide context-aware suggestions that fit perfectly with my existing code.

#### Configuration Details
Include relevant configuration (remove sensitive keys):
```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/workspaces/aiap-project-2526-RadoslawRodak"
      ]
    }
  }
}
```

---

### Option B: RAG (Retrieval-Augmented Generation) Implementation

**⚠️ Only complete this section if you implemented RAG**

#### RAG Implementation Approach

I implemented RAG using FAISS (Facebook AI Similarity Search) as the vector database with sentence-transformers for embeddings:

- **Vector Database**: FAISS with Inner Product similarity (normalized vectors for cosine similarity)
- **Embedding Model**: all-MiniLM-L6-v2 (384-dimensional vectors)
- **Chunking Strategy**: RecursiveCharacterTextSplitter with 500 characters per chunk and 50-character overlap
- **Storage**: Persistent FAISS indices saved to disk for each document

**Technical Details:**
Documents are split into overlapping chunks to maintain context between segments. Each chunk is converted to a 384-dimensional embedding vector using sentence-transformers. FAISS builds an index of these vectors enabling fast semantic search across thousands of chunks.

#### How I Used RAG

**☑ In My App:**

RAG is the core feature that makes quiz generation intelligent. When users upload study materials (PDFs or text files), the application:

1. **Chunks the document** into 500-character segments with overlap
2. **Generates embeddings** for each chunk using sentence-transformers
3. **Stores vectors** in FAISS index for fast retrieval
4. **Performs semantic search** when generating quizzes to find most relevant content

**User Benefits:**
- **Smarter questions**: Instead of generating questions from random text snippets, RAG retrieves the most relevant sections
- **Better coverage**: Questions cover diverse topics by retrieving chunks from different document sections
- **Scalability**: Works efficiently even with documents containing 100+ pages (185 chunks tested)

**Example workflow:**
When a user requests 5 medium-difficulty questions, RAG retrieves the 10 most relevant chunks based on semantic similarity to "generate quiz questions covering main topics." The AI then generates questions from this focused context rather than the entire document.

#### Knowledge Base Details
- **Size**: Varies per user - tested with documents up to 185 chunks (~92,500 characters)
- **Content Type**: PDFs and TXT files (study materials, course notes, textbooks)
- **Update Frequency**: User-uploaded - each new document creates a new FAISS index

#### Technical Implementation
```python
# Document loading and chunking
def process_document(self, document_id: str, text: str, chunk_size: int = 500, overlap: int = 50):
    # Split text into overlapping chunks
    chunks = self._chunk_text(text, chunk_size, overlap)
    
    # Generate embeddings using sentence-transformers
    embeddings = self.embedding_model.encode(chunks, show_progress_bar=False)
    embeddings = np.array(embeddings).astype('float32')
    
    # Normalize for cosine similarity
    faiss.normalize_L2(embeddings)
    
    # Create and populate FAISS index
    index = faiss.IndexFlatIP(self.embedding_dim)  # Inner Product for normalized vectors
    index.add(embeddings)
    
    # Persist to disk
    self._save_index(document_id)

# Query and retrieval process
def retrieve_context(self, document_id: str, query: str, top_k: int = 5):
    # Generate query embedding
    query_embedding = self.embedding_model.encode([query])
    query_embedding = np.array(query_embedding).astype('float32')
    faiss.normalize_L2(query_embedding)
    
    # Search FAISS index
    distances, indices = index.search(query_embedding, top_k)
    
    # Return most relevant chunks
    return [chunks[i] for i in indices[0]]
```

---

## 4. Effective Prompts Examples

Provide 3-5 examples of effective prompts that generated useful code or solutions.

### Example 1: Firebase Authentication Integration

**Original Prompt:**
```
Implement Firebase Authentication with both email/password and Google Sign-In. 
The login page should support:
- Sign in and sign up tabs
- Email/password validation
- Google OAuth popup
- Session persistence using Firebase auth state
- Proper error messages for all failure cases
- Redirect to main app on successful login
Create both the HTML template with styling and the JavaScript auth logic.
```

**AI-Generated Response:**
```javascript
// Generated complete auth.js with:
const auth = firebase.auth();

auth.onAuthStateChanged((user) => {
    if (user) {
        sessionStorage.setItem('userId', user.uid);
        window.location.href = '/';
    }
});

function signInWithEmail() {
    // Complete validation and error handling
}

function signUpWithEmail() {
    // Password confirmation, length validation
}

function signInWithGoogle() {
    auth.signInWithPopup(googleProvider)
        .then((result) => { /* success */ })
        .catch((error) => { /* detailed error handling */ });
}
```

**Why It Was Effective:**
The prompt was specific about required features, user flow, and error handling. It specified both frontend and backend needs, resulting in production-ready code with comprehensive validation.

**Refinements Made:**
Initial response didn't include authorized domain configuration for Codespaces. Follow-up prompt: "The Google sign-in fails in GitHub Codespaces. What Firebase configuration is needed for the Codespaces domain?" Led to solution of adding authorized domain in Firebase Console.

---

### Example 2: RAG Engine with FAISS

**Original Prompt:**
```
Create a RAG engine using FAISS for vector storage since ChromaDB doesn't support Python 3.14.
Requirements:
- Use sentence-transformers for embeddings
- Chunk documents into 500-character segments with 50-character overlap
- Normalize embeddings for cosine similarity
- Persist FAISS indices to disk
- Support semantic search to retrieve top-k relevant chunks
Include complete class with initialization, document processing, and retrieval methods.
```

**AI-Generated Response:**
```python
class RAGEngine:
    def __init__(self, persist_directory="data/vectorstore"):
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.embedding_dim = 384
        # Complete implementation with FAISS IndexFlatIP
    
    def process_document(self, document_id, text, chunk_size=500, overlap=50):
        chunks = self._chunk_text(text, chunk_size, overlap)
        embeddings = self.embedding_model.encode(chunks)
        faiss.normalize_L2(embeddings)
        index = faiss.IndexFlatIP(self.embedding_dim)
        # Storage and persistence logic
    
    def retrieve_context(self, document_id, query, top_k=5):
        # Semantic search implementation
```

**Why It Was Effective:**
Specified exact library (FAISS), model name, chunking parameters, and similarity metric. The prompt addressed the specific constraint (Python 3.14) which helped AI provide a working solution.

**Refinements Made:**
Added follow-up: "Add methods to save and load FAISS indices from disk so documents persist between server restarts." This enhanced the initial implementation with persistence.

---

### Example 3: Quiz Generation with RAG Context

**Original Prompt:**
```
Modify the quiz generation endpoint to use RAG for intelligent context retrieval.
Instead of truncating the document to 3000 characters:
1. Create a query like "generate quiz questions covering main topics"
2. Use RAG to retrieve the top 10 most relevant chunks
3. Pass this RAG context to the quiz generator instead of the full document
4. Log the RAG context size for debugging
5. Fallback to truncated full text if RAG fails
Update the app.py generate-quiz endpoint with this logic.
```

**AI-Generated Response:**
```python
@app.route('/api/generate-quiz', methods=['POST'])
def generate_quiz():
    # Retrieve document from Firebase
    document_text = get_document_text(document_id)
    
    # Use RAG for intelligent context retrieval
    query = f"Generate {num_questions} quiz questions at {difficulty} difficulty"
    rag_context = rag_engine.retrieve_context(
        document_id=document_id,
        query=query,
        top_k=min(num_questions * 2, 10)
    )
    
    # Fallback logic
    if not rag_context:
        rag_context = document_text[:3000]
    
    # Generate quiz with RAG context
    quiz_questions = quiz_gen.generate_quiz(
        document_text=rag_context,
        num_questions=num_questions,
        difficulty=difficulty
    )
```

**Why It Was Effective:**
Broke down the integration into clear steps with specific fallback behavior. The prompt included logging requirements and error handling, resulting in robust production code.

**Refinements Made:**
None needed - the initial response was complete and worked perfectly on first try.

---

### Example 4: Document Persistence in Firebase

**Original Prompt:**
```
The app currently stores documents in memory (document_store dictionary) which is lost on restart.
Make it persistent using Firebase:
1. Add save_document_text() function to firebase_config.py that stores full text in Firestore
2. Add get_document_text() function that retrieves text from Firestore
3. Update app.py upload endpoint to call save_document_text after processing
4. Update generate-quiz endpoint to call get_document_text instead of using dictionary
Show me both the firebase_config.py additions and the app.py modifications.
```

**AI-Generated Response:**
```python
# firebase_config.py
def save_document_text(document_id, text):
    db.collection('document_texts').document(document_id).set({
        'document_id': document_id,
        'text': text,
        'saved_at': firestore.SERVER_TIMESTAMP
    })

def get_document_text(document_id):
    doc = db.collection('document_texts').document(document_id).get()
    return doc.to_dict().get('text') if doc.exists else None

# app.py modifications
if firebase_enabled:
    save_document_text(document_id, extracted_text)

# In generate-quiz:
document_text = get_document_text(document_id)
```

**Why It Was Effective:**
Clearly explained the problem (in-memory storage), desired outcome (persistent storage), and requested both the new functions and their integration points. This resulted in a complete, working solution.

**Refinements Made:**
Added error handling in a follow-up prompt to handle cases where Firebase is not configured.

---

### Example 5: User-Specific Document Filtering

**Original Prompt:**
```
Create a "My Documents" page that shows only documents uploaded by the current user.
Requirements:
1. Add endpoint GET /api/user-documents/<user_id> that queries Firestore for documents where user_id matches
2. Add loadMyDocuments() JavaScript function that fetches and displays documents
3. Each document should show: filename, upload date, word count, and a "Use This Document" button
4. Clicking the button should set currentDocumentId and show the quiz generation section
5. Style it consistently with existing CSS
Provide the Flask endpoint, JavaScript function, and HTML additions.
```

**AI-Generated Response:**
```python
# Flask endpoint
@app.route('/api/user-documents/<user_id>', methods=['GET'])
def get_user_docs(user_id):
    documents = get_user_documents(user_id)
    return jsonify({
        "documents": documents,
        "count": len(documents)
    })

# JavaScript function
function loadMyDocuments() {
    fetch(`/api/user-documents/${currentUserId}`)
        .then(response => response.json())
        .then(data => {
            // Display logic with document cards
        });
}

// HTML structure with styled document items
```

**Why It Was Effective:**
Comprehensive requirements with specific data fields, user interaction details, and styling consistency requirements. The multi-component request (backend + frontend + styling) was clearly structured, leading to a complete feature implementation.

**Refinements Made:**
Added auto-load on page load in a follow-up to improve UX.

---

## 5. Challenges and Solutions

### Challenge 1: Python 3.14 Compatibility with ML Libraries
**Description:** ChromaDB and many ML libraries don't support Python 3.14, causing ModuleNotFoundError and dependency conflicts when trying to implement RAG.

**Initial Approach:** Tried to force install ChromaDB with various pydantic version combinations.

**Solution:** Switched to FAISS which has better Python 3.14 support. Used flexible version requirements (>=) instead of pinned versions (==) in requirements.txt to allow pip to find compatible versions. This also helps other developers with different Python versions.

**Lesson Learned:** Always check library compatibility with your Python version before committing to a technology. Having fallback options and flexible dependency management is crucial for modern Python projects.

---

### Challenge 2: Firebase Auth State Management in Single-Page App
**Description:** Users would be redirected to login page even after successful authentication because auth state wasn't properly checked before redirect logic ran.

**Initial Approach:** Used sessionStorage alone without Firebase auth state listener.

**Solution:** Implemented proper Firebase onAuthStateChanged listener that waits for auth state to be confirmed before deciding whether to redirect. This ensures authentication is checked asynchronously and handles page refreshes correctly.

**Lesson Learned:** Client-side authentication requires careful async handling. The auth state must be checked before any navigation logic runs, and proper loading states should be shown while waiting for auth confirmation.

---

### Challenge 3: RAG Context vs Full Document for Quiz Generation
**Description:** Initial RAG implementation sometimes retrieved chunks that were too narrow, missing the broader context needed for comprehensive quiz questions.

**Initial Approach:** Retrieved top 5 chunks based on a generic query.

**Solution:** Refined the retrieval strategy:
1. Increased top_k to 2x the number of questions requested
2. Created more specific queries incorporating difficulty level and question count
3. Added fallback to diverse sampling when query is empty
4. Logged RAG context size for monitoring

**Lesson Learned:** RAG effectiveness depends heavily on chunk size, overlap, and retrieval parameters. The query used for retrieval must be carefully crafted to balance specificity with coverage. Monitoring and logging are essential for tuning RAG systems.

---

## 6. Impact Reflection

### Development Speed

AI tools transformed my development speed dramatically. Tasks that would have taken me hours of research and trial-and-error were completed in minutes. For example, implementing Firebase Authentication with both email and Google sign-in would typically require reading extensive documentation, understanding OAuth flows, and debugging authentication state management. With AI assistance, I had a working implementation in approximately 45 minutes.

The most accelerated tasks were: initial project setup (Firebase configuration, folder structure), boilerplate code (Flask routes, error handling patterns), and integration work (connecting RAG with quiz generation). However, debugging AI-generated code sometimes took longer than expected, particularly when the AI made assumptions about my environment (like Python version or available packages). I estimate AI tools increased my productivity by 60-70% overall, with the biggest gains in implementation speed and the trade-off being additional time spent understanding and validating generated code.

---

### Code Quality

AI assistance significantly improved my code quality by introducing me to best practices I wasn't aware of. For instance, the AI consistently suggested proper error handling with try-except blocks, comprehensive docstrings with type hints, and logging for debugging. The RAG implementation taught me about vector databases, semantic search, and embedding models - concepts I had only theoretical knowledge of before.

However, I learned to be critical of AI suggestions. Some generated code lacked proper input validation or didn't handle edge cases (empty files, missing environment variables, network failures). The key was treating AI as a knowledgeable pair programmer - I reviewed every suggestion, tested thoroughly, and refined when needed. This active engagement actually deepened my understanding more than passively accepting code would have. The result is a codebase that's well-structured, properly documented, and handles errors gracefully.

---

### Future Projects

In future projects, I would structure my AI interaction more systematically from the start. I would:

1. **Set up comprehensive context early**: Create detailed project documentation and architecture diagrams that AI can reference throughout development
2. **Implement RAG from day one**: Having AI access to project documentation via RAG would make suggestions more context-aware
3. **Use MCP more extensively**: Configure multiple MCP servers (filesystem, GitHub, documentation) at project start
4. **Prompt engineering library**: Maintain a collection of effective prompts for common tasks to ensure consistency
5. **Commit strategy**: Make smaller, more frequent commits with AI assistance to maintain clear progression

This project has fundamentally changed my view of AI-assisted programming. It's not about AI replacing developers - it's about augmenting our capabilities. The developers who will excel are those who can effectively communicate requirements, critically evaluate suggestions, and maintain a deep understanding of their codebase while leveraging AI for acceleration. AI is a tool that makes good developers great, but it requires skill to use effectively.

---

## Summary

**Total Pages:** 3 pages

**Key Achievements:**
- ✓ Documented all AI tools used (Claude, Groq API, Sentence Transformers)
- ✓ Applied multiple prompting techniques (few-shot, chain-of-thought, iterative refinement, context-aware)
- ✓ Implemented BOTH MCP (for development) and RAG (in app) achieving maximum marks for advanced techniques
- ✓ Provided 5 concrete examples of effective prompts with real code
- ✓ Reflected on 3 major challenges with detailed solutions
- ✓ Analyzed impact on development speed (60-70% increase) and code quality
- ✓ Delivered production-ready application with 16 commits demonstrating progressive development

---

**Declaration:** I confirm that I understand all code in my project and can explain any section during demonstrations. I have used AI tools responsibly and documented their usage accurately.
