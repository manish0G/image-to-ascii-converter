from PIL import Image
from PIL import ImageEnhance
from PIL import ImageOps
from PIL import UnidentifiedImageError

"""-------------------image loading-------------------"""
def image_load():
    while True:
        input_image = input("Enter the path of the image: ")

        try:
            img = Image.open(input_image)
            break

        except FileNotFoundError:
            print("File not found! Try again.")

        except UnidentifiedImageError:
            print("Invalid image! Try again.")

        except PermissionError:
            print("Permission denied! Try again.")

        except Exception as e:
            print("Unexpected error:", e)
    return img


"""-------------------grayscale-------------------"""
def grayscale(img):
    grayimage = img.convert('L')
    enhancer = ImageEnhance.Contrast(grayimage)
    grayimage = enhancer.enhance(2.5)
    grayimage = ImageOps.equalize(grayimage)
    return grayimage


"""-------------------resizing of image-------------------"""
def resize_image(grayimage):
    width, height = grayimage.size
    if(height>width):
        new_height=200
        new_width = int((new_height * width / height)*2)
    else:
        new_width=200
        new_height = int((new_width * height / width)*0.5)

    smallimage = grayimage.resize((new_width, new_height),Image.Resampling.LANCZOS)
    return smallimage


"""-------------------pixel to character-------------------"""
def convert_to_ascii(smallimage, ascii_chars="@%#*+=-:. "):
    length = len(ascii_chars)
    asciiimage = ""
    for i in range(smallimage.height):
        for j in range(smallimage.width):
            gray=smallimage.getpixel((j,i))
            index = int(gray / 255 * (length - 1))
            asciiimage += ascii_chars[index]
        asciiimage += "\n"
    return asciiimage


"""-------------------save ascii-------------------"""
def save_ascii(asciiimage):
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(asciiimage)


"""-------------------main-------------------"""
if __name__ == "__main__":
    img = image_load()
    grayimage = grayscale(img)
    smallimage = resize_image(grayimage)
    asciiimage = convert_to_ascii(smallimage)
    save_ascii(asciiimage)