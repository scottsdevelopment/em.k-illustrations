import os
from PIL import Image, ImageOps

def process_logo(input_path, output_path, threshold=240):
    if not os.path.exists(input_path):
        print(f"Error: {input_path} does not exist.")
        return

    img = Image.open(input_path).convert("RGBA")
    
    # Create the alpha channel (anti-aliased mapping based on luminance)
    # Convert to grayscale first
    gray = img.convert("L")
    # Invert so black lines become 255 (opaque) and white background becomes 0 (transparent)
    alpha = ImageOps.invert(gray)
    
    pixels = img.load()
    alpha_pixels = alpha.load()
    width, height = img.size
    
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            a_val = alpha_pixels[x, y]
            
            # If it's a solid white background pixel
            if r > threshold and g > threshold and b > threshold:
                pixels[x, y] = (255, 255, 255, 0)
            else:
                # Anti-aliasing recovery:
                # The original color was blended against a white background.
                # To prevent a "white fringe/halo" along the edges when layered over other colors,
                # we un-premultiply the color by removing the white influence.
                if 0 < a_val < 255:
                    factor = a_val / 255.0
                    # C = (O - 255*(1 - factor)) / factor
                    new_r = max(0, min(255, int((r - 255 * (1 - factor)) / factor)))
                    new_g = max(0, min(255, int((g - 255 * (1 - factor)) / factor)))
                    new_b = max(0, min(255, int((b - 255 * (1 - factor)) / factor)))
                    pixels[x, y] = (new_r, new_g, new_b, a_val)
                else:
                    pixels[x, y] = (r, g, b, a_val)
                    
    # getbbox() finds the bounding box of non-zero alpha (cropping all excess transparency)
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
        
    img.save(output_path, "PNG")
    print(f"Successfully processed logo. Saved transparent, anti-aliased cropped image to: {output_path}")

if __name__ == "__main__":
    # If using the user's specific uploaded logo (assume standard name here)
    input_file = "assets/emk_logo_1776381317897.png" 
    output_file = "assets/emk_logo_transparent.png"
    
    process_logo(input_file, output_file)
