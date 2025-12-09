"""
Llama 3B Integration Module
Handles communication with Llama model via Ollama
"""

import ollama
from typing import Optional


class LlamaIntegration:
    def __init__(self, model_name: str = "llama3:8b"):
        """
        Initialize Llama integration
        Default model is llama3:8b, but can use llama3:3b if available
        """
        self.model_name = model_name
        self.check_model_availability()
    
    def check_model_availability(self):
        """Check if the model is available, try alternatives if not"""
        try:
            # Try to list models
            models = ollama.list()
            available_models = [model['name'] for model in models.get('models', [])]
            
            # Try preferred model first
            if self.model_name not in available_models:
                # Try alternatives (including 3b version)
                alternatives = ["llama3:8b", "llama3:3b", "llama3", "llama2"]
                for alt in alternatives:
                    if alt in available_models:
                        print(f"Model {self.model_name} not found, using {alt} instead")
                        self.model_name = alt
                        return
                
                print(f"Warning: Model {self.model_name} not found. Please install it with: ollama pull {self.model_name}")
                print(f"Available models: {', '.join(available_models)}")
        except Exception as e:
            print(f"Warning: Could not check model availability: {e}")
            print("Make sure Ollama is installed and running. Visit https://ollama.ai to install.")
    
    def generate_response(self, prompt: str, context: Optional[str] = None, system_prompt: Optional[str] = None) -> str:
        """
        Generate response using Llama model
        
        Args:
            prompt: User's question or prompt
            context: Relevant context from RAG system
            system_prompt: System instructions for the model
        """
        # Build the full prompt
        full_prompt = ""
        
        if system_prompt:
            full_prompt += f"System Instructions: {system_prompt}\n\n"
        
        if context:
            full_prompt += f"Relevant Information from Admission Booklet:\n{context}\n\n"
        
        full_prompt += f"User Question: {prompt}\n\n"
        full_prompt += "Answer based ONLY on the provided information. If the answer is not in the context, say 'I don't have that information in the admission booklet, but I can help you with other questions.'"
        
        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=full_prompt,
                options={
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "num_predict": 500
                }
            )
            
            return response.get('response', 'Sorry, I could not generate a response.')
        
        except Exception as e:
            print(f"Error generating response: {e}")
            return f"Error: Could not connect to Llama model. Please make sure Ollama is running and the model is installed."
    
    def generate_proactive_question(self, user_history: list, available_topics: list) -> str:
        """Generate a proactive question based on conversation history"""
        history_text = "\n".join([f"User: {h.get('user', '')}\nBot: {h.get('bot', '')}" for h in user_history[-3:]])
        
        prompt = f"""Based on this conversation history:
{history_text}

Generate a friendly, engaging question to help the user discover courses. Examples:
- "What domain interests you most?"
- "Are you interested in [specific course]?"
- "What career path are you considering?"

Generate ONE engaging question (max 20 words):"""
        
        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": 0.8,
                    "num_predict": 50
                }
            )
            return response.get('response', 'What courses are you interested in?').strip()
        except:
            return "What courses are you interested in?"

