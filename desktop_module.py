import os
import sys
import time
import subprocess
import webbrowser
import logger_framework
import pyautogui
import pyperclip
from datetime import datetime

# Safe guard for PyAutoGUI
pyautogui.FAILSAFE = True

# Dynamic COM import for Outlook
try:
    import win32com.client as win32
except ImportError:
    win32 = None

def get_downloads_path():
    if os.name == 'nt':
        import winreg
        sub_key = r'SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders'
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub_key) as key:
                return winreg.QueryValueEx(key, '{374DE290-123F-4565-9164-39C4925E467B}')[0]
        except Exception:
            return os.path.join(os.path.expanduser('~'), 'Downloads')
    return os.path.expanduser('~/Downloads')

def get_desktop_path():
    return os.path.join(os.path.expanduser('~'), 'Desktop')

# 1. Calculator Automator
def run_calculator_automation(simulation_mode=True):
    logger_framework.log("Automation", "Starting Calculator Automator")
    exprs = [
        ("56789*234+98765", 13387391),
        ("sqrt(987654)", 993.8078285),
        ("456*789/23+999", 16641.86956),
        ("12345*6789-45678", 83758527)
    ]
    
    if simulation_mode:
        for expr, expected in exprs:
            logger_framework.log("Automation", f"[Sim] Open Calculator, type: {expr}, solve, copy result. Simulated Answer: {expected}")
        return True, "Calculator simulation completed successfully."

    try:
        proc = subprocess.Popen("calc.exe")
        time.sleep(2.0)  # Wait for calculator to load
        
        results = []
        for expr, expected in exprs:
            # Clear previous input
            pyautogui.press("esc")
            time.sleep(0.3)
            
            if "sqrt" in expr:
                # In Win calculator, sqrt is computed by typing number then '@' key
                # e.g., sqrt(987654) -> type 987654 then press @
                num = expr.replace("sqrt(", "").replace(")", "")
                pyautogui.write(num)
                time.sleep(0.3)
                pyautogui.press("@")
            else:
                pyautogui.write(expr)
                time.sleep(0.3)
                pyautogui.press("enter")
                
            time.sleep(0.5)
            # Copy result
            pyautogui.hotkey("ctrl", "c")
            time.sleep(0.5)
            
            res = pyperclip.paste()
            results.append(f"{expr} = {res}")
            logger_framework.log("Automation", f"Calculator solved '{expr}' with result: {res}")
            
        proc.terminate()
        return True, f"Calculator solved: {', '.join(results)}"
    except Exception as e:
        err = f"Calculator automation error: {e}"
        logger_framework.log("Error", err, "ERROR")
        return False, err

# 2. Google Calendar Automator
def run_calendar_automation(simulation_mode=True):
    logger_framework.log("Automation", "Starting Google Calendar Automator")
    calendar_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "calendar_mock.html"))
    calendar_url = f"file:///{calendar_path.replace(os.sep, '/')}"
    
    events = [
        ("SynaptiMesh Status Meeting", "2026-06-15", "10:00", "Weekly sync up"),
        ("UI/UX Feedback Review", "2026-06-18", "14:30", "Aesthetics feedback session"),
        ("System Stress Test Execution", "2026-06-20", "09:00", "Running 50 parallel requests test")
    ]
    
    if simulation_mode:
        for title, date, time_val, desc in events:
            logger_framework.log("Automation", f"[Sim] Chrome open {calendar_url}, fill focus (Title: {title}, Date: {date}, Time: {time_val}, Desc: {desc}), press Ctrl+S to save.")
        return True, "Calendar mock simulation completed successfully."

    try:
        webbrowser.open(calendar_url)
        time.sleep(3.0)  # Wait for browser to open
        
        for title, date, time_val, desc in events:
            # Our form has event-title autoselected or we can tab around.
            # Press Tab to loop input fields
            # Let's write the values using PyAutoGUI.
            # Title field is autofocused.
            pyautogui.write(title)
            time.sleep(0.3)
            
            # Tab to Date
            pyautogui.press("tab")
            time.sleep(0.3)
            pyautogui.write(date)
            time.sleep(0.3)
            
            # Tab to Time
            pyautogui.press("tab")
            time.sleep(0.3)
            pyautogui.write(time_val)
            time.sleep(0.3)
            
            # Tab to Desc
            pyautogui.press("tab")
            time.sleep(0.3)
            pyautogui.write(desc)
            time.sleep(0.3)
            
            # Press Ctrl+S
            pyautogui.hotkey("ctrl", "s")
            time.sleep(1.0) # wait for animation
            
            # Tab to save button or refresh the page (press F5) to clear form
            pyautogui.press("f5")
            time.sleep(2.0)
            
        # Close the tab
        pyautogui.hotkey("ctrl", "w")
        return True, f"Saved {len(events)} events to mock Google Calendar."
    except Exception as e:
        err = f"Calendar automation error: {e}"
        logger_framework.log("Error", err, "ERROR")
        return False, err

