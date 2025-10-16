import os
import time
import subprocess
from text_to_audio import text_to_speech_file

# --- Setup Paths ---
BASE_UPLOAD_DIR = os.path.abspath("user_upload")
REELS_DIR = os.path.abspath("static/reels")
DONE_FILE = "done.txt"

# --- Ensure Directories Exist ---
os.makedirs(BASE_UPLOAD_DIR, exist_ok=True)
os.makedirs(REELS_DIR, exist_ok=True)
if not os.path.exists(DONE_FILE):
    open(DONE_FILE, "w").close()

print(f"✅ Watching folder: {BASE_UPLOAD_DIR}")
print(f"✅ Reels will be saved in: {REELS_DIR}")
print("🔁 Waiting for new uploads...\n")

# --- Convert Text to Audio ---
def text_to_audio(folder):
    try:
        desc_path = os.path.join(BASE_UPLOAD_DIR, folder, "desc.txt")
        print(f"🗂️ Reading text from: {desc_path}")

        if not os.path.exists(desc_path):
            print(f"⚠️ Skipping {folder} (desc.txt not found)")
            return False

        with open(desc_path, encoding="utf-8") as f:
            text = f.read().strip()
        if not text:
            print(f"⚠️ desc.txt is empty in {folder}")
            return False

        text_to_speech_file(text, folder)
        print(f"✅ Audio created for {folder}")
        return True
    except Exception as e:
        print(f"❌ TTS failed for {folder}: {e}")
        return False


# --- Create Reel with FFmpeg ---
def create_reel(folder):
    try:
        input_txt = os.path.join(BASE_UPLOAD_DIR, folder, "input.txt")
        audio_file = os.path.join(BASE_UPLOAD_DIR, folder, "audio.mp3")
        output_file = os.path.join(REELS_DIR, f"{folder}.mp4")

        if not os.path.exists(input_txt):
            print(f"⚠️ input.txt missing in {folder}")
            return False
        if not os.path.exists(audio_file):
            print(f"⚠️ audio.mp3 missing in {folder}")
            return False

        command = f'''ffmpeg -f concat -safe 0 -i "{input_txt}" \
-i "{audio_file}" \
-vf "scale=w=1080:h=1920:force_original_aspect_ratio=decrease,\
pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black" \
-c:v libx264 -c:a aac -shortest -r 30 -pix_fmt yuv420p \
"{output_file}"'''

        print(f"🎬 Creating reel for {folder}...")
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Reel created: {output_file}")
            return True
        else:
            print(f"❌ FFmpeg failed for {folder}: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Reel creation error for {folder}: {e}")
        return False


# --- Main Loop ---
if __name__ == "__main__":
    while True:
        print("🔄 Processing queue...")
        with open(DONE_FILE, "r") as f:
            done_folders = [line.strip() for line in f.readlines()]

        folders = [f for f in os.listdir(BASE_UPLOAD_DIR)
                   if os.path.isdir(os.path.join(BASE_UPLOAD_DIR, f))]

        for folder in folders:
            if folder not in done_folders:
                print(f"\n🚀 Starting process for folder: {folder}")
                if text_to_audio(folder) and create_reel(folder):
                    with open(DONE_FILE, "a") as f:
                        f.write(folder + "\n")
                else:
                    print(f"⚠️ Skipping {folder} due to errors.")
        print("⏳ Waiting 4 seconds before next scan...\n")
        time.sleep(4)
