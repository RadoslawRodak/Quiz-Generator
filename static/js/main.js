/**
 * Quiz Generator - Frontend JavaScript  
 * Now with My Documents feature!
 */

// Firebase auth instance
let auth = null;

// Global state variables
let currentDocumentId = null;
let currentQuizId = null;
let currentQuiz = null;
let currentUserId = null;

// Initialize Firebase and check authentication on page load
window.addEventListener('DOMContentLoaded', () => {
    loadFirebaseAndAuth();
});

/**
 * Load Firebase SDK and initialize auth
 */
function loadFirebaseAndAuth() {
    if (typeof firebase === 'undefined') {
        setTimeout(loadFirebaseAndAuth, 100);
        return;
    }
    
    auth = firebase.auth();
    
    auth.onAuthStateChanged((user) => {
        if (!user) {
            window.location.href = '/login';
            return;
        }
        
        currentUserId = user.uid;
        const userEmail = user.email;
        const userName = user.displayName || user.email.split('@')[0];
        
        console.log('Logged in as:', userEmail);
        displayUserInfo(userName, userEmail);
        
        // Auto-load documents on page load
        loadMyDocuments();
    });
}

/**
 * Display user info in header
 */
function displayUserInfo(name, email) {
    const header = document.querySelector('h1');
    const userInfo = document.createElement('div');
    userInfo.style.textAlign = 'center';
    userInfo.style.marginBottom = '20px';
    userInfo.style.fontSize = '14px';
    userInfo.style.color = '#666';
    userInfo.innerHTML = `
        Logged in as: <strong>${name || email}</strong>
        <button onclick="signOut()" style="margin-left: 15px; padding: 5px 15px; font-size: 12px;">Sign Out</button>
    `;
    header.after(userInfo);
}

/**
 * Sign out function
 */
function signOut() {
    if (!auth) {
        console.error('Auth not initialized');
        return;
    }
    
    auth.signOut()
        .then(() => {
            console.log('Signed out successfully');
            sessionStorage.clear();
            window.location.href = '/login';
        })
        .catch((error) => {
            console.error('Sign out error:', error);
            alert('Failed to sign out: ' + error.message);
        });
}

/**
 * Load user's documents from Firebase
 */
function loadMyDocuments() {
    const container = document.getElementById('documentsList');
    container.innerHTML = '<p style="text-align: center;">Loading documents...</p>';
    
    fetch(`/api/user-documents/${currentUserId}`)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                container.innerHTML = `<p class="error">${data.error}</p>`;
                return;
            }
            
            if (data.count === 0) {
                container.innerHTML = '<p class="no-documents">📄 No documents yet. Upload your first document below!</p>';
                return;
            }
            
            // Display documents
            container.innerHTML = '';
            data.documents.forEach(doc => {
                const docItem = createDocumentItem(doc);
                container.appendChild(docItem);
            });
        })
        .catch(error => {
            console.error('Error loading documents:', error);
            container.innerHTML = '<p class="error">Failed to load documents</p>';
        });
}

/**
 * Create a document list item
 */
function createDocumentItem(doc) {
    const item = document.createElement('div');
    item.className = 'document-item';
    
    // Format date
    const uploadDate = doc.uploaded_at ? new Date(doc.uploaded_at._seconds * 1000).toLocaleDateString() : 'Unknown';
    
    item.innerHTML = `
        <div class="document-info">
            <h3>📄 ${doc.filename}</h3>
            <p>Uploaded: ${uploadDate} | Words: ${doc.word_count} | Characters: ${doc.character_count}</p>
        </div>
        <div class="document-actions">
            <button onclick="selectDocument('${doc.document_id}', '${doc.filename}')">Use This Document</button>
        </div>
    `;
    
    return item;
}

/**
 * Select a document to generate quiz from
 */
function selectDocument(documentId, filename) {
    currentDocumentId = documentId;
    
    // Show success message
    const uploadStatus = document.getElementById('uploadStatus');
    uploadStatus.innerHTML = `<strong>✅ Selected document:</strong> ${filename}`;
    uploadStatus.style.display = 'block';
    uploadStatus.className = 'success';
    
    // Show quiz generation section
    document.getElementById('quizGenSection').style.display = 'block';
    
    // Scroll to quiz generation
    document.getElementById('quizGenSection').scrollIntoView({ behavior: 'smooth' });
}

/**
 * Upload file to backend
 */
function uploadFile() {
    const fileInput = document.getElementById('fileInput');
    const statusDiv = document.getElementById('uploadStatus');
    
    if (fileInput.files.length === 0) {
        statusDiv.textContent = 'Please select a file';
        return;
    }
    
    const file = fileInput.files[0];
    const formData = new FormData();
    formData.append('file', file);
    formData.append('user_id', currentUserId);
    
    statusDiv.textContent = 'Uploading and processing...';
    
    fetch('/api/upload-document', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            statusDiv.textContent = 'Error: ' + data.error;
        } else {
            currentDocumentId = data.document_id;
            
            const stats = data.statistics;
            statusDiv.innerHTML = `
                <strong>✅ Success!</strong><br>
                File: ${data.filename}<br>
                Words: ${stats.word_count} | Characters: ${stats.character_count}
            `;
            
            // Reload documents list
            loadMyDocuments();
            
            document.getElementById('quizGenSection').style.display = 'block';
        }
    })
    .catch(error => {
        statusDiv.textContent = 'Upload failed: ' + error;
        console.error('Error:', error);
    });
}

/**
 * Generate quiz from uploaded document
 */