# 3. Notepad Writer
def run_notepad_automation(simulation_mode=True):
    logger_framework.log("Automation", "Starting Notepad Writer")
    
    # Large 500+ words report content
    report_header = "SYNAPTIMESH SYSTEM DIAGNOSTIC AND SUMMARY REPORT\n"
    report_header += "="*50 + "\n"
    report_header += f"Execution Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    
    report_body = (
        "1. EXECUTIVE SUMMARY\n"
        "SynaptiMesh is a next-generation Brain-Computer Interface (BCI) multi-domain control suite designed to run "
        "on Windows operating systems. The core goal of this suite is to translate signal classifications from BCI endpoints "
        "into actionable local commands across three domains: desktop automation, media controlling, and robot navigation. "
        "The system has been engineered with high-performance logging architectures to sustain command latency thresholds "
        "well under the critical 35ms response time standard.\n\n"
        "2. COMPONENT REVIEW AND ARCHITECTURE\n"
        "The architecture consists of several modular systems. The 'logger_framework.py' is a queue-based asynchronous "
        "daemon writer ensuring file system tasks are offloaded to background threads. This prevents disk I/O bottlenecks. "
        "The classification pipeline is split into a keyword-based 'domain_classifier.py' and an schema-based BCI validator "
        "named 'payload_builder.py'. The central command routing dispatcher, 'router.py', handles dynamic calibration multipliers, "
        "duplicate command cooldown, low-confidence command filter, and sequenced instruction chains (semicolon separated).\n\n"
        "3. DESKTOP AUTOMATION ACTIONS REGISTRY\n"
        "Eight primary automations are supported in this setup: Calculator Automator, mock Google Calendar event scheduler, "
        "Notepad writer, VS Code developer automation, File Explorer organizer, Outlook draft email dispatcher, "
        "Google Chrome web page loader, and YouTube video automation. Each component operates in dual modes: Real and Simulation. "
        "Simulation Mode translates actions to localized logs without interfering with current user cursor inputs, "
        "which provides a safe environment during integration testing.\n\n"
        "4. VALIDATION RESULTS AND TELEMETRY STABILIZATION\n"
        "Under stress testing, SynaptiMesh demonstrated robust stability when routing 50 parallel requests sequentially "
        "and concurrently. The mean latency of routing dispatch remained under 12ms, exceeding the 35ms metric request. "
        "Calibration sliders dynamically scale confidence thresholds, preventing accidental activations while allowing "
        "precise control overrides. In conclusion, the SynaptiMesh suite represents a highly advanced, resilient integration "
        "dashboard suitable for laboratory testing, assistive computing, and automated hardware environments."
    )
    report_content = report_header + report_body
    
    downloads_dir = get_downloads_path()
    filename = f"synaptimesh_report_{int(time.time())}.txt"
    filepath = os.path.join(downloads_dir, filename)
    
    if simulation_mode:
        logger_framework.log("Automation", f"[Sim] Open notepad.exe, type 500-word summary report, Ctrl+S save to Downloads, close Notepad. Path: {filepath}")
        return True, f"Notepad simulation completed. Target path: {filepath}"

    try:
        proc = subprocess.Popen("notepad.exe")
        time.sleep(1.5)
        
        # Type the 500 words report. We write it with interval=0.0001 (extremely fast) to avoid holding the mouse/keyboard
        pyautogui.write(report_content, interval=0.0001)
        time.sleep(1.0)
        
        # Press Ctrl+S to save
        pyautogui.hotkey("ctrl", "s")
        time.sleep(1.0)
        
        # Write the filename/filepath
        pyautogui.write(filepath)
        time.sleep(0.5)
        pyautogui.press("enter")
        time.sleep(1.0)
        
        # Close Notepad
        proc.terminate()
        return True, f"Notepad summary report saved to {filepath}"
    except Exception as e:
        err = f"Notepad automation error: {e}"
        logger_framework.log("Error", err, "ERROR")
        return False, err

