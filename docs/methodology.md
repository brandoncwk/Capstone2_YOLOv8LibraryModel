# Methodology

How the project went from a problem statement to a trained detector. For the reasoning behind the tool choices, see [literature_summary.md](literature_summary.md).

## 1. Scope and use case

The study area is the aisles of the Tun Hussein Onn Library at Sunway University: repeating shelf rows, permanent obstacles, and objects that move around (trolleys, bags, people). Two problems motivated the project:

- Some aisles should not be entered at all, for example where a large support column blocks the passage.
- Pedestrians browsing the shelves can block an aisle or step into the robot's path.

The model's job is narrow on purpose: **help a robot decide whether an aisle is safe to traverse**, as a supplement to its LiDAR navigation, not as a replacement.

## 2. How the model is meant to be used

The detector produces a stream of detected objects. Separate decision logic reads that stream and can interrupt LiDAR-based navigation.

```mermaid
flowchart LR
    CAM["RGB camera<br/>(RealSense D435i)"] --> DET["YOLOv8 detector<br/>(best.pt)"]
    DET --> OBJ["Stream of detected objects<br/>and aisle types"]
    OBJ --> LOGIC{"Decision logic<br/>(custom code)"}
    LIDAR["2D LiDAR navigation<br/>(primary system)"] --> LOGIC
    LOGIC -->|aisle looks clear| GO["Continue navigation"]
    LOGIC -->|aisle blocked| STOP["Interrupt, replan<br/>or reposition"]
```

Illustrative rules the detections make possible:

| Detection | Possible action |
|---|---|
| `Trolley` at a `Near Path Exit` or `Far Path Exit` | Do not enter this aisle |
| `Column` blocking the path | Treat the aisle as blocked |
| `Path Entry Narrow Angled` (no exit visible) | Rotate or reposition until the exit becomes visible |
| `Person` in the aisle | Slow down or wait |
| `Study Area` | Keep out |

> The decision logic itself was **not implemented** in this project. The capstone covers the detector. The rules above show the intended use and are a natural next step (see [limitations_and_future_work.md](limitations_and_future_work.md)).

## 3. Pipeline

```mermaid
flowchart LR
    A["1. Define scope<br/>and use case"] --> B["2. Collect images<br/>(rig at 316 mm)"]
    B --> C["3. Label in CVAT"]
    C --> D["4. Train YOLOv8m"]
    D --> E["5. Evaluate<br/>(validation metrics)"]
    E -->|redesign labels,<br/>rebalance data| C
    E --> F["6. Test on still images<br/>and video"]
```

The project was planned as a Waterfall process (a small, one-person, twelve-week project). In practice, steps 3 to 5 were repeated many times: the final model is the 17th training run (`train17`).

## 4. Tool choices

| Component | Choice | Why |
|---|---|---|
| Camera | Intel RealSense D435i (RGB stream only) | Higher-resolution, lower-noise RGB than the Kinect that ships with the TurtleBot2 kit available to the author. Popular in robotics, so the dataset stays compatible with other people's setups. Its depth stream is kept for future work |
| Computer for capture and live tests | Laptop | A Raspberry Pi was considered first but lacked the power for real-time detection plus depth extraction |
| Training machine | University ML workstation (128 GB RAM, NVIDIA GTX 1080 8 GB) | Much faster training and iteration than a personal laptop |
| Detector | YOLOv8m (Ultralytics) | Off-the-shelf, lightweight and well documented. The literature review found YOLO gave the best accuracy against speed for real-time use. Using an existing detector kept the project feasible within the time available |
| Labelling | CVAT (cloud) | Free, easy to create detection datasets, and cloud-hosted, which protects the labels from hardware failure |
| Process model | Waterfall | Small individual project with a fixed deadline |

**TODO: say why you picked the medium variant (`m`) instead of `n` or `s`. Reviewers will ask, and your live-inference lag makes it a relevant trade-off.**

## 5. Data collection

A portable rig held the camera at about 316 mm, matching the 317 mm base height of the library's existing book-scanning robot, so images show what a low-mounted robot would see. A laptop showed a live RGB preview, and a single frame was saved whenever the **S** key was pressed. Images were captured at 1280x730 so that small objects such as protruding books keep enough detail. In total, 1,567 images were collected while walking the Open Shelf and Harvard sections, and the order was shuffled with a script. Full details: [../data/DATASET.md](../data/DATASET.md).

## 6. Labelling

Images were labelled with bounding boxes in CVAT and exported in YOLO format. The label set changed during the project: an initial 11 classes, then a final 15 after the generic `Pathway` class was split into five specific pathway types. Class definitions and rules: [labeling_guide.md](labeling_guide.md).

## 7. Training

YOLOv8m was fine-tuned from the pretrained `yolov8m.pt` weights for up to 300 epochs at 640 px, with early stopping. The images are downscaled from 1280x730, which matters for small objects (see limitations). All arguments and the Train04 vs Train17 comparison: [experiments.md](experiments.md).

## 8. Evaluation

- **Quantitative:** precision, recall, mAP50, mAP50-95, per-class metrics, the confusion matrix and the F1-confidence curve on the validation set.
- **Qualitative, still images:** spare images that were not used for training or validation.
- **Qualitative, video:** clips recorded on a later day to simulate a robot moving through the library, including a rotation to choose a pathway.

## 9. Design decisions worth knowing about

- **The novelty is in the data and labels, not the detector.** The detector is a standard YOLOv8m. The contribution is the library-specific dataset and a class set designed around navigation decisions.
- **Same viewpoint as the robot.** Matching the camera height to the robot meant the training images look like the images the robot will actually see.
- **Classes encode decisions.** Splitting `Pathway` into near/far and entry/exit types turns a detection into something the robot can act on, and it raised mAP50 from 0.479 to 0.802.
- **Off-the-shelf by choice.** Given the time and the author's experience at the time, the project avoided new model architectures and put effort into the dataset instead.
