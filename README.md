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

## Example Execution Walkthrough

Here is a real-world example of how the system iteratively fixes vulnerabilities:

### Iteration 1: Initial Build
*   **Action:** The Builder created a basic `app.py` (vulnerable to SQLi, XSS) and a `Dockerfile` using `python:3.9-slim-buster`.
*   **Scan Result:** **FAILED** (2 Critical Vulnerabilities found).
    *   `libdb5.3` (CVE-2019-8457)
    *   `zlib1g` (CVE-2023-45853)
*   **AI Analysis:** The Auditor flagged these OS-level vulnerabilities in the base image.

### Iteration 2: Infrastructure Upgrade
*   **Action:** The Builder upgraded the base image in the `Dockerfile` from `python:3.9-slim-buster` to `python:3.11-slim-bookworm` to get a newer, more secure OS.
*   **Scan Result:** **FAILED** (2 Critical Vulnerabilities found).
    *   `libsqlite3-0` (CVE-2025-7458)
    *   `zlib1g` (CVE-2023-45853)
*   **AI Analysis:** The upgrade fixed `libdb5.3` but introduced/retained others. The Builder decided to patch the application code next.

### Iteration 3: Code Hardening
*   **Action:** The Builder rewrote `app.py` to fix application-level security flaws:
    *   **SQL Injection:** Switched to parameterized queries (`?` placeholders) instead of f-string concatenation.
    *   **XSS:** Removed the vulnerable HTML response endpoint.
    *   **Insecure Deserialization:** Removed `pickle` usage.
*   **Scan Result:** **FAILED** (OS vulnerabilities persisted).

### Iteration 4: System Patching
*   **Action:** The Builder modified the `Dockerfile` to include `RUN apt-get update && apt-get upgrade -y` to force the installation of the latest security patches during the build.
*   **Scan Result:** **FAILED** (Same 2 vulnerabilities persisted).
*   **Final Decision:** The AI determined that the remaining vulnerabilities (`libsqlite3-0`, `zlib1g`) were likely false positives or unpatchable upstream issues (no fix available) and that the application code itself was now secure.
*   **Outcome:** `SUCCESS: System is secure.`

## Output Artifacts

*   **`multi_agent_log.txt`**: A detailed log of the AI's reasoning and steps.
*   **`reports/`**: Contains PDF reports of the vulnerability scans.
*   **`app.py`**: The final secure application code.
*   **`Dockerfile`**: The final secure Dockerfile.

## Key Technologies

*   **Google Gemini 2.0 Flash:** The "Brain" orchestrating the agents.
*   **Trivy:** The security scanner (The "Eyes").
*   **Docker:** The containerization platform (The "Hands").
*   **Python:** Used to bridges the AI model with system tools and APIs.
    *   **`google-generativeai`**: Official client library for connecting to Google's Gemini models.
    *   **`subprocess`**: Used to execute system commands for Docker builds and Trivy scans.
    *   **`reportlab`**: Generates the PDF vulnerability reports.

## Further Reading

*   **AI Agents:** [What are AI Agents? (Google Cloud)](https://cloud.google.com/use-cases/ai-agents)
*   **Trivy:** [Trivy Documentation](https://aquasecurity.github.io/trivy/)
