/**
 * Authentication Logic
 * Supports both Email/Password and Google Sign-In
 */

// Get auth instance
const auth = firebase.auth();

// Check if user is already logged in
auth.onAuthStateChanged((user) => {
    if (user) {
        console.log('User logged in:', user.email);
        
        // Store user info
        sessionStorage.setItem('userId', user.uid);
        sessionStorage.setItem('userEmail', user.email);
        sessionStorage.setItem('userName', user.displayName || user.email.split('@')[0]);
        
        // Redirect to main app
        window.location.href = '/';
    }
});

/**
 * Switch between sign in and sign up tabs
 */
function switchTab(tab) {
    // Update tab buttons
    document.querySelectorAll('.auth-tab').forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
    
    // Update forms
    document.querySelectorAll('.auth-form').forEach(form => form.classList.remove('active'));
    if (tab === 'signin') {
        document.getElementById('signinForm').classList.add('active');
    } else {
        document.getElementById('signupForm').classList.add('active');
    }
    
    // Clear status
    document.getElementById('authStatus').style.display = 'none';
}

/**
 * Sign in with email and password
 */
function signInWithEmail() {
    const email = document.getElementById('signinEmail').value;
    const password = document.getElementById('signinPassword').value;
    const statusDiv = document.getElementById('authStatus');
    
    // Validate inputs
    if (!email || !password) {
        showStatus('Please enter email and password', 'error');
        return;
    }
    
    showStatus('Signing in...', 'info');
    
    // Sign in with Firebase
    auth.signInWithEmailAndPassword(email, password)
        .then((userCredential) => {
            // Success - will redirect via onAuthStateChanged
            console.log('Sign in successful');
        })
        .catch((error) => {
            console.error('Sign in error:', error);
            showStatus(getErrorMessage(error.code), 'error');
        });
}

/**
 * Sign up with email and password
 */
function signUpWithEmail() {
    const email = document.getElementById('signupEmail').value;
    const password = document.getElementById('signupPassword').value;
    const confirmPassword = document.getElementById('signupPasswordConfirm').value;
    
    // Validate inputs
    if (!email || !password || !confirmPassword) {
        showStatus('Please fill in all fields', 'error');
        return;
    }
    
    if (password.length < 6) {
        showStatus('Password must be at least 6 characters', 'error');
        return;
    }
    
    if (password !== confirmPassword) {
        showStatus('Passwords do not match', 'error');
        return;
    }
    
    showStatus('Creating account...', 'info');
    
    // Create account with Firebase
    auth.createUserWithEmailAndPassword(email, password)
        .then((userCredential) => {
            // Success - will redirect via onAuthStateChanged
            console.log('Account created successfully');
        })
        .catch((error) => {
            console.error('Sign up error:', error);
            showStatus(getErrorMessage(error.code), 'error');
        });
}

/**
 * Sign in with Google
 */
function signInWithGoogle() {
    showStatus('Opening Google sign-in...', 'info');
    
    auth.signInWithPopup(googleProvider)
        .then((result) => {
            console.log('Google sign in successful');
        })
        .catch((error) => {
            console.error('Google sign in error:', error);
            showStatus(getErrorMessage(error.code), 'error');
        });
}

/**
 * Show status message
 */
function showStatus(message, type) {
    const statusDiv = document.getElementById('authStatus');
    statusDiv.textContent = message;
    statusDiv.className = type;
    statusDiv.style.display = 'block';
}

/**
 * Get user-friendly error messages
 */
function getErrorMessage(errorCode) {
    const errors = {
        'auth/invalid-email': 'Invalid email address',
        'auth/user-disabled': 'This account has been disabled',
        'auth/user-not-found': 'No account found with this email',
        'auth/wrong-password': 'Incorrect password',
        'auth/email-already-in-use': 'An account with this email already exists',
        'auth/weak-password': 'Password is too weak',
        'auth/popup-closed-by-user': 'Sign-in cancelled',
        'auth/cancelled-popup-request': 'Sign-in cancelled',
        'auth/invalid-credential': 'Invalid email or password'
    };
    
    return errors[errorCode] || 'Authentication failed. Please try again.';
}
