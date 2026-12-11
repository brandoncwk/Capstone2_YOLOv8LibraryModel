[README.md](https://github.com/user-attachments/files/36234453/README.md)
# Vision-Based Obstacle Detection for Autonomous Robots in a Library

A custom YOLOv8 object detector that recognises common obstacles and aisle types in a university library, built to **complement LiDAR-based navigation** on autonomous mobile robots (AMRs).

> Capstone 2 (Final Year Project), BSc (Hons) Computer Science, Sunway University, September 2023 semester.
> Author: Brandon Choo Wee Kheong · Supervisor: Dr. Steven Eu

<!-- TODO: replace with your own demo GIF (e.g. made from your video-inference frames) -->
![Demo](results/demo.gif)

---

## Why this project?

Most indoor AMRs rely on 2D LiDAR. It is cheap and reliable, but it only measures distance on a single plane. It cannot tell a person from a trolley, and it can miss things above or below its scan plane (for example a protruding book or a workstation mounted on a column) or transparent objects.

This project adds a **semantic layer** on top of LiDAR. The model is designed to feed simple decision logic, such as *"do not enter an aisle if a book trolley is blocking its exit"*, rather than to replace the LiDAR.

## Highlights

- **Own dataset:** images captured with an Intel RealSense D435i mounted at **316 mm**, matching the base height of the library's existing book-scanning robot (317 mm), so the model sees what the robot sees. 1,567 images were collected; the final model was trained on 500 (80:20 train/val split).
- **Labelled in CVAT**, exported in YOLO format, 15 classes (obstacles + aisle types).
- **Trained on YOLOv8m** (Ultralytics 8.0.200), 640 px input.
- **Label design mattered most.** Splitting one vague `Pathway` class into entry/exit types (near/far, narrow-angled) took mAP50 from **0.479 to 0.802**. See [docs/experiments.md](docs/experiments.md).

## Results (Train17, final model)

Metrics at the best epoch (115) on the validation set:

| Precision | Recall | mAP50 | mAP50-95 |
|:---:|:---:|:---:|:---:|
| 0.836 | 0.761 | **0.802** | 0.622 |

Training stopped early at epoch 165 (patience 50).

<!-- TODO: run `yolo val model=best.pt data=capstone2.yaml` and paste the per-class table below -->
| Class | Precision | Recall | mAP50 | mAP50-95 |
|---|:---:|:---:|:---:|:---:|
| Near Path Entry | TODO | TODO | 0.555 | TODO |
| ... | | | | |

<!-- TODO: add 2-3 of your best prediction images, e.g. Figures 23, 26, 32 from the report -->
| Success | Failure case |
|:---:|:---:|
| ![](results/sample_predictions/success_01.png) | ![](results/sample_predictions/failure_protruding_book.png) |

**Known weaknesses:** `Protruding Book` and `Near Path Entry` (low precision and confidence; need more data), `Study Area` (occlusion, inconsistent detections in close-up views), and motion-blurred frames. Full discussion in [docs/limitations_and_future_work.md](docs/limitations_and_future_work.md).

## Detected classes

| Obstacles / objects | Aisle (pathway) types |
|---|---|
| Person, Chair, Trolley, Column, Stool, Protruding Book, Garbage Bin, Study Area, Bag, Device Charging Area | Near Path Entry, Near Path Exit, Far Path Entry, Far Path Exit, Path Entry Narrow Angled |

Definitions and labelling rules: [docs/labeling_guide.md](docs/labeling_guide.md).

## Quick start

### 1. Environment

A Conda environment is recommended.

```bash
conda create -n library-yolo python=3.10   # TODO: use the version you trained with
conda activate library-yolo
pip install -r requirements.txt
```

### 2. Get the model weights

Download `best.pt` from **[TODO: release / Hugging Face / Drive link]** and place it in `models/`.

### 3. Run inference

```bash
# single image (confidence 0.5)
yolo predict model=models/best.pt source=path/to/image.png conf=0.5

# video file
yolo predict model=models/best.pt source=path/to/video.mp4 conf=0.5
```

Or from Python:

```python
from ultralytics import YOLO

model = YOLO("models/best.pt")
results = model.predict("path/to/image.png", conf=0.5)
results[0].show()
```

> The default confidence threshold in YOLOv8 is 0.25. On the validation set, F1 peaked at a very low threshold (about 0.19), while 0.5 gave visually cleaner output on test images. Tune this for your use case.

## Training your own model

1. Download the dataset from **[TODO: dataset link]** (see [data/DATASET.md](data/DATASET.md)) and unzip the `train` and `val` folders.
2. Edit `data/capstone2.yaml` so `train` and `val` point to those folders:
   ```yaml
   train: ./train
   val: ./val
   nc: 15
   names: ...     # keep the class list and order from the shipped data/capstone2.yaml
   ```
3. Train:
   ```bash
   yolo task=detect mode=train epochs=300 data=data/capstone2.yaml model=yolov8m.pt imgsz=640
   ```
   Early stopping uses patience 50 (the Ultralytics default; confirmed from the training arguments stored in `best.pt`). The reported Train17 run ended at epoch 165 this way. The full set of training arguments is in [docs/experiments.md](docs/experiments.md).

## Capturing your own data (Intel RealSense D435i)

| Script | Purpose |
|---|---|
| `scripts/capture_image_realsense.py` | Live RGB stream; press **S** to save a frame |
| `scripts/capture_video_realsense.py` | Record RGB video |
| `scripts/randomize_images.bat` | Randomise image file names (Windows) |

Install the [Intel RealSense SDK 2.0](https://www.intelrealsense.com/sdk-2/) and `pyrealsense2`, and use a **USB 3.0** port, as other ports may fail. Only the RGB stream is used in this project; the depth stream is untouched.

## Repository structure

```
├── README.md
├── requirements.txt
├── data/            # YAML config, sample images, dataset notes
├── scripts/         # capture and utility scripts
├── models/          # weights (or download link)
├── results/         # training curves, confusion matrices, sample predictions
└── docs/            # labelling guide, experiments, methodology, full report
```

## Limitations

- Small dataset (500 training/validation images) from one library, captured over a limited period.
- Frames were captured sequentially during walkthroughs, so neighbouring frames look alike. A random train/val split can leak near-duplicates and make validation metrics optimistic.
- Live inference at 30 FPS was too slow on the development laptop with YOLOv8m. A smaller model (e.g. YOLOv8n/s), a lower frame rate, or an optimised export would be needed on a robot.
- Depth data from the D435i is not used yet.

## Future work

- Enrich the dataset for weak classes and standardise `Study Area` labelling.
- Fuse depth to estimate obstacle distance.
- Benchmark smaller YOLO variants and export formats for real-time use.
- Integrate with ROS 2 and add the "go / don't go" aisle logic on top of detections.
- Share blocked-aisle information between multiple robots.

## Documentation

- [Labelling guide](docs/labeling_guide.md)
- [Experiments and metrics](docs/experiments.md)
- Full capstone report: **[TODO: link or docs/capstone_report.pdf]**

## Licence and acknowledgements

- Code: **[TODO: choose a licence, e.g. MIT]**. Note that [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) is licensed under AGPL-3.0, which may affect how you can reuse and redistribute this work.
- Dataset: **[TODO: licence / usage terms]**. Images were captured in the Tun Hussein Onn Library, Sunway University. **[TODO: note any face blurring / permission arrangements]**
- Thanks to my supervisor Dr. Steven Eu and the Sunway University machine learning lab for workstation access.
