# Project Summary: Proactive Course Recommendation Chatbot

## Overview
A complete RAG-powered chatbot using Llama 3B that helps students discover courses from an admission booklet PDF. The bot proactively engages users with questions and recommends courses like a helpful salesperson.

## Project Structure

```
.
├── chatbot.py              # Main entry point - CLI interface
├── pdf_processor.py        # PDF text extraction and chunking
├── rag_system.py          # Vector embeddings and similarity search
├── llama_integration.py   # Llama 3B model integration via Ollama
├── proactive_chatbot.py   # Core chatbot logic with proactive questions
├── requirements.txt       # Python dependencies
├── README.md              # Main documentation
├── SETUP.md               # Setup instructions
└── .gitignore            # Git ignore rules
```

## Key Features

### 1. RAG (Retrieval Augmented Generation)
- Extracts text from PDF using pdfplumber/PyPDF2
- Creates vector embeddings using sentence-transformers
- Uses FAISS for fast similarity search
- Only answers from the PDF content (no hallucinations)

### 2. Proactive Engagement
- Asks questions every 2-3 turns
- Personalized questions based on user interests
- Questions like:
  - "What domain interests you most?"
  - "Are you interested in [specific course]?"
  - "What career path are you considering?"

### 3. Course Recommendations
- Extracts course names from PDF using pattern matching
- Recommends courses based on user interests
- Shows personalized suggestions

### 4. Seller-like Behavior
- Enthusiastic and encouraging responses
- Proactive course suggestions
- Follow-up questions to understand needs
- Phrases like "I think you'd love...", "This course is perfect for..."

## How It Works

1. **Initialization:**
   - Loads or processes PDF
   - Creates vector embeddings
   - Builds FAISS index (cached for future runs)

2. **User Interaction:**
   - User asks a question
   - RAG system retrieves relevant context from PDF
   - Llama generates response based on context
   - Bot extracts user interests
   - Bot generates proactive questions
   - Bot recommends relevant courses

3. **Proactive Behavior:**
   - Tracks conversation history
   - Extracts user interests from messages
   - Asks questions every 2-3 turns
   - Personalizes questions based on interests

## Usage

```bash
# Install dependencies
pip install -r requirements.txt

# Install Ollama and Llama model
ollama pull llama3:8b

# Add Admission_booklet.pdf to project directory

# Run chatbot
python chatbot.py
```

## Technical Stack

- **LLM**: Llama 3B (via Ollama)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector Store**: FAISS
- **PDF Processing**: pdfplumber, PyPDF2
- **CLI**: colorama for colored output

## Customization

- **Model**: Change model in `llama_integration.py` (default: llama3:8b)
- **Proactive Questions**: Edit `proactive_questions` list in `proactive_chatbot.py`
- **Chunk Size**: Adjust in `pdf_processor.py` (default: 1000 chars)
- **Top-K Retrieval**: Change in `rag_system.py` (default: 3 chunks)

## Notes

- First run processes PDF and builds index (1-2 minutes)
- Subsequent runs load cached index (fast startup)
- Bot only answers from PDF content
- Proactive questions adapt based on user interests
- Course recommendations extracted from PDF context

