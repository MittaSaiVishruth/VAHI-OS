import os
import sys

# Python 3.14 Compatibility Patch: Disable google._upb to force pure-Python Protobuf fallback
sys.modules['google._upb._message'] = None
sys.modules['google._upb'] = None

from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# App settings
PORT = int(os.getenv("PORT", 8000))
DATABASE_PATH = os.getenv("DATABASE_PATH", "vahi_memory.db")
ARTIFACTS_DIR = os.getenv("ARTIFACTS_DIR", "artifacts")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
SIMULATION_MODE = os.getenv("SIMULATION_MODE", "").lower() == "true" or not GEMINI_API_KEY

# Configure the Gemini API if key is provided and not in simulation mode
if GEMINI_API_KEY and not SIMULATION_MODE:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        print(f"[Config] Gemini API configured successfully with model: {GEMINI_MODEL}")
    except Exception as e:
        print(f"[Config] Failed to configure Gemini: {e}. Switching to Simulation Mode.")
        SIMULATION_MODE = True
else:
    print("[Config] No Gemini API Key found or Simulation Mode active. System running in Simulation Mode.")

def get_gemini_model():
    """Returns initialized generative model or None if in simulation mode."""
    if SIMULATION_MODE:
        return None
    try:
        return genai.GenerativeModel(GEMINI_MODEL)
    except Exception as e:
        print(f"[Config] Error getting Gemini model: {e}")
        return None
