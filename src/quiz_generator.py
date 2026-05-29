"""
Quiz Generator Module
Generates quiz questions from document text using AI
"""

import json
import re
from ai_config import generate_completion, is_ai_enabled


class QuizGenerator:
    """
    Quiz Generator class
    Handles AI-powered quiz generation from document text
    """
    
    def __init__(self):
        """Initialize quiz generator"""
        self.ai_enabled = is_ai_enabled()
        print(f"QuizGenerator initialized (AI: {self.ai_enabled})")
    
    def generate_quiz(self, document_text, num_questions=5, difficulty="medium"):
        """
        Generate a quiz from document text using AI
        Optimized to work with RAG-retrieved context
        
        Args:
            document_text (str): Text content (can be RAG context or full document)
            num_questions (int): Number of questions to generate (1-10)
            difficulty (str): Difficulty level - 'easy', 'medium', or 'hard'
            
        Returns:
            list: List of question dictionaries
        """
        try:
            # Validate AI is enabled
            if not self.ai_enabled:
                print("❌ AI not enabled, using fallback quiz")
                return self._generate_fallback_quiz(num_questions)
            
            # Validate inputs
            num_questions = max(1, min(10, num_questions))
            difficulty = difficulty.lower() if difficulty in ['easy', 'medium', 'hard'] else 'medium'
            
            # RAG already provides optimal context, no need to truncate
            # Just ensure we have some text
            if not document_text or len(document_text) < 50:
                print("⚠️ Document text too short")
                return self._generate_fallback_quiz(num_questions)
            
            # Build AI prompt
            prompt = self._build_quiz_prompt(document_text, num_questions, difficulty)
            
            print(f"🤖 Generating {num_questions} {difficulty} questions...")
            
            # Generate quiz using AI
            ai_response = generate_completion(
                prompt=prompt,
                temperature=0.7,
                max_tokens=2000
            )
            
            if ai_response is None:
                print("❌ AI generation failed, using fallback")
                return self._generate_fallback_quiz(num_questions)
            
            # Parse AI response
            quiz = self._parse_ai_response(ai_response, num_questions)
            
            print(f"✅ Generated {len(quiz)} questions successfully")
            return quiz
            
        except Exception as e:
            print(f"❌ Error generating quiz: {str(e)}")
            return self._generate_fallback_quiz(num_questions)
    
    def _build_quiz_prompt(self, document_text, num_questions, difficulty):
        """Build the AI prompt for quiz generation"""
        prompt = f"""You are a quiz generator. Based on the following document content, generate {num_questions} multiple choice questions at {difficulty} difficulty level.

DOCUMENT CONTENT:
{document_text}

REQUIREMENTS:
- Generate EXACTLY {num_questions} questions
- Each question must have 4 options (A, B, C, D)
- Include the correct answer (A, B, C, or D)
- Provide a brief explanation for the correct answer
- Questions should test understanding of the document content
- Difficulty: {difficulty} (easy = recall, medium = understanding, hard = application)

FORMAT YOUR RESPONSE AS JSON:
[
  {{
    "question": "Question text here?",
    "options": ["Option A text", "Option B text", "Option C text", "Option D text"],
    "correct_answer": "A",
    "explanation": "Explanation why A is correct"
  }}
]

Generate the quiz now in valid JSON format only:"""
        
        return prompt
    
    def _parse_ai_response(self, ai_response, num_questions):
        """Parse AI-generated response into structured quiz format"""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\[.*\]', ai_response, re.DOTALL)
            
            if json_match:
                json_str = json_match.group(0)
                quiz = json.loads(json_str)
                
                # Validate structure
                validated_quiz = []
                for q in quiz:
                    if self._validate_question(q):
                        validated_quiz.append(q)
                
                # If we got valid questions, return them
                if len(validated_quiz) > 0:
                    return validated_quiz[:num_questions]
            
            # If parsing failed, return fallback
            print("⚠️ Could not parse AI response, using fallback")
            return self._generate_fallback_quiz(num_questions)
            
        except Exception as e:
            print(f"❌ Error parsing AI response: {str(e)}")
            return self._generate_fallback_quiz(num_questions)
    
    def _validate_question(self, question):
        """Validate that a question has required fields"""
        required_fields = ['question', 'options', 'correct_answer', 'explanation']
        
        # Check all required fields exist
        if not all(field in question for field in required_fields):
            return False
        
        # Check options is a list of 4 items
        if not isinstance(question['options'], list) or len(question['options']) != 4:
            return False
        
        # Check correct_answer is A, B, C, or D
        if question['correct_answer'] not in ['A', 'B', 'C', 'D']:
            return False
        
        return True
    
    def _generate_fallback_quiz(self, num_questions):
        """Generate a fallback quiz when AI is unavailable"""
        fallback_questions = [
            {
                "question": "What is the main topic of the uploaded document?",
                "options": [
                    "Unable to generate - AI not configured",
                    "Please set up Groq API key",
                    "Visit https://console.groq.com for API key",
                    "This is a fallback question"
                ],
                "correct_answer": "D",
                "explanation": "This is a fallback question shown when AI is not configured."
            },
            {
                "question": "How many words were in the document?",
                "options": [
                    "Check the document statistics",
                    "AI generation needed for real questions",
                    "Configure GROQ_API_KEY in .env",
                    "Fallback mode active"
                ],
                "correct_answer": "D",
                "explanation": "AI is required to generate questions from document content."
            }
        ]
        
        # Return requested number of questions
        result = []
        for i in range(num_questions):
            result.append(fallback_questions[i % len(fallback_questions)])
        
        return result
    
    def calculate_score(self, quiz, user_answers):
        """Calculate quiz score based on user answers"""
        try:
            score = 0
            total = len(quiz)
            feedback = []
            
            # Check each answer
            for i, question in enumerate(quiz):
                user_answer = user_answers.get(str(i), "")
                correct_answer = question['correct_answer']
                
                is_correct = (user_answer == correct_answer)
                if is_correct:
                    score += 1
                
                # Build feedback
                feedback.append({
                    'question_number': i + 1,
                    'question': question['question'],
                    'user_answer': user_answer,
                    'correct_answer': correct_answer,
                    'is_correct': is_correct,
                    'explanation': question.get('explanation', 'No explanation provided')
                })
            
            # Calculate percentage
            percentage = (score / total * 100) if total > 0 else 0
            
            return {
                'score': score,
                'total': total,
                'percentage': round(percentage, 2),
                'feedback': feedback
            }
            
        except Exception as e:
            print(f"❌ Error calculating score: {str(e)}")
            return {
                'score': 0,
                'total': 0,
                'percentage': 0,
                'feedback': []
            }
