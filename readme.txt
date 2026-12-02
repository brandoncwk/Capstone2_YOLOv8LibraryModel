/// best.pt

Ultralytics YOLOv8 is required to use the trained best.pt weights for object detection tasks. A Conda virtual environment is recommended. Comprehensive instructions are available at https://github.com/ultralytics/ultralytics. Installation of YOLO and its dependencies:

- pip install ultralytics

/// Initiating Training
To initiate model training, unzip the 'train' and 'val' zip files in the 'YOLO Training' folders. Make sure to edit the capstone2.yaml file source the training and validation datasets. Training may be executed from a Python environment such as Anaconda Prompt.

/// Training Commands
#YOLOv8 (with Anaconda Prompt)
yolo task=detect mode=train epochs=300 data=capstone2.yaml model=yolov8m.pt imgsz=640 patience=0

#Test with single image
yolo predict model=best.pt source='test_image.png' conf=0.5


/// RealsenseasCamera.py and RealsenseasVideo.py

RealsenseasCamera.py and RealsenseasVideo.py may be utilized to capture still images and video from the Intel RealSense D435i depth camera. Install all Intel RealSense D435i drivers (as SDK) to receive its RGB sensor feed. Ensure the device is connected to a USB 3.0 port as it may fail to work with other ports. Download link: https://www.intelrealsense.com/sdk-2/

/// Randomize.bat
A script file to ranzdomize  the naming of collected images. Open in text editor of choice to souce image files and then double click to execute.
