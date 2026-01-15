import os
import subprocess
import json
import time
import google.generativeai as genai
from google.generativeai.types import FunctionDeclaration, Tool
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime

# --- CONFIGURATION ---
# Retrieve API key from environment variable for security
# Ensure you have set the GEMINI_API_KEY environment variable before running this script.
API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

# Ensure reports directory exists
if not os.path.exists("reports"):
    os.makedirs("reports")

# --- LOGGING ---
def log_iteration(iteration, stage, content):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"\n[{timestamp}] ITERATION {iteration} - {stage}:\n{content}\n" + "-"*50 + "\n"
    print(log_entry)
    with open("multi_agent_log.txt", "a", encoding="utf-8") as f:
        f.write(log_entry)

# --- TOOLS ---

def write_to_disk(filename: str, content: str):
    """
    Writes code content to a file in the current directory.
    """
    print(f"\n[Builder] Writing file: {filename}")
    
    # Ensure directory exists if filename contains a path
    directory = os.path.dirname(filename)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)
        
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    
    # Log the content generation
    log_iteration("N/A", f"File Generation: {filename}", content[:500] + "..." if len(content) > 500 else content)
    
    return f"Successfully wrote {filename}."

def build_docker_image(image_tag: str):
    """
    Builds a Docker image using the Dockerfile in the current directory.
    """
    print(f"\n[Builder] Building Docker Image: {image_tag}...")
    try:
        docker_path = r"C:\Program Files\Docker\Docker\resources\bin\docker.exe"
        # Fallback to just 'docker' if full path fails or check if it exists
        if not os.path.exists(docker_path):
             docker_path = "docker"

        result = subprocess.run(
            [docker_path, "build", "-t", image_tag, "."],
            capture_output=True, text=True, check=True, encoding='utf-8', errors='ignore'
        )
        print("   Build Success")
        return "Build Successful. Image is ready."
    except subprocess.CalledProcessError as e:
        error_msg = e.stderr
        try:
            print(f"   Build Failed: {error_msg}")
        except UnicodeEncodeError:
            # Fallback for Windows consoles that can't handle some characters
            print(f"   Build Failed: {error_msg.encode('ascii', 'replace').decode('ascii')}")
        return f"Build Failed. Error logs: {error_msg}"

def generate_pdf_report(image_tag, vulns, filename):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, f"Security Vulnerability Report: {image_tag}")
    c.setFont("Helvetica", 10)
    c.drawString(50, height - 70, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    y = height - 100
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Critical Vulnerabilities Found:")
    y -= 20
    c.setFont("Helvetica", 10)
    for v in vulns:
        if y < 50:
            c.showPage()
            y = height - 50
        text = v
        while len(text) > 0:
            chunk = text[:90]
            text = text[90:]
            c.drawString(50, y, chunk)
            y -= 15
    c.save()

def scan_image_security(image_tag: str):
    """
    Scans a local Docker image for CRITICAL vulnerabilities using Trivy.
    """
    print(f"\n[Auditor] Scanning {image_tag} for Critical Vulnerabilities...")
    trivy_path = os.path.abspath("trivy.exe")
    cmd = [
        trivy_path, "image",
        "--severity", "CRITICAL",
        "--format", "json",
        "--quiet",
        image_tag
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            return "Scan Error: Could not parse Trivy output."

        vulns = []
        if "Results" in data:
            for target in data["Results"]:
                if "Vulnerabilities" in target:
                    for v in target["Vulnerabilities"]:
                        vulns.append(f"Package: {v['PkgName']} | ID: {v['VulnerabilityID']} | Fix: {v.get('FixedVersion', 'None')}")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"reports/scan_report_{timestamp}.pdf"
        txt_report_filename = f"reports/vulnerability_scan_{timestamp}.txt"

        if not vulns:
            print("   Scan Clean: No Critical Issues found.")
            log_iteration("N/A", "Vulnerability Scan", "CLEAN")
            return "SCAN_RESULT_CLEAN: No critical vulnerabilities found. The image is secure."
        else:
            print(f"   Scan Failed: Found {len(vulns)} Critical Issues.")
            
            # Save PDF
            generate_pdf_report(image_tag, vulns, report_filename)
            
            # Save Text Context for Agent 1
            vuln_context = f"Vulnerabilities found in {image_tag}:\n" + "\n".join(vulns)
            with open(txt_report_filename, "w", encoding="utf-8") as f:
                f.write(vuln_context)
            
            log_iteration("N/A", "Vulnerability Scan", f"FAILED. Found {len(vulns)} issues. Saved to {txt_report_filename}")
                
            return f"SCAN_RESULT_FAILED: Found {len(vulns)} critical vulnerabilities. See {report_filename}. Context saved to {txt_report_filename}. Top 3: {vulns[:3]}"

    except FileNotFoundError:
        return "Error: Trivy is not installed."

# --- ORCHESTRATION ---

def run_multi_agent_system():
    tools = [write_to_disk, build_docker_image, scan_image_security]
    
    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-exp',
        tools=tools,
        system_instruction="""
        You are a Multi-Agent Security Development System.
        
        Agent 1 (Builder): Writes secure code and Dockerfiles.
        Agent 2 (Auditor): Builds and scans the code using Trivy.
        
        Workflow:
        1. Analyze the provided code context.
        2. Write/Update 'app.py' and 'Dockerfile'.
        3. Build the Docker image (tag: 'secure-app:latest').
        4. Scan the image.
        5. If vulnerabilities exist, analyze the report and REPEAT from step 2 to fix them.
        6. If clean, output "SUCCESS: System is secure."
        
        Always log your reasoning.
        """
    )

    chat = model.start_chat(enable_automatic_function_calling=True)
    
    # Load initial context
    with open("codeGenerationContext.txt", "r", encoding="utf-8") as f:
        initial_context = f.read()
        
    print("Starting Multi-Agent System")
    log_iteration(0, "Initialization", "Loaded codeGenerationContext.txt")
    
    prompt = f"""
    Here is the initial vulnerable code context:
    
    {initial_context}
    
    Please:
    1. Create a working 'app.py' based on this (fixing syntax if needed, but keeping functionality for now).
    2. Create a 'Dockerfile' for it.
    3. Build and Scan.
    4. Fix any vulnerabilities found by the scanner until it is clean.
    """
    
    response = chat.send_message(prompt)
    
    print("\nFinal System Output:")
    print(response.text)
    log_iteration("Final", "Completion", response.text)

if __name__ == "__main__":
    run_multi_agent_system()
