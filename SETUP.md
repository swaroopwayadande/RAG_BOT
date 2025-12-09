# Setup Guide

## Quick Start

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Ollama:**
   - Visit https://ollama.ai and download Ollama for your operating system
   - Install and start Ollama

3. **Download Llama 3B model:**
   ```bash
   ollama pull llama3:8b
   ```
   Or for the 3B version:
   ```bash
   ollama pull llama3:3b
   ```

4. **Add your PDF:**
   - Place your `Admission_booklet.pdf` file in the project root directory
   - Make sure the file is named exactly `Admission_booklet.pdf`

5. **Run the chatbot:**
   ```bash
   python chatbot.py
   ```

## Troubleshooting

### Ollama not found
- Make sure Ollama is installed and running
- Check if `ollama` command works in your terminal
- Visit https://ollama.ai for installation instructions

### Model not found
- Run `ollama list` to see available models
- Install the model: `ollama pull llama3:8b`
- The chatbot will try to use alternative models if your preferred one isn't available

### PDF not found
- Make sure `Admission_booklet.pdf` is in the project root directory
- Check the file name is exactly `Admission_booklet.pdf` (case-sensitive on Linux/Mac)

### Slow responses
- First run will process the PDF and build the index (takes 1-2 minutes)
- Subsequent runs will be faster as the index is cached
- Consider using `llama3:3b` for faster responses (smaller model)

## Features

- **RAG System**: Answers only from your PDF
- **Proactive Questions**: Engages users with questions about interests
- **Course Recommendations**: Suggests courses based on user preferences
- **Persistent Index**: Saves vector index for faster startup

