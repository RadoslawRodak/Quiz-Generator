"""
AI Configuration Module
Handles Groq API integration for AI-powered quiz generation
"""

import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Global Groq client instance
_groq_client = None
_ai_enabled = False


def initialize_groq():
    """
    Initialize Groq API client with API key from environment
    
    Returns:
        bool: True if initialization successful, False otherwise
    """
    global _groq_client, _ai_enabled
    
    # Check if already initialized
    if _ai_enabled:
        print("ℹ️ Groq AI already initialized")
        return True
    
    try:
        # Get API key from environment
        api_key = os.getenv('GROQ_API_KEY')
        
        # Validate API key exists
        if not api_key or api_key == 'your_groq_api_key_here':
            print("⚠️ Groq API key not found in environment variables")
            print("ℹ️ Get your free API key at: https://console.groq.com")
            print("ℹ️ Running without AI generation capabilities")
            return False
        
        # Initialize Groq client
        _groq_client = Groq(api_key=api_key)
        
        # Mark as enabled
        _ai_enabled = True
        
        print("✅ Groq AI initialized successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error initializing Groq: {str(e)}")
        print("ℹ️ Running without AI generation capabilities")
        return False


def get_groq_client():
    """
    Get initialized Groq client
    
    Returns:
        Groq: Groq client instance or None if not initialized
    """
    global _groq_client
    
    if not _ai_enabled:
        print("⚠️ Groq not initialized. Call initialize_groq() first")
        return None
    
    return _groq_client


def is_ai_enabled():
    """
    Check if AI is enabled and ready to use
    
    Returns:
        bool: True if AI is ready, False otherwise
    """
    return _ai_enabled


def generate_completion(prompt, model="llama-3.3-70b-versatile", temperature=0.7, max_tokens=2000):
    """
    Generate AI completion using Groq
    
    Args:
        prompt (str): The prompt to send to the AI
        model (str): Model to use for generation (updated to llama-3.3-70b-versatile)
        temperature (float): Randomness of output (0.0 to 2.0)
        max_tokens (int): Maximum tokens in response
        
    Returns:
        str: AI-generated response or None if error
    """
    try:
        client = get_groq_client()
        
        if client is None:
            print("❌ AI not enabled, cannot generate completion")
            return None
        
        # Create chat completion request
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
        # Extract response text
        response = chat_completion.choices[0].message.content
        
        print(f"✅ AI generation successful ({len(response)} characters)")
        return response
        
    except Exception as e:
        print(f"❌ Error generating AI completion: {str(e)}")
        return None
