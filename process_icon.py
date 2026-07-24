from PIL import Image

input_path = r"C:\Users\KTROOM\Desktop\image_2026-07-24_22-28-52.png"
output_ico_path = r"E:\all\Web4.0\mycelium\mycelium.ico"
output_png_path = r"E:\all\Web4.0\mycelium_web\favicon.png"

try:
    img = Image.open(input_path).convert("RGBA")
    datas = img.getdata()

    # Make white background transparent
    newData = []
    for item in datas:
        if item[0] > 240 and item[1] > 240 and item[2] > 240:
            newData.append((255, 255, 255, 0))
        else:
            newData.append(item)

    img.putdata(newData)

    # Crop to content
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    # Make square with padding
    width, height = img.size
    max_dim = max(width, height)
    padded_dim = int(max_dim * 1.1)

    square_img = Image.new("RGBA", (padded_dim, padded_dim), (0, 0, 0, 0))
    offset_x = (padded_dim - width) // 2
    offset_y = (padded_dim - height) // 2
    square_img.paste(img, (offset_x, offset_y))

    # Save
    icon_sizes = [(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)]
    square_img.save(output_ico_path, format="ICO", sizes=icon_sizes)
    square_img.save(output_png_path, format="PNG")
    print("Success")
except Exception as e:
    print(f"Error: {e}")
