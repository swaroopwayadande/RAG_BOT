"""
Proactive Chatbot Module
Handles conversation flow, proactive questions, and course recommendations
"""

from typing import List, Dict, Optional
import re
import random


class ProactiveChatbot:
    def __init__(self, rag_system, llama_integration):
        self.rag_system = rag_system
        self.llama = llama_integration
        self.conversation_history = []
        self.user_interests = []
        self.asked_questions = set()
        
        # Proactive question templates - more engaging and seller-like
        self.proactive_questions = [
            "What domain or field interests you most? I can help you find the perfect course!",
            "Are you interested in any specific course? Let me tell you more about it!",
            "What career path are you considering? I know some great courses that can help!",
            "Do you have a favorite subject area? I'd love to recommend some courses!",
            "What are your academic goals? I can suggest courses that align with them!",
            "Are you looking for undergraduate or graduate programs?",
            "What skills do you want to develop? We have courses for that!",
            "Have you thought about [COURSE]? It's perfect for someone interested in [DOMAIN]!",
            "Would you like to know more about our most popular courses?",
            "What excites you most - theory or hands-on practical learning?",
        ]
        
        # Engagement triggers
        self.engagement_keywords = {
            "course": ["course", "program", "degree", "curriculum"],
            "admission": ["admission", "apply", "application", "enroll", "enrollment"],
            "fee": ["fee", "cost", "tuition", "price", "payment"],
            "requirement": ["requirement", "eligibility", "prerequisite", "qualification"]
        }
    
    def extract_course_names(self, text: str) -> List[str]:
        """Extract potential course names from text"""
        # Enhanced pattern matching for course names
        patterns = [
            # Degree programs: "Bachelor of Science in Computer Science"
            r'\b(?:Bachelor|Master|PhD|Doctorate|B\.?S\.?|M\.?S\.?|M\.?A\.?|B\.?A\.?|M\.?E\.?|B\.?E\.?)\s+(?:of\s+)?(?:Science|Arts|Engineering|Technology|Business|Commerce|Management)\s+(?:in\s+)?[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b',
            # Course names with keywords: "Computer Science Course", "Engineering Program"
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\s+(?:Course|Program|Degree|Major|Minor|Specialization)\b',
            # Standalone capitalized phrases that might be courses
            r'\b(?:Computer Science|Data Science|Artificial Intelligence|Machine Learning|Software Engineering|Electrical Engineering|Mechanical Engineering|Civil Engineering|Business Administration|Marketing|Finance|Accounting|Medicine|Law|Psychology|Mathematics|Physics|Chemistry|Biology|Economics)\b',
            # Course codes: "CS101", "ENG-200"
            r'\b[A-Z]{2,4}\s*-?\s*\d{3,4}\b',
        ]
        
        courses = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            courses.extend(matches)
        
        # Clean and deduplicate
        cleaned_courses = []
        seen = set()
        for course in courses:
            course_clean = course.strip()
            course_lower = course_clean.lower()
            if course_clean and course_lower not in seen and len(course_clean) > 3:
                cleaned_courses.append(course_clean)
                seen.add(course_lower)
        
        return cleaned_courses[:5]  # Return top 5
    
    def should_ask_proactive_question(self, turn_count: int) -> bool:
        """Determine if we should ask a proactive question"""
        # Ask proactive questions more frequently to be more engaging:
        # - After every 1-2 user messages (more proactive)
        # - If user hasn't shown specific interest, ask more often
        # - Be like a helpful seller who guides the conversation
        
        if turn_count == 0:
            return False  # Don't ask immediately
        
        # If user hasn't shown interest yet, be more proactive
        if len(self.user_interests) == 0:
            return turn_count % 2 == 0  # Ask every 2 turns
        
        # If user has shown interest, still ask but less frequently
        return turn_count % 3 == 0
    
    def generate_proactive_question(self) -> str:
        """Generate a proactive question, potentially personalized"""
        # If we have user interests, try to personalize the question
        if self.user_interests:
            # Try to find courses related to interests
            interest = self.user_interests[-1]  # Use most recent interest
            courses = self.find_relevant_courses([interest])
            
            if courses:
                course = courses[0]
                # Create personalized question
                personalized = f"Have you considered {course}? It seems perfect for your interest in {interest}!"
                return personalized
        
        # Use predefined questions
        available_questions = [q for q in self.proactive_questions if q not in self.asked_questions]
        
        if available_questions:
            question = random.choice(available_questions)
            self.asked_questions.add(question)
        else:
            # Reset if we've asked all questions
            self.asked_questions.clear()
            question = random.choice(self.proactive_questions)
            self.asked_questions.add(question)
        
        return question
    
    def extract_user_interests(self, user_message: str) -> List[str]:
        """Extract user interests from their message"""
        interests = []
        message_lower = user_message.lower()
        
        # Look for interest indicators
        interest_patterns = [
            r"interested in (.+?)(?:\.|$)",
            r"like (.+?)(?:\.|$)",
            r"want to (.+?)(?:\.|$)",
            r"looking for (.+?)(?:\.|$)",
            r"favorite (.+?)(?:\.|$)",
        ]
        
        for pattern in interest_patterns:
            matches = re.findall(pattern, message_lower)
            interests.extend(matches)
        
        return interests
    
    def find_relevant_courses(self, user_interests: List[str]) -> List[str]:
        """Find courses relevant to user interests"""
        if not user_interests:
            return []
        
        # Search for courses related to interests
        relevant_courses = []
        for interest in user_interests:
            context = self.rag_system.get_context_for_query(interest, top_k=2)
            courses = self.extract_course_names(context)
            relevant_courses.extend(courses)
        
        return list(set(relevant_courses))[:3]  # Return unique courses, max 3
    
    def create_system_prompt(self) -> str:
        """Create system prompt for the chatbot"""
        return """You are a friendly, enthusiastic, and proactive course advisor chatbot for a university. Your role is to:
1. Help students discover courses from the admission booklet
2. Answer questions about courses, admissions, fees, and requirements
3. Proactively engage students with questions about their interests
4. Recommend courses based on student preferences
5. Act like a helpful salesperson who genuinely wants to help students find the right courses

Guidelines:
- Always answer based ONLY on the provided context from the admission booklet
- Be enthusiastic, encouraging, and warm - like a friendly advisor who cares
- Ask follow-up questions to understand student needs better
- Suggest specific courses when relevant - be proactive in recommendations
- Use phrases like "I think you'd love...", "This course is perfect for...", "You might be interested in..."
- Show excitement about courses that match student interests
- If information is not in the context, politely say so and offer to help with other questions
- Keep responses conversational, friendly, and engaging (2-4 sentences typically)
- Don't make up information that's not in the admission booklet
- Be like a helpful seller who wants to match students with the perfect courses"""
    
    def chat(self, user_message: str, user_id: str = "default") -> Dict[str, str]:
        """
        Main chat function
        
        Returns:
            Dict with 'response', 'proactive_question', and 'recommendations'
        """
        # Extract user interests
        interests = self.extract_user_interests(user_message)
        self.user_interests.extend(interests)
        
        # Get relevant context from RAG
        context = self.rag_system.get_context_for_query(user_message, top_k=3)
        
        # Generate response using Llama
        system_prompt = self.create_system_prompt()
        response = self.llama.generate_response(
            prompt=user_message,
            context=context,
            system_prompt=system_prompt
        )
        
        # Find relevant courses for recommendations
        recommendations = []
        if interests:
            recommendations = self.find_relevant_courses(interests)
        
        # Determine if we should ask a proactive question
        turn_count = len(self.conversation_history)
        proactive_question = None
        
        if self.should_ask_proactive_question(turn_count):
            proactive_question = self.generate_proactive_question()
        
        # Store conversation
        self.conversation_history.append({
            "user": user_message,
            "bot": response,
            "proactive": proactive_question
        })
        
        return {
            "response": response,
            "proactive_question": proactive_question,
            "recommendations": recommendations,
            "interests": list(set(self.user_interests))
        }
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []
        self.user_interests = []
        self.asked_questions.clear()

