"""
Main Chatbot Application
Command-line interface for the proactive course recommendation chatbot
"""

import os
import sys
from colorama import init, Fore, Style
from pdf_processor import PDFProcessor
from rag_system import RAGSystem
from llama_integration import LlamaIntegration
from proactive_chatbot import ProactiveChatbot

# Initialize colorama for Windows
init(autoreset=True)


def print_banner():
    """Print welcome banner"""
    banner = f"""
{Fore.CYAN}{'='*60}
{Fore.CYAN}  Proactive Course Recommendation Chatbot
{Fore.CYAN}  Powered by Llama 3B + RAG
{Fore.CYAN}{'='*60}
{Style.RESET_ALL}
"""
    print(banner)


def print_bot_message(message: str):
    """Print bot message with formatting"""
    print(f"\n{Fore.GREEN}🤖 Bot:{Style.RESET_ALL} {message}")


def print_user_message(message: str):
    """Print user message with formatting"""
    print(f"\n{Fore.BLUE}👤 You:{Style.RESET_ALL} {message}")


def print_recommendations(recommendations: list):
    """Print course recommendations"""
    if recommendations:
        print(f"\n{Fore.YELLOW}📚 Course Recommendations:{Style.RESET_ALL}")
        for i, course in enumerate(recommendations, 1):
            print(f"   {i}. {course}")


def print_proactive_question(question: str):
    """Print proactive question"""
    if question:
        print(f"\n{Fore.MAGENTA}💡 {question}{Style.RESET_ALL}")


def initialize_chatbot():
    """Initialize the chatbot system"""
    # Try different possible filenames
    possible_names = ["Admission_booklet.pdf", "admission_booklet.pdf", "Admission_booklet.PDF"]
    pdf_path = None
    
    for name in possible_names:
        if os.path.exists(name):
            pdf_path = name
            break
    
    # Check if PDF exists
    if pdf_path is None:
        print(f"{Fore.RED}Error: Admission_booklet.pdf not found!{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Please add the Admission_booklet.pdf file to the project directory.{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Looking for: {', '.join(possible_names)}{Style.RESET_ALL}")
        return None
    
    try:
        # Initialize RAG system
        print(f"{Fore.CYAN}Initializing RAG system...{Style.RESET_ALL}")
        rag_system = RAGSystem()
        
        # Try to load existing index
        if not rag_system.load_index():
            # Process PDF and build index
            print(f"{Fore.CYAN}Processing PDF and building index (this may take a minute)...{Style.RESET_ALL}")
            pdf_processor = PDFProcessor(pdf_path)
            text_chunks = pdf_processor.process()
            rag_system.build_index(text_chunks)
            rag_system.save_index()
            print(f"{Fore.GREEN}✓ Index built successfully!{Style.RESET_ALL}")
        else:
            print(f"{Fore.GREEN}✓ Loaded existing index!{Style.RESET_ALL}")
        
        # Initialize Llama integration
        print(f"{Fore.CYAN}Initializing Llama integration...{Style.RESET_ALL}")
        llama = LlamaIntegration(model_name="llama3:8b")
        print(f"{Fore.GREEN}✓ Llama integration ready!{Style.RESET_ALL}")
        
        # Initialize chatbot
        print(f"{Fore.CYAN}Initializing proactive chatbot...{Style.RESET_ALL}")
        chatbot = ProactiveChatbot(rag_system, llama)
        print(f"{Fore.GREEN}✓ Chatbot ready!{Style.RESET_ALL}\n")
        
        return chatbot
    
    except Exception as e:
        print(f"{Fore.RED}Error initializing chatbot: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Main chat loop"""
    print_banner()
    
    # Initialize chatbot
    chatbot = initialize_chatbot()
    
    if chatbot is None:
        print(f"\n{Fore.RED}Failed to initialize chatbot.{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Please check:{Style.RESET_ALL}")
        print("1. Admission_booklet.pdf is in the project directory")
        print("2. Ollama is installed and running")
        print("3. Llama model is installed: ollama pull llama3:8b")
        sys.exit(1)
    
    # Welcome message
    print_bot_message("Hello! I'm your course advisor chatbot. I can help you discover courses from the admission booklet!")
    print_bot_message("Ask me anything about courses, admissions, fees, or requirements. I'll also ask you some questions to help find the perfect courses for you!")
    print(f"\n{Fore.YELLOW}Type 'quit', 'exit', or 'bye' to end the conversation.{Style.RESET_ALL}\n")
    
    # Chat loop
    while True:
        try:
            # Get user input
            user_input = input(f"{Fore.BLUE}You: {Style.RESET_ALL}").strip()
            
            # Check for exit commands
            if user_input.lower() in ['quit', 'exit', 'bye', 'q']:
                print_bot_message("Thank you for chatting! Good luck with your course selection! 👋")
                break
            
            if not user_input:
                continue
            
            # Show user message
            print_user_message(user_input)
            
            # Get response from chatbot
            print(f"{Fore.CYAN}Thinking...{Style.RESET_ALL}", end="", flush=True)
            result = chatbot.chat(user_input)
            print("\r" + " " * 20 + "\r", end="")  # Clear "Thinking..." message
            
            # Display response
            print_bot_message(result['response'])
            
            # Show recommendations if any
            if result.get('recommendations'):
                print_recommendations(result['recommendations'])
            
            # Show proactive question if any
            if result.get('proactive_question'):
                print_proactive_question(result['proactive_question'])
            
        except KeyboardInterrupt:
            print(f"\n\n{Fore.YELLOW}Interrupted by user.{Style.RESET_ALL}")
            print_bot_message("Thank you for chatting! Goodbye! 👋")
            break
        except Exception as e:
            print(f"\n{Fore.RED}Error: {e}{Style.RESET_ALL}")
            import traceback
            traceback.print_exc()
            print(f"{Fore.YELLOW}Please try again or type 'quit' to exit.{Style.RESET_ALL}")


if __name__ == '__main__':
    main()

