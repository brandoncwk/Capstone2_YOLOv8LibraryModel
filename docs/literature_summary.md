# Literature Summary

A condensed version of the capstone's literature review: which sensors and detectors were compared, and what that meant for this project. The full review, with figures, is in the capstone report. **TODO: copy the full reference list from the report, or link to it here.**

## The problem with LiDAR alone

2D LiDAR is a mainstay of autonomous mobile robots: it is cheap, accurate for distance, fast, and works well for SLAM. But it only measures geometry on one plane. It does not know what an object *is*, it cannot see things above or below its scan plane, and it struggles with glass and other reflective or translucent surfaces. Harsh light, rain, fog and dust also degrade it. As a result, operators often change the environment to suit the robot, which is expensive and limits where robots can be used.

Vision adds the missing semantic layer: telling a person from a trolley, or recognising an obstacle the laser plane passes over.

## Sensors compared

| Sensor | Strengths | Limitations | Fit for this project |
|---|---|---|---|
| 2D LiDAR | Fast, cheap, mature, low compute | No object recognition; single plane only | Primary navigation sensor, which the model supplements |
| 3D LiDAR | Covers all planes; handles occlusion better | High compute; little support for object recognition; best suited to outdoor use | Too heavy for a small indoor robot |
| RGB camera | Cheap, widely available, rich visual features | No depth; sensitive to lighting | Good for detection |
| RGB-D (depth) camera | Colour plus depth; lighter than 3D LiDAR (depth maps instead of point clouds); good indoors | Limited range; affected by occlusion and clutter | Chosen. RGB used now, depth reserved for the future |
| Ultrasonic | Very low power | No recognition; lower accuracy than LiDAR | Not suitable |
| Infrared / thermal | Works in the dark, detects heat | Lower resolution, no colour, no distance, affected by materials and temperature | Not suitable |

**Conclusion for sensors:** a depth camera is the best companion to a 2D LiDAR indoors, and the review noted that combining sensors usually works better than relying on any single one.

## Object detectors compared

| Detector | Strengths | Limitations |
|---|---|---|
| RetinaNet | High accuracy; handles class imbalance well (focal loss) | Slower; not real-time in the comparison studies |
| EfficientDet | Resource efficient | Lower accuracy in the compared studies |
| SSD | High accuracy, faster than RetinaNet | Higher latency than YOLO |
| **YOLO** | Best balance of accuracy and speed; designed for real-time detection in a single pass | Not the most accurate option in every study |

Evidence the review drew on:

- In a real-time pill-identification study, RetinaNet had the highest mAP (about 83%) but could not run in real time, SSD ran at about 32 FPS, and YOLOv3 ran at about 51 FPS with a mAP of about 81%.
- In a study on detecting sorghum heads from drone images, YOLOv4 gave the best overall accuracy, while EfficientDet gave the poorest results.
- In a greenhouse tomato study, an SSD MobileNet model was the most accurate overall, but a YOLOv4 Tiny variant came close and processed images much faster.

**Conclusion for detectors:** YOLO gave the best accuracy against computing cost, which matters for a robot that must react in real time with limited hardware.

## What this meant for the project

1. Use the **2D LiDAR as the primary navigation system** and add vision as a complement, because LiDAR is cheap, reliable and well supported.
2. Use an **RGB-D camera** (Intel RealSense D435i), starting with RGB only and keeping depth for future use.
3. Use **YOLO** (YOLOv8) as the detector.
4. Do not build a new architecture. Use an off-the-shelf detector and focus effort on a library-specific dataset.

## Caveat

The studies behind the detector comparison used other tasks (pills, crops, fruit) and older YOLO versions, so they are indirect evidence for a library obstacle-detection task. The review also predates newer detectors, so a re-check against current models would be sensible before any production use.
