#!/usr/bin/env python3
"""
Launch script for the AI CSV Column Matching Tool
"""

import subprocess
import sys
import os

def main():
    print("AI CSV Column Matching Tool")
    print("="*30)
    print("Starting the Streamlit web interface...")
    print("\nTo use the tool:")
    print("1. Make sure you're in the project directory")
    print("2. Run this command: python -m streamlit run main.py")
    print("3. Open your browser to the URL shown in the terminal")
    print("4. Upload two CSV files and click 'Find AI Column Matches'")
    print("5. Use the manual matching interface for any unmatched columns")
    print("6. Click 'Generate Merged Output' to create the final files")
    
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        # Directly run the Streamlit app
        subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py"])
    else:
        print("\nTo run the app now, execute:")
        print("python run_app.py run")

if __name__ == "__main__":
    main()