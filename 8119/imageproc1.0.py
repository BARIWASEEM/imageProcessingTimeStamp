from PIL import Image, ImageDraw, ImageFont
from datetime import datetime, timedelta
import os
import random
import subprocess

# Function to set the created date on Windows (using pywin32 or PowerShell fallback)
def set_creation_date(file_path, timestamp):
    try:
        import pywintypes
        import win32file

        # Convert the timestamp to a PyTime format
        win_time = pywintypes.Time(timestamp)
        
        # Open the file with write access
        handle = win32file.CreateFile(
            file_path,
            win32file.GENERIC_WRITE,
            win32file.FILE_SHARE_READ | win32file.FILE_SHARE_WRITE,
            None,
            win32file.OPEN_EXISTING,
            win32file.FILE_ATTRIBUTE_NORMAL,
            None
        )
        
        # Set the created, modified, and accessed times
        win32file.SetFileTime(handle, win_time, win_time, win_time)
        handle.close()
    except ImportError:
        # Fallback to PowerShell if pywin32 is not available
        print("pywin32 is not installed. Using PowerShell to set creation date.")
        powershell_timestamp = datetime.fromtimestamp(timestamp).strftime("%m/%d/%Y %H:%M:%S")
        subprocess.run([
            "powershell", 
            "-Command", 
            f"(Get-Item '{file_path}').CreationTime = '{powershell_timestamp}'"
        ], shell=True)

# Function to add timestamp and location
def add_timestamp_location(input_folder, output_folder, initial_timestamp, location, name_file_path):
    # Read the starting name from the name file
    with open(name_file_path, 'r') as f:
        current_name = f.read().strip()

    # Parse the base name and number
    base_name, current_number = current_name.rsplit('_', 1)
    current_number = int(current_number)

    # Parse the initial timestamp to a datetime object
    timestamp_dt = datetime.strptime(initial_timestamp, "%b %d, %Y at %I:%M:%S %p")

    # Create a new folder in the output directory using the current hour
    current_hour = datetime.now().hour  # Get the current hour
    final_output_folder = os.path.join(output_folder, str(current_hour))  # Use the hour as folder name
    if not os.path.exists(final_output_folder):
        os.makedirs(final_output_folder)

    # Process each image in the input folder
    for filename in os.listdir(input_folder):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            image_path = os.path.join(input_folder, filename)
            image = Image.open(image_path)

            # Increment the timestamp by a random amount of seconds (0 to 60)
            random_seconds = random.randint(0, 60)
            timestamp_dt += timedelta(seconds=random_seconds)

            # Format the new timestamp as a string
            timestamp_str = timestamp_dt.strftime("%b %d, %Y at %I:%M:%S %p")

            # Get image dimensions
            img_width, img_height = image.size

            # Adjust font size for closer match
            font_size = 130  # Experiment with this size if needed

            # Load the font (ensure Arial or similar sans-serif font)
            font_path = "arial.ttf"  # Update with your actual font path if needed
            font = ImageFont.truetype(font_path, font_size)

            # Prepare to draw on the image
            draw = ImageDraw.Draw(image)

            # Define the text with the updated timestamp
            text = f"{timestamp_str}\n{location}"

            # Calculate text bounding box for positioning
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]

            # Position the text in the top-right corner with margin and line-down offset
            margin = 15
            line_down_offset = 50  # Adjust this value to move text further down
            text_x = img_width - text_width - margin
            text_y = margin + line_down_offset
            text_color = (255, 255, 255, 180)  # Semi-transparent white

            # Draw the text on top of the image
            draw.multiline_text((text_x, text_y), text, fill=text_color, font=font, align="right")

            # Generate the new name for the file
            new_name = f"{base_name}_{current_number:05d}.jpg"
            current_number += 1  # Increment the number for the next file

            # Save the modified image in the new folder
            output_path = os.path.join(final_output_folder, new_name)
            image.save(output_path)

            # Modify the created, accessed, and modified timestamps
            new_timestamp = timestamp_dt.timestamp()  # Convert to Unix timestamp
            os.utime(output_path, (new_timestamp, new_timestamp))  # Modify accessed/modified
            set_creation_date(output_path, new_timestamp)  # Modify created date

            print(f"Processed: {filename} as {new_name} with timestamp {timestamp_str} and saved to {final_output_folder}")

    # Write the updated name back to the file
    with open(name_file_path, 'w') as f:
        f.write(f"{base_name}_{current_number:05d}")

# Define input/output folders and text details
input_folder = r"C:\Users\mohda\OneDrive\Desktop\Practice\Python\8119\pictures\input"
output_folder = r"C:\Users\mohda\OneDrive\Desktop\Practice\Python\8119\pictures\output"
name_file_path = r"C:\Users\mohda\OneDrive\Desktop\Practice\Python\8119\pictures\name.txt"
initial_timestamp = "Aug 24, 2025 at 2:16:22 PM"       #next is PM
location ="38 Andre de Grasse St \nMarkham ON \nCanada"



#location = "309 Adelaide St W Rd\nToronto ON M5V 1P8\nCanada"

#2   location = "309 Adelaide St W Rd\nToronto ON M5V 1P8\nCanada"
 #3   location = "18 Widmer St Rd\nToronto ON M5V 2E7\nCanada"
 
#4   location = "48 Widmer Street Rd\nToronto ON M5V 2E7\nCanada"
#5   location = "309 Adelaide St W Rd\nToronto ON M5V 1P8\nCanada"
#6   location = "18 Widmer Street Rd\nToronto ON M5V 2E7\nCanada"
 #7   location = "27 Widmer St Rd\nToronto ON M5V 2E7\nCanada"
# "313 Adelaide St W Rd\nToronto ON M5V 1P8\nCanada"
# "309 Adelaide St W Rd\nToronto ON M5V 1P8\nCanada"
#"20 Widmer St Rd\nToronto ON M5V 1P8\nCanada"




#LOCATIONS = [  
#    "38 Andre de Grasse St \nMarkham ON \nCanada",
# "336 Verdale Crossing \nMarkham\nRegional Municipality of York\nOntario",
# "Verdale Cross \nMarkham ON\n \nCanada",
#]







add_timestamp_location(input_folder, output_folder, initial_timestamp, location, name_file_path)


 

