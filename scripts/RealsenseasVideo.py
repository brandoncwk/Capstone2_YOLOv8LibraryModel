import cv2
import pyrealsense2 as rs
import os
import datetime
import numpy as np

# Create a RealSense pipeline
pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.color, 1280, 720, rs.format.bgr8, 30)

# Start the pipeline
pipeline.start(config)

# Create a directory to save videos
output_directory = "captured_videos"
os.makedirs(output_directory, exist_ok=True)

recording = False  # Flag to indicate whether recording is active
video_writer = None  # VideoWriter object to write frames to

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

        # If 'r' key is pressed, start recording
        if key == ord("r"):
            recording = True
            timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            video_filename = os.path.join(output_directory, f"video_{timestamp}.avi")
            fourcc = cv2.VideoWriter_fourcc(*"XVID")
            video_writer = cv2.VideoWriter(video_filename, fourcc, 30.0, (1280, 720))
            print(f"Started recording: {video_filename}")

        # If 's' key is pressed and recording is active, stop recording
        elif key == ord("s") and recording:
            recording = False
            video_writer.release()
            print(f"Stopped recording: {video_filename}")

        # If 'q' key is pressed, exit the loop
        elif key == ord("q"):
            break

        # If recording is active, write the frame to the video file
        if recording:
            video_writer.write(color_image)

finally:
    # Stop the RealSense pipeline
    pipeline.stop()

    # Release the VideoWriter object if it is still active
    if video_writer:
        video_writer.release()

# Close all OpenCV windows
cv2.destroyAllWindows()
