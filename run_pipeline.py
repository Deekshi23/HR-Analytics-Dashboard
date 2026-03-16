import subprocess
import os
import sys

# ── Configuration
BASE_DIR = r"c:\Users\LENOVO\Desktop\Hr project\HR_Analytics_Dashboard"
SCRIPTS = [
    os.path.join(BASE_DIR, "python", "data_pipeline.py"),
    os.path.join(BASE_DIR, "python", "eda_analysis.py"),
    os.path.join(BASE_DIR, "sql", "sql_analysis.py"),
    os.path.join(BASE_DIR, "python", "export_to_json.py")
]

def run_script(script_path):
    print(f"Running {os.path.basename(script_path)}")
    try:
        # Run and capture output
        subprocess.run([sys.executable, script_path], check=True, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        print("Success")
        return True
    except subprocess.CalledProcessError as e:
        print(f"FAILED: {os.path.basename(script_path)}")
        # Log error to file
        with open("pipeline_error.log", "a", encoding='utf-8') as f:
            f.write(f"\n--- Error in {script_path} ---\n")
            f.write(e.stderr if e.stderr else "No stderr")
            f.write(e.stdout if e.stdout else "No stdout")
        return False
    except Exception as ex:
        print(f"CRITICAL ERROR: {ex}")
        return False

def main():
    print("HR Analytics Pipeline Start")
    if os.path.exists("pipeline_error.log"):
        os.remove("pipeline_error.log")
        
    for script in SCRIPTS:
        if not run_script(script):
            print("Check pipeline_error.log")
            sys.exit(1)
            
    print("All Stages Complete")

if __name__ == "__main__":
    main()
