import os
import subprocess
import sys

def run_cmd(cmd, workdir):
    try:
        # Using shell=True to handle the source/export patterns easily
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=workdir)
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, "", str(e)

def main():
    workdir = os.path.abspath("./")
    print(f"--- Environment Diagnostic Tool ---")
    print(f"Working Directory: {workdir}\n")

    results = []

    # 1. Python Interpreter Check
    print("Checking Python interpreter...")
    rc, out, err = run_cmd("python -c 'import sys; print(sys.version)'", workdir)
    if rc == 0:
        results.append(("Python Interpreter works", "✅"))
    else:
        results.append(("Python Interpreter works", f"❌ ({err.strip() or out.strip()})"))

    # 2. VENV Integrity Check (FastAPI/Uvicorn)
    print("Checking VENV imports...")
    rc, out, err = run_cmd("source venv/bin/activate && python -c 'import fastapi; import uvicorn; print(\"OK\")'", workdir)
    if rc == 0:
        results.append(("VENV (FastAPI/Uvicorn) imports", "✅"))
    else:
        results.append(("VENV (FastAPI/Uvicorn) imports", f"❌ ({err.strip() or out.strip()})"))

    # 3. Shared Library Check (ldd)
    print("Checking shared library links...")
    # We check the python binary in the venv
    rc, out, err = run_cmd("ldd venv/bin/python | grep 'not found'", workdir)
    if rc != 0: # If grep finds nothing, it means no "not found" entries
        results.append(("Shared Library Links (ldd)", "✅"))
    else:
        results.append(("Shared Library Links (ldd)", f"❌ (Missing libs found:\n{out})"))

    # 4. Uvicorn Startup Test (Minimal)
    print("Checking Uvicorn startup...")
    # We use a timeout to prevent hanging, but we want to see if it even starts the loop
    rc, out, err = run_cmd("source venv/bin/activate && uvicorn --version", workdir)
    if rc == 0:
        results.append(("Uvicorn CLI execution", "✅"))
    else:
        results.append(("Uvicorn CLI execution", f"❌ ({err.strip() or out.strip()})"))

    # 5. System Call Trace (The Smoking Gun)
    print("Running strace on a minimal Python call...")
    # We try to run a simple command through strace to see if the process itself is stable
    rc, out, err = run_cmd("source venv/bin/activate && strace -e trace=execve python -c 'print(\"hi\")'", workdir)
    if rc == 0:
        results.append(("System Call Trace (strace)", "✅"))
    else:
        results.append(("System Call Trace (strace)", f"❌ ({err.strip() or out.strip()})"))

    # Final Report
    print("\n" + "="*30)
    print("      DIAGNOSTIC REPORT")
    print("="*30)
    for task, status in results:
        print(f"{task:<30} {status}")
    print("="*30)

if __name__ == "__main__":
    main()
