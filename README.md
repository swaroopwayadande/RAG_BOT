# Proactive Course Recommendation Chatbot

A RAG-powered chatbot using Llama 3B that helps students discover courses from the Admission Booklet PDF. The bot proactively engages users with questions about their interests and recommends relevant courses.

## Features

- **RAG (Retrieval Augmented Generation)**: Answers only from the Admission Booklet PDF
- **Proactive Engagement**: Asks questions about interests, favorite courses, and domains
- **Course Recommendations**: Suggests courses based on user preferences
- **Help Chatbot**: Answers questions about courses, admissions, and more
- **Command-Line Interface**: Simple interactive chat interface

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure you have Ollama installed and Llama 3B model downloaded:
```bash
ollama pull llama3:8b
```

3. Place your `Admission_booklet.pdf` file in the project root directory

4. Run the chatbot:
```bash
python chatbot.py
```

## Usage

The chatbot will:
- Answer questions about courses from the PDF
- Proactively ask about your interests
- Recommend courses based on your preferences
- Help with admission-related queries

Type your questions and press Enter. Type 'quit', 'exit', or 'bye' to end the conversation.

