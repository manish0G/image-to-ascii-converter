from flask import Flask , render_template , request,session
from werkzeug.exceptions import RequestEntityTooLarge
from PIL import Image, ImageEnhance, ImageOps, UnidentifiedImageError
from converter import grayscale, resize_image, convert_to_ascii
from io import BytesIO
from flask import send_file
import base64
import os ,uuid
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "jfif","webp","gif","bmp"}
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
app = Flask(__name__)
app.secret_key = "your-secret-key"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
@app.errorhandler(RequestEntityTooLarge)
def file_too_large(error):
    return render_template(
        "index.html",
        error="Image is too large! Please upload an image under 20 MB"
    ), 413

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload",methods=["POST"])
def upload():
     image = request.files.get("image")

     if image and image.filename:
         if not allowed_file(image.filename):
             return render_template("index.html", error="Unsupported image format")
         old_image_path = session.get("image_path")
         if old_image_path and os.path.exists(old_image_path):
               os.remove(old_image_path)
         image_id = str(uuid.uuid4())
         extension = image.filename.rsplit(".", 1)[1].lower()
         image_path = os.path.join(UPLOAD_FOLDER, image_id + "." + extension)

         image.save(image_path)
         session["image_path"] = image_path

     else:
         image_path = session.get("image_path")

         if not image_path or not os.path.exists(image_path):
             return render_template("index.html", error="Please upload an image first")    

     character_set = request.form.get("character_set", "default")

     ascii_styles = {
         "default": "@%#*+=-:. ",
         "simple": "@#:. ",
         "detailed": "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/|()1{}[]?-_+~<>i!lI;:,\"^` ",
         "block": "█▓▒░ ",
         "symbol": "◆◇●○■□▲△ "
     }
     try:
          img = Image.open(image_path)
          grayimage = grayscale(img)
          smallimage = resize_image(grayimage)
          ascii_chars=ascii_styles.get(character_set,ascii_styles["default"])
          asciiimage = convert_to_ascii(smallimage , ascii_chars)
     except UnidentifiedImageError:
          return render_template("index.html", error="Invalid image file")
     except OSError:
          return render_template("index.html", error="Unable to process this image")
    
     with open(image_path, "rb") as image_file:
          image_data = base64.b64encode(image_file.read()).decode("utf-8")
     image_mimetype = Image.open(image_path).get_format_mimetype()
    
     return render_template("index.html", result=asciiimage,image_data=image_data, image_mimetype=image_mimetype)

@app.route("/download", methods=["POST"])
def download():
     asciiimage = request.form["asciiimage"]
     asciifile=BytesIO(asciiimage.encode("utf-8"))
     asciifile.seek(0)
     return send_file(asciifile,mimetype="text/plain",as_attachment=True, download_name="ASCII_ART.txt")
    
if __name__ == "__main__":
    app.run(debug=True)