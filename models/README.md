# Models

Trained weights for the library obstacle detector.

| | |
|---|---|
| File | `best.pt` |
| Run | `train17` (the final model described in the report) |
| Architecture | YOLOv8m, fine-tuned from the COCO-pretrained `yolov8m.pt` |
| Task | Object detection (bounding boxes) |
| Classes | 15 |
| Input size | 640 px |
| Framework | Ultralytics 8.0.200 (the version that saved the weights, November 2023) |
| Checkpoint | Best epoch by validation fitness (epoch 115 of 165) |
| File size | **TODO: check your file, then note it here** |

## Download

The weights are hosted on Kaggle together with the raw images and YOLO annotations:

**[YOLOv8 Obstacle Avoidance in a Library Environment (Kaggle)](https://www.kaggle.com/datasets/brandonchoo/yolov8-obstacle-avoidance-in-a-library-environment)**

1. Download the dataset from the link above (a free Kaggle account is required).
2. Find `best.pt` in the download. **TODO: note its path inside the Kaggle dataset.**
3. Copy it into this folder, so the path is `models/best.pt`.

Command-line alternative, using the [Kaggle API](https://www.kaggle.com/docs/api) (needs an API token set up):

```bash
kaggle datasets download -d brandonchoo/yolov8-obstacle-avoidance-in-a-library-environment
```

<!-- TODO: if best.pt is under 100 MB, you can also commit it to the repo directly
     or attach it to a GitHub Release, so the repo works without a Kaggle account. -->

To check you have the right file, compare its checksum with this one:

```bash
# Windows (PowerShell)
Get-FileHash models\best.pt -Algorithm SHA256
# macOS / Linux
sha256sum models/best.pt
```

SHA-256: `TODO: paste your checksum here`

## Usage

```bash
pip install -r requirements.txt   # installs ultralytics==8.0.200

yolo predict model=models/best.pt source=path/to/image.png conf=0.5
```

```python
from ultralytics import YOLO

model = YOLO("models/best.pt")
results = model.predict("path/to/image.png", conf=0.5)

for box in results[0].boxes:
    print(model.names[int(box.cls)], float(box.conf))
```

Newer 8.x Ultralytics releases can usually load these weights, but 8.0.200 is the version they were trained and saved with.

## Classes

| ID | Class | ID | Class |
|:--:|---|:--:|---|
| 0 | Person | 8 | Study Area |
| 1 | Chair | 9 | Bag |
| 2 | Trolley | 10 | Near Path Exit |
| 3 | Column | 11 | Far Path Entry |
| 4 | Stool | 12 | Far Path Exit |
| 5 | Protruding Book | 13 | Path Entry Narrow Angled |
| 6 | Near Path Entry | 14 | Device Charging Area |
| 7 | Garbage Bin | | |

Definitions are in [../docs/labeling_guide.md](../docs/labeling_guide.md).

## Performance

Validation set (100 images), at the best epoch:

| Precision | Recall | mAP50 | mAP50-95 |
|:---:|:---:|:---:|:---:|
| 0.836 | 0.761 | 0.802 | 0.622 |

Overall F1 peaks at 0.78 at a confidence threshold of about 0.19. Test images in the report were run at `conf=0.5`, which gave cleaner output. Weakest classes: `Protruding Book` and `Near Path Entry` (class mAP50 of 0.555). Per-class results and caveats are in [../docs/experiments.md](../docs/experiments.md).

Inference speed: **TODO: add your own measurement and hardware, if you have one.** Live inference at 30 FPS was too slow on the development laptop.

## Intended use

- **For:** detecting obstacles and aisle types from an RGB camera mounted about 316 mm above the floor, in a library like the one it was trained in, as an extra input to a robot's navigation (alongside LiDAR).
- **Not for:**
  - Use as the only safety sensor on a moving robot. The model is a research prototype and misses objects, especially `Protruding Book` and distant or blurred objects.
  - Environments, cameras or mounting heights that differ a lot from the training setup, where accuracy is likely lower.
  - Identifying or tracking individuals. The `Person` class detects the presence of people only.

## Training summary

- Data: 500 labelled images (400 train / 100 val) from one library, captured with an Intel RealSense D435i.
- Command: `yolo task=detect mode=train epochs=300 data=capstone2.yaml model=yolov8m.pt imgsz=640`
- Early stopping with patience 50; seed 0.
- Full arguments and the Train04 vs Train17 comparison: [../docs/experiments.md](../docs/experiments.md).

## Licence

Ultralytics YOLOv8 is released under AGPL-3.0, and models trained with it generally carry the same obligations. See the [Ultralytics licensing page](https://www.ultralytics.com/license) before using these weights in a commercial or closed-source product. **TODO: state the licence you want for the weights.**
