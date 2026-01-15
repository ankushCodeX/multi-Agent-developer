# Multi-Agent Security Developer Demo

This project demonstrates an autonomous "Self-Healing" security loop using Generative AI (Gemini) and Trivy.

## Overview

The system consists of two AI agents working in a loop:
1.  **Builder Agent:** Writes code (Python/Flask/FastAPI) and Dockerfiles.
2.  **Auditor Agent:** Builds the Docker image and scans it for vulnerabilities using Trivy.

If vulnerabilities are found, the Auditor reports them back to the Builder, who then patches the code or updates the base image. This loop continues until the system is secure.

## Prerequisites

*   **Docker Desktop:** Must be installed and running.
*   **Python 3.9+**
*   **Google Gemini API Key:** You need a valid API key from [Google AI Studio](https://aistudio.google.com/).

## Setup

1.  **Clone/Open the project.**
2.  **Install Dependencies:**
    ```bash
    pip install google-generativeai reportlab fastapi uvicorn pydantic
    ```
3.  **Set API Key:**
    Set your Google API key as an environment variable:
    *   **Windows (PowerShell):** `$env:GOOGLE_API_KEY="your_api_key_here"`
    *   **Mac/Linux:** `export GOOGLE_API_KEY="your_api_key_here"`

    *(Note: The script has a fallback hardcoded key for testing, but using the environment variable is recommended).*

## How to Run the Demo

1.  **Start the System:**
    ```bash
    python multi_agent_system.py
    ```

2.  **Watch the Loop:**
    *   The system will read the initial vulnerable code context (`codeGenerationContext.txt`).
    *   It will generate an initial `app.py` and `Dockerfile`.
    *   It will build the Docker image (`secure-app:latest`).
    *   It will scan the image with Trivy.
    *   **Observe:** You will likely see the first scan FAIL due to vulnerabilities.
    *   The AI will then analyze the report and REWRITE the files to fix the issues.
    *   It will rebuild and rescan until it outputs `SUCCESS: System is secure.`

## Output Artifacts

*   **`multi_agent_log.txt`**: A detailed log of the AI's reasoning and steps.
*   **`reports/`**: Contains PDF reports of the vulnerability scans.
*   **`app.py`**: The final secure application code.
*   **`Dockerfile`**: The final secure Dockerfile.

## Key Technologies

*   **Google Gemini 2.0 Flash:** The "Brain" orchestrating the agents.
*   **Trivy:** The security scanner (The "Eyes").
*   **Docker:** The containerization platform (The "Hands").
*   **Python:** The glue code.


![alt text](image.png)