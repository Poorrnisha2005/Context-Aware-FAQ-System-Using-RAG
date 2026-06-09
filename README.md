# Context-Aware Document Question Answering System

This is a full-stack RAG (Retrieval-Augmented Generation) application built with React (Vite) and Python (FastAPI). It allows users to upload PDF or Text documents, processes them into vectorized chunks, and provides answers to questions strictly based on the uploaded context.

## Prerequisites
- Node.js & npm
- Python 3.9+
- OpenAI API Key

## Setup & Running

### 1. Backend Setup
1. Open a terminal and navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # On Windows
   pip install -r requirements.txt
   ```
3. Set your OpenAI API Key:
   Open the `backend/.env` file and add your key:
   ```
   OPENAI_API_KEY=your-api-key-here
   ```
   *(Note: If you don't provide a key, the system will still extract the relevant context chunks from the document and return them instead of an AI-generated answer).*
4. Start the FastAPI server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

### 2. Frontend Setup
1. Open a new terminal and navigate to the `frontend/` directory:
   ```bash
   cd frontend
   ```
2. Install the frontend dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```

## Usage
- Open your browser to the URL provided by Vite (typically `http://localhost:5173`).
- Use the **Upload Documents** section to upload a PDF or TXT file. Wait for the success alert.
- In the **Ask Questions** section, type your query related to the document.
- The AI will provide an answer based exclusively on the document's content.
