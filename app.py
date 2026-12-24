from flask import Flask , render_template , request
from werkzeug.exceptions import RequestEntityTooLarge
from PIL import Image, ImageEnhance, ImageOps, UnidentifiedImageError
from converter import grayscale, resize_image, convert_to_ascii
from io import BytesIO
from flask import send_file
import base64
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "jfif","webp","gif","bmp"}
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
app = Flask(__name__)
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
     image = request.files["image"]
     if image.filename == "":
         return render_template("index.html", error="No file selected")
     if not allowed_file(image.filename):
          return render_template("index.html", error="Only PNG, JPEG, JFIF, WEBP, GIF, and BMP images are allowed")
     character_set = request.form.get("character_set", "default")

     ascii_styles = {
         "default": "@%#*+=-:. ",
         "simple": "@#:. ",
         "detailed": "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/|()1{}[]?-_+~<>i!lI;:,\"^` ",
         "block": "█▓▒░ ",
         "symbol": "◆◇●○■□▲△ "
     }
     try:
          img = Image.open(image)
          grayimage = grayscale(img)
          smallimage = resize_image(grayimage)
          ascii_chars=ascii_styles.get(character_set,ascii_styles["default"])
          asciiimage = convert_to_ascii(smallimage , ascii_chars)
     except UnidentifiedImageError:
          return render_template("index.html", error="Invalid image file")
     except OSError:
          return render_template("index.html", error="Unable to process this image")
     image.seek(0)
     image_data = base64.b64encode(image.read()).decode("utf-8")
    #  asciifile=BytesIO()
    #  asciifile.write(asciiimage.encode("utf-8"))
    #  asciifile.seek(0)
     return render_template("index.html", result=asciiimage,image_data=image_data, image_mimetype=image.mimetype)

@app.route("/download", methods=["POST"])
def download():
     asciiimage = request.form["asciiimage"]
     asciifile=BytesIO(asciiimage.encode("utf-8"))
     asciifile.seek(0)
     return send_file(asciifile,mimetype="text/plain",as_attachment=True, download_name="ASCII_ART.txt")
    
if __name__ == "__main__":
    app.run(debug=True)