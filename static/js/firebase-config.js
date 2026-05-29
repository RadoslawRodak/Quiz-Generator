/**
 * Firebase Web Configuration
 * Client-side Firebase SDK for authentication
 */

const firebaseConfig = {
  apiKey: "YOUR_API_KEY_HERE",
  authDomain: "quiz-generator-d8113.firebaseapp.com",
  projectId: "quiz-generator-d8113",
  storageBucket: "quiz-generator-d8113.firebasestorage.app",
  messagingSenderId: "516216688056",
  appId: "1:516216688056:web:ea2a5dab837fb47758534d"
};

// Initialize Firebase
firebase.initializeApp(firebaseConfig);

// Google auth provider (create it here so it's available globally)
const googleProvider = new firebase.auth.GoogleAuthProvider();

// Note: auth instance is created in each page's JS file
