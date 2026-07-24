from PIL import Image

# Відкриваємо згенеровану картинку
img = Image.open(r"C:\Users\KTROOM\.gemini\antigravity\brain\1250877e-fd7e-46c0-8edc-493b03449a8b\mycelium_icon_1784920981889.jpg")

# Конвертуємо в ICO з різними розмірами
icon_sizes = [(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)]
img.save(r"E:\all\Web4.0\mycelium\mycelium.ico", format="ICO", sizes=icon_sizes)
print("Icon successfully created at E:\\all\\Web4.0\\mycelium\\mycelium.ico")
