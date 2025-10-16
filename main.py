from flask import Flask, render_template, request, redirect, url_for, jsonify
import uuid
from werkzeug.utils import secure_filename
from ai_script import generate_reel_script
import os



UPLOAD_FOLDER = 'user_upload'
REELS_FOLDER = 'static/reels'  # Folder where reels are stored
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Home page
@app.route("/")
def home():
    return render_template("index.html")

# Create reel
@app.route("/create", methods=["GET", "POST"])
def create():
    myid = uuid.uuid1()
    if request.method == "POST":
        rec_id = request.form.get("uuid")
        desc = request.form.get("text")
        input_files = []

        # Save uploaded images
        for key, file in request.files.items():
            if file:
                filename = secure_filename(file.filename)
                folder_path = os.path.join(app.config['UPLOAD_FOLDER'], rec_id)
                os.makedirs(folder_path, exist_ok=True)
                file.save(os.path.join(folder_path, filename))
                input_files.append(filename)

        # Save description (UTF-8 for Hindi & others)
        with open(os.path.join(app.config['UPLOAD_FOLDER'], rec_id, "desc.txt"), "w", encoding="utf-8") as f:
            f.write(desc)

        # Build FFmpeg input.txt
        input_txt_path = os.path.join(app.config['UPLOAD_FOLDER'], rec_id, "input.txt")
        with open(input_txt_path, "w", encoding="utf-8") as f:
            for fl in input_files:
                abs_path = os.path.abspath(os.path.join(app.config['UPLOAD_FOLDER'], rec_id, fl))
                f.write(f"file '{abs_path}'\n")
                f.write("duration 5\n")
 # Show each image for 5 seconds

    return render_template("create.html", myid=myid)

# Generate Script

@app.route("/generate_script_api", methods=["POST"])
def generate_script_api():
    data = request.get_json()
    topic = data.get("topic")
    from ai_script import generate_reel_script
    script = generate_reel_script(topic)
    return jsonify({"script": script})

# Gallery page
@app.route("/gallery")
def gallery():
    if not os.path.exists(REELS_FOLDER):
        os.makedirs(REELS_FOLDER)
    reels = os.listdir(REELS_FOLDER)
    return render_template("gallery.html", reels=reels)

# Delete a reel
@app.route("/delete/<reel_name>", methods=["POST"])
def delete_reel(reel_name):
    reel_path = os.path.join(REELS_FOLDER, reel_name)
    if os.path.exists(reel_path):
        try:
            os.remove(reel_path)
        except Exception as e:
            print(f"Error deleting {reel_name}: {e}")
    return redirect(url_for("gallery"))

if __name__ == "__main__":
    app.run(debug=True)

