import sys
import subprocess
import os

def run_streamlit_app():
    """Run the Streamlit app using subprocess to avoid import issues"""
    import streamlit.web.cli as stcli
    
    # Get the directory of the executable
    exe_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(__file__)
    
    # Path to main.py (in the same directory as the executable)
    main_py_path = os.path.join(exe_dir, "main.py")
    
    # Prepare command arguments for streamlit
    sys.argv = ["streamlit", "run", main_py_path, "--server.port", "8501", "--server.headless", "false"]
    
    # Run streamlit
    sys.exit(stcli.main())

if __name__ == "__main__":
    run_streamlit_app()