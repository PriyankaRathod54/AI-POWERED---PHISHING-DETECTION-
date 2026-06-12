from PIL import Image, ImageDraw
import os

# Create the static directory if it doesn't exist
os.makedirs('static', exist_ok=True)

# Create a new image with a dark blue background
width, height = 1920, 1080
img = Image.new('RGB', (width, height), color='#0a192f')
draw = ImageDraw.Draw(img)

# Add a simple pattern
for x in range(0, width, 40):
    for y in range(0, height, 40):
        if (x + y) % 80 == 0:
            draw.point((x, y), fill='#112240')

# Save the image
img.save('static/cyber-bg.jpg', 'JPEG', quality=90)
