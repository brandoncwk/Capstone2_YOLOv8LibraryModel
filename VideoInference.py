from ultralytics import YOLO

#Load pretrained YOLO model
model = YOLO('yolov8n.pt')
model = YOLO('best.pt')

#Run inference on source
results = model(source='library2.avi', show=True, conf=0.4, save=True)