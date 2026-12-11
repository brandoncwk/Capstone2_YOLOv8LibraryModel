# Dataset

Images of a university library captured from a low, robot's-eye viewpoint, labelled for obstacle and aisle detection. This page describes how the dataset was built and how to use it. For class definitions and labelling rules, see [docs/labeling_guide.md](../docs/labeling_guide.md).

## At a glance

| | |
|---|---|
| Location | Open Shelf and Harvard sections, Tun Hussein Onn Library, Sunway University (Malaysia) |
| Capture date | September 2023 (initial survey 21 Sept) |
| Camera | Intel RealSense D435i, RGB stream only (depth unused) |
| Camera height | about 316 mm above floor (matches the 317 mm base of the library's book-scanning robot) |
| Capture resolution | 1280x730 as stated in the report (**TODO: confirm; the Intel preset is 1280x720**) |
| Images collected | 1,567 |
| Images used for the final model | 500 (400 train / 100 val, 80:20) |
| Background images | Yes: images with no objects of interest, included to reduce false positives (**TODO: how many?**) |
| Label tool | CVAT |
| Label format | YOLO (`class x_center y_center width height`, normalised) |
| Classes | 15 (see below) |

The first model (Train04) used 1,000 of the collected images with an earlier 11-class label set. The final model (Train17) used a reduced 500-image dataset with the revised 15-class label set. The reduction was due to time constraints.

## How the images were collected

1. A portable rig held the RealSense D435i at roughly 316 mm, so that images match what a low-mounted robot would see.
2. A live RGB preview ran on a laptop, and a single frame was saved each time the **S** key was pressed (`scripts/capture_image_realsense.py`).
3. The rig was moved through the library to simulate an autonomous robot traversing the aisles.
4. Collected images were shuffled with `scripts/randomize_images.bat` to avoid ordered or imbalanced data.

Later, video clips were also recorded (`scripts/capture_video_realsense.py`) on a different day to simulate live robot motion. These were used for **qualitative testing only** and are not part of the labelled dataset.

## Classes

| Obstacles / objects | Aisle (pathway) types |
|---|---|
| Person, Chair, Trolley, Column, Stool, Protruding Book, Garbage Bin, Study Area, Bag, Device Charging Area | Near Path Entry, Near Path Exit, Far Path Entry, Far Path Exit, Path Entry Narrow Angled |

The class IDs in the label files follow this order (also defined in `data/capstone2.yaml`). Keep it unchanged, or the IDs in the `.txt` files won't match.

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

### Instance counts

<!-- TODO: generate this table with the script below and paste it here. -->

```bash
python scripts/dataset_stats.py --yaml data/capstone2.yaml --root path/to/dataset
```

| Class | Train instances | Val instances | Total |
|---|---:|---:|---:|
| ... | | | |

Ultralytics recommends at least 1,500 images and about 10,000 instances per class for best results. This dataset is well below that, which is why the rarer classes (e.g. `Protruding Book`, `Near Path Entry`) perform worst.

## Folder layout

```
dataset/
├── train/
│   ├── images/   # 400 images (+ background images, if any)
│   └── labels/   # one .txt per image, same file name
└── val/
    ├── images/   # 100 images
    └── labels/
```

Background images have an empty or missing label file.

## Using the dataset

1. Download from **[TODO: dataset link: Kaggle / Hugging Face / Roboflow / Drive]**.
2. Unzip so you have `train/` and `val/` folders.
3. Edit `data/capstone2.yaml` so the paths point to your copy. Relative paths are more portable than absolute ones (the original used absolute Windows paths such as `C:/Users/...`):
   ```yaml
   train: ./dataset/train
   val: ./dataset/val
   nc: 15
   names: [...]   # keep as shipped
   ```
4. Train or evaluate:
   ```bash
   yolo task=detect mode=train epochs=300 data=data/capstone2.yaml model=yolov8m.pt imgsz=640
   yolo val model=models/best.pt data=data/capstone2.yaml
   ```

A small sample (10-20 labelled images) is included in `data/sample/` so you can test the pipeline without downloading everything.

## Known limitations

- **Small size:** 500 images, with about 100 for validation, so per-class metrics for rare classes are noisy.
- **One location, one day:** a single library, captured around one survey period. Lighting, crowds and layouts may differ elsewhere.
- **Possible near-duplicates across splits:** images were captured while moving through the same aisles and then shuffled before splitting, so similar views can appear in both train and val. This may make validation scores optimistic.
- **Class imbalance:** some classes appear far less often than others.
- **Single camera and height:** the model is tuned to the D435i RGB sensor at about 316 mm. Other cameras or mounting heights may reduce accuracy.

## Privacy and ethics

The library is a public-facing space, and images may include students and staff, particularly in the `Person` and `Study Area` classes.

**[TODO: describe what you did, e.g. captured with the library's permission, faces blurred, images with identifiable people removed or excluded from the public release. If you haven't checked this, review the images before publishing the dataset.]**

## Licence and citation

**[TODO: choose a dataset licence, e.g. CC BY-NC 4.0 for non-commercial use, and confirm any restrictions from Sunway University.]**

If you use this dataset, please cite or link to this repository.
