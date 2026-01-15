# Autonomous Multi-Agent Security Developer

## 1. Project Objective

The primary objective of this project is to demonstrate an **Autonomous Self-Healing Security Pipeline**. It simulates a modern DevSecOps environment where AI agents collaborate to write code, build infrastructure, and secure it without human intervention.

Specifically, the system aims to:
*   **Automate Vulnerability Detection:** Use industry-standard tools (Trivy) to identify security flaws in code and container images.
*   **Automate Remediation:** Use Generative AI (Google Gemini) to understand vulnerability reports and automatically patch the code or update dependencies.
*   **Create a Closed Feedback Loop:** Establish a continuous cycle of `Build -> Scan -> Fix` that only terminates when the system is proven secure.

## 2. Technology Stack & Purpose

This project leverages a combination of AI and DevOps tools. Here is the breakdown of each component and its specific role:

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **The Brain** | **Google Gemini 2.0 Flash** | Acts as the orchestrator and intelligence behind the agents. It analyzes code, interprets security reports, and generates fixes. It powers both the "Builder" and "Auditor" personas. |
| **The Eyes** | **Trivy (by Aqua Security)** | A comprehensive security scanner. It is used by the "Auditor" agent to scan Docker images for Common Vulnerabilities and Exposures (CVEs) and configuration issues. |
| **The Hands** | **Docker** | Provides the runtime environment. The "Builder" agent writes Dockerfiles to containerize the application, ensuring a consistent and isolated environment for scanning and deployment. |
| **The Glue** | **Python 3.9+** | The programming language used to script the interaction between the AI model, the operating system, and the external tools (Docker/Trivy). |
| **The App** | **FastAPI / Flask** | The target application framework used to generate the sample code. It is lightweight and perfect for demonstrating web vulnerabilities (SQLi, XSS, etc.). |

## 3. System Architecture & Workflow

The system operates as a state machine with the following workflow:

```mermaid
graph TD
    %% Define Gemini Color Palette
    classDef geminiBlue fill:#4285F4,stroke:#fff,stroke-width:2px,color:#fff;
    classDef geminiRed fill:#EA4335,stroke:#fff,stroke-width:2px,color:#fff;
    classDef geminiYellow fill:#FBBC04,stroke:#fff,stroke-width:2px,color:#333;
    classDef geminiGreen fill:#34A853,stroke:#fff,stroke-width:2px,color:#fff;
    classDef geminiPurple fill:#A142F4,stroke:#fff,stroke-width:2px,color:#fff;
    classDef neutral fill:#f9f9f9,stroke:#333,stroke-width:1px,color:#333;

    subgraph "Autonomous Security Loop"
        direction TB
        
        Start([Start: Vulnerable Context]) -->|Input| Brain
        
        subgraph "The Brain (Gemini 2.0 Flash)"
            Brain{Orchestrator}
        end
        
        Brain -->|1. Generate Code| Builder[Builder Agent]
        
        subgraph "The Hands (Docker)"
            Builder -->|2. Write Files| Files(app.py & Dockerfile)
            Files -->|3. Build Image| Image(Docker Image)
        end
        
        Image -->|4. Scan Request| Auditor[Auditor Agent]
        
        subgraph "The Eyes (Trivy)"
            Auditor -->|5. Security Scan| Scanner((Trivy Scanner))
            Scanner -->|6. Vulnerability Report| Report[PDF/JSON Report]
        end
        
        Report -->|7. Feedback Loop| Brain
        
        Brain -->|8. Analysis & Fix| Builder
    end
    
    Brain -->|Success: System Secure| End([End: Secure Artifacts])

    %% Apply Styles
    class Brain geminiPurple;
    class Builder geminiBlue;
    class Auditor geminiRed;
    class Scanner geminiYellow;
    class Image,Files,Report neutral;
    class Start,End geminiGreen;
```

1.  **Initialization:** The system loads a "Vulnerable Context" (a text file containing intentionally insecure code) to kickstart the process.
2.  **Builder Phase:**
    *   The AI (acting as the Builder) analyzes the context.
    *   It generates/updates `app.py` (Application Code).
    *   It generates/updates `Dockerfile` (Infrastructure Code).
    *   It instructs Docker to build the image (e.g., `secure-app:latest`).
3.  **Auditor Phase:**
    *   The AI (acting as the Auditor) invokes `trivy` to scan the newly built image.
    *   It parses the JSON output from Trivy to identify Critical vulnerabilities.
    *   It generates a PDF report for human review.
4.  **Decision Loop:**
    *   **If Vulnerabilities Found:** The Auditor passes the specific CVE details back to the Builder. The process repeats from Step 2 (Remediation).
    *   **If Clean:** The system outputs a Success message and terminates.

## 4. Installation & Usage Guide

Follow these steps to set up and run the tool on your local machine.

### Prerequisites
*   **OS:** Windows, macOS, or Linux.
*   **Docker Desktop:** Installed and running.
*   **Python:** Version 3.9 or higher.
*   **Trivy:** Installed and added to your system PATH.
    *   *Windows:* `choco install trivy`
    *   *Mac:* `brew install trivy`
    *   *Linux:* `apt-get install trivy`

### Step 1: Clone and Prepare
Ensure all project files (`multi_agent_system.py`, `codeGenerationContext.txt`, etc.) are in a single directory.

### Step 2: Install Python Dependencies
Open your terminal in the project directory and run:
```bash
pip install google-generativeai reportlab fastapi uvicorn pydantic
```

### Step 3: Configure API Key
You need a Google Gemini API key.
*   **Option A (Environment Variable - Recommended):**
    *   Windows (PowerShell): `$env:GOOGLE_API_KEY="your_actual_api_key"`
    *   Mac/Linux: `export GOOGLE_API_KEY="your_actual_api_key"`
*   **Option B (Direct Edit):**
    *   Open `multi_agent_system.py` and replace the fallback key variable with your key (only for local testing).

### Step 4: Run the System
Execute the main script:
```bash
python multi_agent_system.py
```

### Step 5: Monitor Progress
*   **Terminal:** Watch the real-time logs as the agents write files, build images, and scan them.
*   **Files:**
    *   Check `app.py` to see how the code evolves from vulnerable to secure.
    *   Check `Dockerfile` to see base image updates.
    *   Check `reports/` folder for the PDF scan reports generated during the process.

## 5. File Structure Description

*   `multi_agent_system.py`: The main entry point and orchestration script.
*   `codeGenerationContext.txt`: The "seed" file containing the initial vulnerable code snippet.
*   `app.py`: The generated application code (overwritten in each iteration).
*   `Dockerfile`: The generated container configuration (overwritten in each iteration).
*   `multi_agent_log.txt`: A persistent log file tracking the AI's decisions and actions.
*   `reports/`: Directory where PDF vulnerability reports are saved.
