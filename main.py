import sys
import os
from streamlit.web import cli as stcli

def main():
    """
    Entry point for the application.
    Runs the Streamlit app.
    """
    app_path = os.path.join(os.path.dirname(__file__), "src", "physics_sim", "app.py")
    
    # Add src to sys.path so that physics_sim can be imported
    sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

    # We need to simulate the command line arguments for streamlit
    sys.argv = ["streamlit", "run", app_path]
    
    sys.exit(stcli.main())

if __name__ == "__main__":
    main()