function generateQuiz() {
    const numQuestions = document.getElementById('numQuestions').value;
    const difficulty = document.getElementById('difficulty').value;
    const statusDiv = document.getElementById('quizGenStatus');
    
    if (!currentDocumentId) {
        statusDiv.textContent = 'Please upload a document first';
        return;
    }
    
    statusDiv.textContent = 'Generating quiz... This may take a few seconds.';
    
    fetch('/api/generate-quiz', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            document_id: currentDocumentId,
            num_questions: parseInt(numQuestions),
            difficulty: difficulty
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            statusDiv.textContent = 'Error: ' + data.error;
        } else {
            currentQuizId = data.quiz_id;
            currentQuiz = data.questions;
            
            statusDiv.textContent = `✅ Quiz generated! (${data.num_questions} questions, ${data.difficulty} difficulty)`;
            
            displayQuiz(data.questions);
            document.getElementById('quizSection').style.display = 'block';
        }
    })
    .catch(error => {
        statusDiv.textContent = 'Generation failed: ' + error;
        console.error('Error:', error);
    });
}

/**
 * Display quiz questions
 */
function displayQuiz(questions) {
    const container = document.getElementById('quizQuestions');
    container.innerHTML = '';
    
    questions.forEach((q, index) => {
        const questionDiv = document.createElement('div');
        questionDiv.style.marginBottom = '20px';
        questionDiv.style.padding = '15px';
        questionDiv.style.border = '1px solid #ccc';
        questionDiv.style.borderRadius = '5px';
        
        const questionText = document.createElement('p');
        questionText.innerHTML = `<strong>Question ${index + 1}:</strong> ${q.question}`;
        questionDiv.appendChild(questionText);
        
        const optionLabels = ['A', 'B', 'C', 'D'];
        q.options.forEach((option, optIndex) => {
            const optionDiv = document.createElement('div');
            optionDiv.style.marginLeft = '20px';
            
            const radio = document.createElement('input');
            radio.type = 'radio';
            radio.name = `question_${index}`;
            radio.value = optionLabels[optIndex];
            radio.id = `q${index}_${optionLabels[optIndex]}`;
            
            const label = document.createElement('label');
            label.htmlFor = `q${index}_${optionLabels[optIndex]}`;
            label.textContent = ` ${optionLabels[optIndex]}) ${option}`;
            
            optionDiv.appendChild(radio);
            optionDiv.appendChild(label);
            questionDiv.appendChild(optionDiv);
        });
        
        container.appendChild(questionDiv);
    });
}

/**
 * Submit quiz answers
 */
function submitQuiz() {
    const answers = {};
    currentQuiz.forEach((q, index) => {
        const selected = document.querySelector(`input[name="question_${index}"]:checked`);
        if (selected) {
            answers[index.toString()] = selected.value;
        }
    });
    
    if (Object.keys(answers).length !== currentQuiz.length) {
        alert('Please answer all questions before submitting!');
        return;
    }
    
    document.getElementById('submitBtn').disabled = true;
    
    fetch('/api/submit-quiz', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            quiz_id: currentQuizId,
            answers: answers
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            alert('Error: ' + data.error);
            document.getElementById('submitBtn').disabled = false;
        } else {
            displayResults(data);
            document.getElementById('resultsSection').style.display = 'block';
            document.getElementById('resultsSection').scrollIntoView({behavior: 'smooth'});
        }
    })
    .catch(error => {
        alert('Submission failed: ' + error);
        document.getElementById('submitBtn').disabled = false;
    });
}

/**
 * Display results
 */
function displayResults(results) {
    const container = document.getElementById('resultsDisplay');
    container.innerHTML = '';
    
    const scoreDiv = document.createElement('div');
    scoreDiv.style.padding = '20px';
    scoreDiv.style.backgroundColor = results.percentage >= 70 ? '#d4edda' : '#f8d7da';
    scoreDiv.style.borderRadius = '5px';
    scoreDiv.style.marginBottom = '20px';
    scoreDiv.innerHTML = `
        <h3>Score: ${results.score}/${results.total} (${results.percentage}%)</h3>
        <p>${results.percentage >= 70 ? '🎉 Great job!' : '📚 Keep practicing!'}</p>
    `;
    container.appendChild(scoreDiv);
    
    results.feedback.forEach(item => {
        const feedbackDiv = document.createElement('div');
        feedbackDiv.style.marginBottom = '15px';
        feedbackDiv.style.padding = '10px';
        feedbackDiv.style.border = '1px solid #ddd';
        feedbackDiv.style.borderRadius = '5px';
        feedbackDiv.style.backgroundColor = item.is_correct ? '#d4edda' : '#fff3cd';
        
        feedbackDiv.innerHTML = `
            <p><strong>Question ${item.question_number}:</strong> ${item.question}</p>
            <p>Your answer: <strong>${item.user_answer}</strong> ${item.is_correct ? '✅' : '❌'}</p>
            ${!item.is_correct ? `<p>Correct answer: <strong>${item.correct_answer}</strong></p>` : ''}
            <p><em>${item.explanation}</em></p>
        `;
        
        container.appendChild(feedbackDiv);
    });
}

/**
 * Reset quiz
 */
function resetQuiz() {
    currentDocumentId = null;
    currentQuizId = null;
    currentQuiz = null;
    
    document.getElementById('fileInput').value = '';
    document.getElementById('uploadStatus').textContent = '';
    document.getElementById('quizGenStatus').textContent = '';
    document.getElementById('quizQuestions').innerHTML = '';
    document.getElementById('resultsDisplay').innerHTML = '';
    
    document.getElementById('quizGenSection').style.display = 'none';
    document.getElementById('quizSection').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('submitBtn').disabled = false;
    
    window.scrollTo({top: 0, behavior: 'smooth'});
}