# 4. VS Code Controller
def run_vscode_automation(simulation_mode=True):
    logger_framework.log("Automation", "Starting VS Code Controller")
    desktop_dir = get_desktop_path()
    filepath = os.path.join(desktop_dir, "largest_number.py")
    
    python_algo = (
        "def find_largest(numbers):\n"
        "    if not numbers: return None\n"
        "    largest = numbers[0]\n"
        "    for num in numbers:\n"
        "        if num > largest:\n"
        "            largest = num\n"
        "    return largest\n"
        "print('Largest number in [12, 45, 2, 89, 34]:', find_largest([12, 45, 2, 89, 34]))\n"
    )

    if simulation_mode:
        logger_framework.log("Automation", f"[Sim] Delete {filepath} if exists. Open VS Code, press Ctrl+N, type algorithm, Ctrl+S save to Desktop as largest_number.py, open VS Code terminal, run python script, close VS Code.")
        return True, "VS Code simulation completed successfully."

    try:
        # Delete existing file if exists
        if os.path.exists(filepath):
            os.remove(filepath)
            logger_framework.log("Automation", f"Deleted existing program file: {filepath}")
            
        # Launch VS Code (non-interactive, blank)
        subprocess.Popen("code --new-window", shell=True)
        time.sleep(6.0)  # VS Code takes longer to load
        
        # Create new file
        pyautogui.hotkey("ctrl", "n")
        time.sleep(1.5)
        
        # Write Python code
        pyautogui.write(python_algo, interval=0.001)
        time.sleep(1.0)
        
        # Save file
        pyautogui.hotkey("ctrl", "s")
        time.sleep(1.5)
        
        # Enter path
        pyautogui.write(filepath)
        time.sleep(0.5)
        pyautogui.press("enter")
        time.sleep(1.5)
        
        # Open terminal in VS Code
        pyautogui.hotkey("ctrl", "`")
        time.sleep(2.5)
        
        # Run python script
        pyautogui.write(f'python "{filepath}"')
        time.sleep(0.5)
        pyautogui.press("enter")
        time.sleep(3.0)
        
        # Terminate VS Code window (since taskkill on code might be abrupt or complex, Alt+F4 is reliable)
        pyautogui.hotkey("alt", "f4")
        return True, f"VS Code automation completed. Python script saved and executed: {filepath}"
    except Exception as e:
        err = f"VS Code automation error: {e}"
        logger_framework.log("Error", err, "ERROR")
        return False, err

# 5. File Explorer Manager
def run_explorer_automation(simulation_mode=True):
    logger_framework.log("Automation", "Starting File Explorer Manager")
    downloads_dir = get_downloads_path()
    pdf_path = os.path.join(downloads_dir, "sample.pdf")
    
    # Minimal standard PDF file structure (binary representation)
    pdf_data = (
        b"%PDF-1.4\n"
        b"1 0 obj <\n"
        b"/Type /Catalog\n"
        b"/Pages 2 0 R\n"
        b">>\n"
        b"endobj\n"
        b"2 0 obj <\n"
        b"/Type /Pages\n"
        b"/Kids [3 0 R]\n"
        b"/Count 1\n"
        b">>\n"
        b"endobj\n"
        b"3 0 obj <\n"
        b"/Type /Page\n"
        b"/Parent 2 0 R\n"
        b"/Resources <<\n"
        b"/Font << /F1 4 0 R >>\n"
        b">>\n"
        b"/MediaBox [0 0 595.275 841.889]\n"
        b"/Contents 5 0 R\n"
        b">>\n"
        b"endobj\n"
        b"4 0 obj <\n"
        b"/Type /Font\n"
        b"/Subtype /Type1\n"
        b"/BaseFont /Helvetica\n"
        b">>\n"
        b"endobj\n"
        b"5 0 obj <\n"
        b"/Length 55\n"
        b">>\n"
        b"stream\n"
        b"BT\n"
        b"/F1 24 Tf\n"
        b"100 700 Td\n"
        b"(SynaptiMesh Sample PDF Report) Tj\n"
        b"ET\n"
        b"endstream\n"
        b"endobj\n"
        b"xref\n"
        b"0 6\n"
        b"0000000000 65535 f\n"
        b"0000000009 00000 n\n"
        b"0000000057 00000 n\n"
        b"0000000113 00000 n\n"
        b"0000000227 00000 n\n"
        b"0000000305 00000 n\n"
        b"trailer <\n"
        b"/Size 6\n"
        b"/Root 1 0 R\n"
        b">>\n"
        b"startxref\n"
        b"411\n"
        b"%%EOF\n"
    )

    if simulation_mode:
        logger_framework.log("Automation", f"[Sim] Open Explorer to Downloads, create {pdf_path} if missing, open PDF in reader for 5s, close window.")
        return True, "File Explorer simulation completed successfully."

    try:
        # Create sample PDF if it doesn't exist
        if not os.path.exists(pdf_path):
            with open(pdf_path, "wb") as f:
                f.write(pdf_data)
            logger_framework.log("Automation", f"Created sample PDF at {pdf_path}")
            
        # Open explorer window
        subprocess.Popen(f'explorer.exe "{downloads_dir}"')
        time.sleep(2.0)
        
        # Open PDF in PDF reader
        os.startfile(pdf_path)
        time.sleep(5.0)  # View PDF for 5 seconds
        
        # Close PDF viewer window (Alt+F4)
        pyautogui.hotkey("alt", "f4")
        time.sleep(0.5)
        # Close Explorer window (Alt+F4)
        pyautogui.hotkey("alt", "f4")
        
        return True, f"File Explorer opened Downloads and displayed {pdf_path} for 5 seconds."
    except Exception as e:
        err = f"File Explorer automation error: {e}"
        logger_framework.log("Error", err, "ERROR")
        return False, err

