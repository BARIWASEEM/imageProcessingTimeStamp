from PIL import Image, ImageDraw, ImageFont
from datetime import datetime, timedelta
import os
import random
import subprocess

# List of possible locations
LOCATIONS = [
    "309 Adelaide St W Rd\nToronto ON M5V 1P8\nCanada",
    "342 Adelaide St W Rd\nToronto ON M5V 1P8\nCanada",
    "18 Widmer St Rd\nToronto ON M5V 2E7\nCanada",
    "48 Widmer Street Rd\nToronto ON M5V 2E7\nCanada",
    "8 Widmer Street Rd\nToronto ON M5V 2E7\nCanada",
    "27 Widmer St Rd\nToronto ON M5V 2E7\nCanada",
    "313 Adelaide St W Rd\nToronto ON M5V 1P8\nCanada",
    "309 Adelaide St W Rd\nToronto ON M5V 1P8\nCanada",
    "20 Widmer St Rd\nToronto ON M5V 1P8\nCanada",
    "438 King Street West \nOld Toronto \nToronto\nOntario",
]

def set_creation_date(file_path, timestamp):
    try:
        import pywintypes
        import win32file
        win_time = pywintypes.Time(timestamp)
        handle = win32file.CreateFile(
            file_path,
            win32file.GENERIC_WRITE,
            win32file.FILE_SHARE_READ | win32file.FILE_SHARE_WRITE,
            None,
            win32file.OPEN_EXISTING,
            win32file.FILE_ATTRIBUTE_NORMAL,
            None
        )
        win32file.SetFileTime(handle, win_time, win_time, win_time)
        handle.close()
    except ImportError:
        powershell_timestamp = datetime.fromtimestamp(timestamp).strftime("%m/%d/%Y %H:%M:%S")
        subprocess.run([
            "powershell", 
            "-Command", 
            f"(Get-Item '{file_path}').CreationTime = '{powershell_timestamp}'"
        ], shell=True)

def process_hourly_batches(input_folder, output_folder, name_file_path, start_time_str, duration_hours):
    # Read the starting name from the name file
    with open(name_file_path, 'r') as f:
        current_name = f.read().strip()
    
    base_name, current_number = current_name.rsplit('_', 1)
    current_number = int(current_number)
    
    # Parse the initial timestamp
    current_time = datetime.strptime(start_time_str, "%b %d, %Y at %I:%M:%S %p")
    
    # Get list of all images once
    image_files = [f for f in os.listdir(input_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    for hour in range(duration_hours):
        # Create folder for current hour
        hour_folder_name = f"{current_time.hour:02d}{'am' if current_time.hour < 12 else 'pm'}"
        final_output_folder = os.path.join(output_folder, hour_folder_name)
        os.makedirs(final_output_folder, exist_ok=True)
        
        # Reset to start of hour (minute 0, second 0)
        current_time = current_time.replace(minute=0, second=0)
        
        # Process each image for this hour with sequential seconds
        for filename in image_files:
            # Add random seconds (30-80)
            random_seconds = random.randint(29, 39)
            current_time += timedelta(seconds=random_seconds)
            timestamp_str = current_time.strftime("%b %d, %Y at %I:%M:%S %p")
            
            # Select random location
            location = random.choice(LOCATIONS)
            
            # Open and process image
            image_path = os.path.join(input_folder, filename)
            image = Image.open(image_path)
            
            # Prepare text and font
            img_width, img_height = image.size
            font_size = 130
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
            
            draw = ImageDraw.Draw(image)
            text = f"{timestamp_str}\n{location}"
            
            # Position text
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            margin = 15
            line_down_offset = 50
            text_x = img_width - text_width - margin
            text_y = margin + line_down_offset
            text_color = (255, 255, 255, 180)
            
            # Draw text
            draw.multiline_text((text_x, text_y), text, fill=text_color, font=font, align="right")
            
            # Save with new name
            new_name = f"{base_name}_{current_number:05d}.jpg"
            output_path = os.path.join(final_output_folder, new_name)
            image.save(output_path)
            
            # Update timestamps
            new_timestamp = current_time.timestamp()
            os.utime(output_path, (new_timestamp, new_timestamp))
            set_creation_date(output_path, new_timestamp)
            
            print(f"Processed: {filename} as {new_name} in {hour_folder_name} with timestamp {timestamp_str}")
            current_number += 1
        
        # Move to next hour (keep the accumulated minutes/seconds)
        current_time = current_time.replace(minute=0, second=0) + timedelta(hours=1)
    
    # Update name file
    with open(name_file_path, 'w') as f:
        f.write(f"{base_name}_{current_number:05d}")

# Configuration
input_folder = r"C:\Users\mohda\OneDrive\Desktop\Practice\Python\ImageOpt\pictures\input"
output_folder = r"C:\Users\mohda\OneDrive\Desktop\Practice\Python\ImageOpt\pictures\output"
name_file_path = r"C:\Users\mohda\OneDrive\Desktop\Practice\Python\ImageOpt\pictures\name.txt"
start_time = "Aug 16, 2025 at 12:00:00 PM"  # Starting at 10am
duration_hours = 11  # Process until 8pm (10 hours)

process_hourly_batches(input_folder, output_folder, name_file_path, start_time, duration_hours)