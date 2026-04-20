from dotenv import load_dotenv
import os

load_dotenv()

def test_env():
    print("Testing environment variables...")
    required_vars = ["GEMINI_API_KEY", "SOUNDON_EMAIL", "SOUNDON_PASSWORD", "SOUNDON_PODCAST_ID"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Missing environment variables: {', '.join(missing_vars)}")
    else:
        print("All required environment variables are set.")

    print("\nGEMINI_API_KEY:", os.getenv("GEMINI_API_KEY"))
    print("SOUNDON_EMAIL:", os.getenv("SOUNDON_EMAIL"))
    print("SOUNDON_PASSWORD:", os.getenv("SOUNDON_PASSWORD"))
    print("SOUNDON_PODCAST_ID:", os.getenv("SOUNDON_PODCAST_ID"))