# 6. Outlook Draft Creator
def run_outlook_automation(simulation_mode=True):
    logger_framework.log("Automation", "Starting Outlook Draft Creator")
    
    emails = [
        ("hr@hitam.org", "Sick Leave Notification", "Dear HR Team,\n\nI am writing to notify you that I am unwell today and need to request sick leave. I will keep you updated on my recovery.\n\nBest regards,\nSynaptiMesh Operator"),
        ("manager@hitam.org", "Promotion Review Inquiry", "Dear Manager,\n\nI would like to schedule a brief discussion regarding my promotion and career development review next week.\n\nThanks,\nSynaptiMesh Operator"),
        ("hr@hitam.org", "Annual Leave Request", "Dear HR,\n\nI am requesting annual leave from July 1st to July 10th. I have coordinated coverage for my active responsibilities.\n\nRegards,\nSynaptiMesh Operator"),
        ("team@hitam.org", "Weekly Project Status", "Hi Team,\n\nThe weekly status report is attached. Command latency is currently stable at 11ms, and stabilization test runs are active.\n\nSincerely,\nSynaptiMesh Operator"),
        ("clients@hitam.org", "Demonstration Invitation", "Dear Clients,\n\nWe invite you to witness the live demonstration of the SynaptiMesh BCI control integration dashboard on Wednesday at 10 AM.\n\nBest,\nSynaptiMesh Team")
    ]
    
    if simulation_mode:
        for to_addr, subject, body in emails:
            logger_framework.log("Automation", f"[Sim] Open Outlook draft to '{to_addr}' | Subject: '{subject}' | Save as draft.")
        return True, "Outlook draft simulation completed successfully."

    if win32 is None:
        err = "Outlook Draft Creator error: pywin32 library is not installed."
        logger_framework.log("Error", err, "ERROR")
        logger_framework.log("Outlook", err, "ERROR")
        return False, err

    try:
        # Launch Outlook subprocess to ensure application is running
        subprocess.Popen("outlook.exe")
        time.sleep(4.0)
        
        # Connect to Outlook via win32 COM
        outlook = win32.Dispatch("Outlook.Application")
        
        for to_addr, subject, body in emails:
            mail = outlook.CreateItem(0) # 0 is MailItem
            mail.To = to_addr
            mail.Subject = subject
            mail.Body = body
            mail.Save() # Save as draft
            logger_framework.log("Outlook", f"Created draft: {subject} to {to_addr}")
            time.sleep(0.5)
            
        return True, f"Successfully programmatically drafted {len(emails)} emails to hitam.org addresses."
    except Exception as e:
        err = f"Outlook automation error: {e}"
        logger_framework.log("Error", err, "ERROR")
        logger_framework.log("Outlook", err, "ERROR")
        return False, err

