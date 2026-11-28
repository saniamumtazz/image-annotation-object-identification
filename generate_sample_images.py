"""
Creates 3 simple practice images (cars, people, bus, bicycle, motorcycle)
inside the 'sample_images' folder, so you can test the annotation app
without downloading anything.

Run it with:   python generate_sample_images.py
"""

import os
from PIL import Image, ImageDraw

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_images")
os.makedirs(OUTPUT_DIR, exist_ok=True)

WIDTH, HEIGHT = 800, 500


def new_scene():
    """Sky + pavement + road with lane markings."""
    image = Image.new("RGB", (WIDTH, HEIGHT), (135, 206, 235))
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 290, WIDTH, 320], fill=(170, 170, 170))   # pavement
    draw.rectangle([0, 320, WIDTH, HEIGHT], fill=(80, 80, 80))   # road
    for x in range(0, WIDTH, 120):
        draw.rectangle([x, 420, x + 60, 428], fill=(240, 240, 240))
    return image, draw


def draw_car(draw, x, y, color):
    draw.rectangle([x + 30, y - 30, x + 120, y], fill=color)           # roof
    draw.rectangle([x, y, x + 160, y + 50], fill=color)                # body
    for wheel_x in (x + 35, x + 125):
        draw.ellipse([wheel_x - 18, y + 35, wheel_x + 18, y + 71], fill=(20, 20, 20))


def draw_bus(draw, x, y):
    draw.rectangle([x, y, x + 260, y + 90], fill=(230, 160, 20))
    for window_x in range(x + 15, x + 240, 45):
        draw.rectangle([window_x, y + 12, window_x + 32, y + 40], fill=(200, 230, 250))
    for wheel_x in (x + 55, x + 205):
        draw.ellipse([wheel_x - 20, y + 70, wheel_x + 20, y + 110], fill=(20, 20, 20))


def draw_person(draw, x, y, shirt):
    draw.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(240, 200, 160))   # head
    draw.rectangle([x - 14, y + 12, x + 14, y + 65], fill=shirt)           # body
    draw.line([x - 8, y + 65, x - 8, y + 110], fill=(40, 40, 120), width=8)  # legs
    draw.line([x + 8, y + 65, x + 8, y + 110], fill=(40, 40, 120), width=8)


def draw_bicycle(draw, x, y):
    for wheel_x in (x, x + 60):
        draw.ellipse([wheel_x - 22, y - 22, wheel_x + 22, y + 22], outline=(0, 0, 0), width=4)
    draw.line([x, y, x + 30, y - 35, x + 60, y], fill=(200, 30, 30), width=4)   # frame
    draw.line([x + 30, y - 35, x + 45, y - 45], fill=(0, 0, 0), width=4)        # handle


def draw_motorcycle(draw, x, y):
    for wheel_x in (x, x + 70):
        draw.ellipse([wheel_x - 20, y - 20, wheel_x + 20, y + 20], fill=(20, 20, 20))
    draw.rectangle([x + 15, y - 35, x + 60, y - 10], fill=(160, 30, 160))       # body
    draw.line([x + 60, y - 35, x + 75, y - 50], fill=(0, 0, 0), width=5)        # handle


# ---- Image 1: two cars and a person -----------------------------------------
image, draw = new_scene()
draw_car(draw, 80, 360, (200, 40, 40))
draw_car(draw, 420, 360, (40, 90, 200))
draw_person(draw, 680, 215, (60, 160, 90))
image.save(os.path.join(OUTPUT_DIR, "street_scene_1.png"))

# ---- Image 2: bus, bicycle and two people -----------------------------------
image, draw = new_scene()
draw_bus(draw, 60, 335)
draw_bicycle(draw, 470, 385)
draw_person(draw, 600, 210, (200, 90, 40))
draw_person(draw, 700, 210, (120, 60, 160))
image.save(os.path.join(OUTPUT_DIR, "street_scene_2.png"))

# ---- Image 3: motorcycle, car and person ------------------------------------
image, draw = new_scene()
draw_motorcycle(draw, 120, 395)
draw_car(draw, 380, 360, (240, 200, 40))
draw_person(draw, 640, 215, (40, 120, 200))
image.save(os.path.join(OUTPUT_DIR, "street_scene_3.png"))

print(f"Done! 3 sample images created in: {OUTPUT_DIR}")
