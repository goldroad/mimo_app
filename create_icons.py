#!/usr/bin/env python3
"""
Create simple icons for MiMo AI app
Copyright: 八方网域-无涯
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, output_path):
    """Create a simple icon with MiMo text"""
    # Create image with purple gradient background
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw purple gradient circle
    for i in range(size // 2, 0, -1):
        r = int(139 + (167 - 139) * (1 - i / (size // 2)))
        g = int(92 + (139 - 92) * (1 - i / (size // 2)))
        b = int(246 + (246 - 246) * (1 - i / (size // 2)))
        alpha = 255
        draw.ellipse(
            [size // 2 - i, size // 2 - i, size // 2 + i, size // 2 + i],
            fill=(r, g, b, alpha)
        )
    
    # Draw text
    try:
        font_size = size // 3
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    text = "Mi"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) // 2
    y = (size - text_height) // 2 - bbox[1]
    
    draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
    
    img.save(output_path)
    print(f"Created: {output_path}")

def create_ico(sizes, output_path):
    """Create ICO file with multiple sizes"""
    images = []
    for size in sizes:
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Draw purple circle
        for i in range(size // 2, 0, -1):
            r = int(139 + (167 - 139) * (1 - i / (size // 2)))
            g = int(92 + (139 - 92) * (1 - i / (size // 2)))
            b = int(246 + (246 - 246) * (1 - i / (size // 2)))
            draw.ellipse(
                [size // 2 - i, size // 2 - i, size // 2 + i, size // 2 + i],
                fill=(r, g, b, 255)
            )
        
        # Draw text
        try:
            font_size = size // 3
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()
        
        text = "Mi"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size - text_width) // 2
        y = (size - text_height) // 2 - bbox[1]
        
        draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
        images.append(img)
    
    # Save as ICO
    if images:
        images[0].save(output_path, format='ICO', sizes=[(img.width, img.height) for img in images], append_images=images[1:])
        print(f"Created: {output_path}")

if __name__ == "__main__":
    icons_dir = "d:\\dev_project\\ai\\mimo_ability\\mimo-app\\src-tauri\\icons"
    os.makedirs(icons_dir, exist_ok=True)
    
    # Create PNG icons
    create_icon(32, os.path.join(icons_dir, "32x32.png"))
    create_icon(128, os.path.join(icons_dir, "128x128.png"))
    create_icon(256, os.path.join(icons_dir, "128x128@2x.png"))
    
    # Create ICO
    create_ico([16, 32, 48, 64, 128, 256], os.path.join(icons_dir, "icon.ico"))
    
    print("All icons created!")