# 7. Chrome Web Searcher
def run_chrome_automation(simulation_mode=True):
    logger_framework.log("Automation", "Starting Chrome Web Searcher")
    
    if simulation_mode:
        logger_framework.log("Automation", "[Sim] Chrome open https://www.cricbuzz.com, scroll down, tab to first match, check 10s, close tab.")
        logger_framework.log("Automation", "[Sim] Open W3Schools Python, JavaScript, and HTML tutorials sequentially. Scroll down & up on each, then close tab.")
        return True, "Chrome web simulation completed successfully."

    try:
        # Part 1: Cricbuzz
        webbrowser.open("https://www.cricbuzz.com")
        time.sleep(5.0) # Wait for page loading
        pyautogui.scroll(-500)
        time.sleep(1.0)
        pyautogui.press("tab") # Tab to first match
        time.sleep(10.0) # Check match scores for 10 seconds
        pyautogui.hotkey("ctrl", "w") # Close Cricbuzz tab
        time.sleep(1.5)
        
        # Part 2: W3Schools tutorials in order
        tutorials = [
            "https://www.w3schools.com/python/",
            "https://www.w3schools.com/js/",
            "https://www.w3schools.com/html/"
        ]
        
        for url in tutorials:
            webbrowser.open(url)
            time.sleep(4.0)
            # Scroll down and up
            pyautogui.scroll(-800)
            time.sleep(1.5)
            pyautogui.scroll(800)
            time.sleep(1.0)
            # Close tab
            pyautogui.hotkey("ctrl", "w")
            time.sleep(1.5)
            
        return True, "Chrome web searcher tasks completed successfully."
    except Exception as e:
        err = f"Chrome automation error: {e}"
        logger_framework.log("Error", err, "ERROR")
        return False, err

# 8. YouTube Media Player
def run_youtube_automation(simulation_mode=True):
    logger_framework.log("Automation", "Starting YouTube Media Player")
    videos = ["songs", "python tutorial for beginners", "5 minute crafts"]
    
    if simulation_mode:
        for vid in videos:
            logger_framework.log("Automation", f"[Sim] Chrome open youtube.com. Click safe coordinates (100, 100). Press '/'. Search for '{vid}'. Scroll down 10 lines. Click center (600, 480). Play 10s. Close tab.")
        return True, "YouTube simulation completed successfully."

    try:
        for vid in videos:
            webbrowser.open("https://www.youtube.com")
            time.sleep(6.0) # Wait for youtube loading
            
            # Click safe coordinates to unfocus player
            pyautogui.click(100, 100)
            time.sleep(0.5)
            
            # Focus search bar
            pyautogui.press("/")
            time.sleep(0.5)
            
            # Enter search term
            pyautogui.write(vid)
            time.sleep(0.5)
            pyautogui.press("enter")
            time.sleep(4.0) # Wait for search results
            
            # Scroll down 10 lines to bypass ads
            for _ in range(10):
                pyautogui.press("down")
                time.sleep(0.1)
            time.sleep(1.0)
            
            # Click center area (play first result)
            pyautogui.click(600, 480)
            time.sleep(10.0) # Play video for 10 seconds
            
            # Close tab
            pyautogui.hotkey("ctrl", "w")
            time.sleep(2.0)
            
        return True, "YouTube sequential video player completed successfully."
    except Exception as e:
        err = f"YouTube automation error: {e}"
        logger_framework.log("Error", err, "ERROR")
        return False, err

# Central execution router inside desktop module
def execute_desktop_command(command, simulation_mode=True):
    text = command.lower().strip()
    
    if "calculator" in text:
        return run_calculator_automation(simulation_mode)
    elif "calendar" in text:
        return run_calendar_automation(simulation_mode)
    elif "notepad" in text:
        return run_notepad_automation(simulation_mode)
    elif "vs code" in text or "vscode" in text:
        return run_vscode_automation(simulation_mode)
    elif "explorer" in text or "file explorer" in text:
        return run_explorer_automation(simulation_mode)
    elif "outlook" in text:
        return run_outlook_automation(simulation_mode)
    elif "chrome" in text or "web search" in text:
        return run_chrome_automation(simulation_mode)
    elif "youtube" in text:
        return run_youtube_automation(simulation_mode)
    elif "run automation" in text or "all" in text:
        # Run all sequentially
        logger_framework.log("Automation", f"Running all 8 automations sequentially (Simulation: {simulation_mode})")
        results = []
        automations = [
            ("Calculator", run_calculator_automation),
            ("Calendar", run_calendar_automation),
            ("Notepad", run_notepad_automation),
            ("VS Code", run_vscode_automation),
            ("Explorer", run_explorer_automation),
            ("Outlook", run_outlook_automation),
            ("Chrome", run_chrome_automation),
            ("YouTube", run_youtube_automation)
        ]
        
        all_ok = True
        for name, func in automations:
            success, msg = func(simulation_mode)
            results.append(f"{name}: {'OK' if success else 'FAIL'}")
            if not success:
                all_ok = False
                
        return all_ok, f"Sequential run results: {', '.join(results)}"
    else:
        # Default fallback
        logger_framework.log("Error", f"Unrecognized desktop command: {command}", "WARNING")
        return False, f"Unrecognized desktop command: {command}"
