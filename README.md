# Self-Improving Agent System

This is a ReAct agent system using Ollama (qwen3:4b) and a React frontend.
The agent has access to tools to modify its own code and create new tools.

## Prerequisites

1.  **Ollama**: Install Ollama and pull the model:
    ```bash
    ollama pull qwen3:4b
    ```
    Ensure Ollama is running (`ollama serve`).

2.  **Python 3.10+**
3.  **Node.js 18+**

## Setup & Run

### Backend

1.  Navigate to the root directory.
2.  Create a virtual environment (optional but recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate
    ```
3.  Install dependencies:
    ```bash
    pip install -r backend/requirements.txt
    ```
4.  Run the server:
    ```bash
    python -m backend.main
    ```
    The API will be available at `http://localhost:8000`.

### Frontend

1.  Navigate to the `frontend` directory:
    ```bash
    cd frontend
    ```
2.  Install dependencies:
    ```bash
    npm install
    ```
3.  Run the development server:
    ```bash
    npm run dev
    ```
    The UI will be available at `http://localhost:5173`.

## Usage

1.  Open the frontend in your browser.
2.  Ask a question.
3.  The agent will use its tools to answer.
4.  To test self-improvement, ask something like:
    "Create a tool to calculate the factorial of a number, then use it to calculate factorial of 5."
    The agent should:
    - Write a new python file in `backend/tools/`.
    - Reload tools.
    - Use the new tool.
