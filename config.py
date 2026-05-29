import os
import sys

IGNORE_DIRS = {".git", "zig-cache", "zig-out"}
IGNORE_EXTS = {".png", ".jpg", ".obj", ".gltf", ".bin"}

HISTORY_FILE = "docs/.mentor_chat.json"
MTIMES_FILE = "docs/.mentor_mtimes.json"
MAX_HISTORY_TURNS = 30  # Reset conversation after 30 messages to avoid context bloat


def load_environment():
    env_path = os.path.join(os.path.dirname(__file__), ".env")

    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if line.strip().startswith("GEMINI_API_KEY="):
                    # Extract the key and strip away any quotes
                    key = line.strip().split("=", 1)[1].strip("\"'")
                    os.environ["GEMINI_API_KEY"] = key

    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        print("# ❌ API KEY MISSING")
        print(
            "Could not find GEMINI_API_KEY. Please ensure your `.env` file exists in the AI-code-mentor root."
        )
        sys.exit(1)

    return api_key
