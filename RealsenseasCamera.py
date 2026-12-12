import cv2
import pyrealsense2 as rs
import os
import datetime
import numpy as np  # Add this line to import NumPy

# Create a RealSense pipeline
pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.color, 1280, 720, rs.format.bgr8, 30)
#1280, 720
#640, 480

# Start the pipeline
pipeline.start(config)

# Create a directory to save images
output_directory = "captured_images"
os.makedirs(output_directory, exist_ok=True)

count = 0  # Image counter

try:
    while True:
        # Wait for a coherent pair of frames: depth and color
        frames = pipeline.wait_for_frames()

        # Get the color frame
        color_frame = frames.get_color_frame()
        if not color_frame:
            continue

        # Convert the color image to a numpy array
        color_image = np.asanyarray(color_frame.get_data())

        # Display the color image
        cv2.imshow("RealSense Image", color_image)

        # Check for a key press
        key = cv2.waitKey(1) & 0xFF

        # If 's' key is pressed, save the image with a unique filename
        if key == ord("s"):
            timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            image_filename = os.path.join(output_directory, f"image_{timestamp}.png")
            cv2.imwrite(image_filename, color_image)
            count += 1
            print(f"Saved image: {image_filename}")

        # If 'q' key is pressed, exit the loop
        elif key == ord("q"):
            break

finally:
    # Stop the RealSense pipeline
    pipeline.stop()

# Close all OpenCV windows
cv2.destroyAllWindows()
