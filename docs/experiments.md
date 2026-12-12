# Experiments
 
What was trained, what changed between runs, and how to read the metrics.
 
## Setup (all runs)
 
| | |
|---|---|
| Model | YOLOv8m, initialised from `yolov8m.pt` (pre-trained weights) |
| Input size | 640 px |
| Max epochs | 300, with early stopping (Ultralytics default patience of 50) |
| Command | `yolo task=detect mode=train epochs=300 data=capstone2.yaml model=yolov8m.pt imgsz=640` |
| Training hardware | University ML workstation: 128 GB RAM, NVIDIA GTX 1080 (8 GB) |
| Environment | Conda, Ultralytics YOLOv8 (**TODO: pin the exact version**) |
| Images | Captured at 1280x720-class resolution; resized to 640 px by YOLO during training |
 
## Run comparison
 
| | **Train04** (first attempt) | **Train17** (final model) |
|---|---|---|
| Classes | 11 | 15 |
| Images used | 1,000 (80:20 train/val) | 500 (80:20 train/val) |
| Pathway labelling | One generic `Pathway` class | 5 specific pathway types |
| `Signboard` class | Included | Removed (too rare) |
| `Device Charging Area` | Not present | Added |
| Background images | No | Yes |
| Label consistency | Looser boxes | Tighter, more consistent boxes |
| Stopped at epoch | 80 (early stopping) | 165 (early stopping) |
| Best epoch | n/a | 115 |
| **mAP50** | **0.479** (**TODO: confirm this is mAP50**) | **0.802** |
| mAP50-95 | TODO | 0.622 |
| Verdict | Failed to train usefully | Good overall; weak on some classes |
 
> Several changes were made between Train04 and Train17 and were applied incrementally. Intermediate runs (Train05-Train16) are not documented here, and the changes were not tested one at a time, so the improvement **cannot be attributed to any single change**.
> **TODO (optional but valuable):** if you still have the intermediate runs' `results.csv`, add a table here listing what changed in each and its mAP50.
 
## Train04: what went wrong
 
- mAP of 0.479, and the **validation classification loss rose** during training, i.e. the model got worse at classifying on unseen images even as training loss fell.
- Early stopping triggered at epoch 80 after 50 epochs without improvement.
- Interpretation: the model had not learned the dataset well. A generic `Pathway` label covered visually very different situations (near, far, entries, exits, angled aisles), and labelling was inconsistent, so there was no clear pattern to learn.
 
## Train17: results
 
Taken from `results.csv` for the Train17 run (165 epochs).
 
| Metric | Epoch 1 | Best epoch (115) | Final epoch (165) |
|---|:---:|:---:|:---:|
| Precision | 0.569 | 0.836 | 0.845 |
| Recall | 0.282 | 0.761 | 0.702 |
| mAP50 | 0.227 | **0.802** | 0.781 |
| mAP50-95 | 0.142 | **0.622** | 0.591 |
| Train box loss | 1.399 | 0.474 | 0.402 |
| Train cls loss | 2.993 | 0.375 | 0.311 |
| Val box loss | 1.300 | 0.751 | 0.772 |
| Val cls loss | 3.064 | 0.694 | 0.709 |
 
How to read this:
 
- The best epoch was **115**; early stopping ended the run 50 epochs later, which matches a patience of 50.
- After epoch 115, training loss kept falling while validation metrics drifted down slightly (mAP50 0.802 to 0.781). This is the classic start of overfitting, which is what early stopping is for. `best.pt` is the epoch-115 checkpoint.
- Unlike Train04, validation classification loss **decreased** over time, and precision, recall and mAP all rose.
- From the F1-confidence curve: overall **F1 = 0.78 at a confidence threshold of about 0.19**.
 
### Per-class performance
 
<!-- TODO: run `yolo val model=best.pt data=capstone2.yaml` and paste the per-class table -->
 
| Class | Images | Instances | Precision | Recall | mAP50 | mAP50-95 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| all | TODO | TODO | 0.836 | 0.761 | 0.802 | 0.622 |
| Near Path Entry | | | | | 0.555 | |
| Protruding Book | | | | | low | |
| ... | | | | | | |
 
### Confusion matrix findings
 
- `Chair` is sometimes predicted as `Study Area`, as expected since chairs overlap study areas.
- The five pathway classes are confused with each other because they look alike. **`Near Path Entry`** is the most confused (class mAP50 = 0.555).
- The F1 score for `Protruding Book` and `Near Path Entry` is well below the 0.78 average, which suggests more training data is needed for them.
 
<!-- TODO: embed figures, e.g.
![Confusion matrix](../results/train17/confusion_matrix.png)
![Normalised confusion matrix](../results/train17/confusion_matrix_normalized.png)
![F1 curve](../results/train17/F1_curve.png)
![PR curve](../results/train17/PR_curve.png)
-->
 
## Qualitative testing
 
**Still images** (spare images not used for training or validation):
- Clear, distinctive objects such as `Column` and `Study Area` are detected with high confidence.
- Some pathway types are correctly identified but at low confidence (under 0.4).
- Not all `Protruding Book` instances are found.
- Close-up views of `Study Area` produce multiple spurious detections, and an unoccupied chair was missed even at a higher confidence threshold (0.5 vs the 0.25 default).
 
**Video** (clips recorded on a later day, simulating the robot moving through the library):
- Most pathways and large obstacles (trolleys, columns) are detected with high confidence and few false positives.
- Pathways transition sensibly from `Path Entry Narrow Angled` to `Near Path Entry` as the robot rotates and the exit becomes visible.
- `Protruding Book` detection stays inconsistent.
- **Motion blur** breaks detection. This is likely a minor issue if the robot rotates in place before moving.
- Live inference at 30 FPS was too slow on the development laptop with YOLOv8m. The proposed fixes are a lighter model (YOLOv8n) or a lower frame rate. The Ultralytics published CPU benchmark lists roughly 80 ms (YOLOv8n) vs 235 ms (YOLOv8m) per image; these are **not** measurements from this project. **[TODO: add your own FPS / latency measurements and hardware, if you have them.]**
 
## Metrics cheat sheet
 
| Metric | Meaning |
|---|---|
| **box_loss** | How accurately predicted boxes match ground-truth boxes (localisation). Lower is better |
| **cls_loss** | How accurately the model assigns the right class. Lower is better |
| **dfl_loss** | Distribution focal loss, used by YOLOv8 to refine box edges. Lower is better |
| **Precision** | TP / (TP + FP): of everything predicted, how much was correct |
| **Recall** | TP / (TP + FN): of everything actually present, how much was found |
| **mAP50** | Mean average precision where a detection counts if it overlaps the true box by at least 50% (IoU 0.5) |
| **mAP50-95** | mAP averaged over IoU thresholds from 0.5 to 0.95, a stricter measure of box accuracy |
| **F1** | Harmonic mean of precision and recall: 2PR / (P + R) |
| **Confidence threshold** | Minimum confidence for a prediction to be kept. Raising it raises precision but lowers recall |
| **Confusion matrix** | Rows/columns are classes; the diagonal shows correct predictions and off-diagonal cells show confusions between classes |
 
## Caveats on these numbers
 
- **Validation set used for model selection.** `best.pt` was chosen on the validation set, and about 17 runs were evaluated on it while iterating, so the reported metrics are somewhat optimistic. There is no separate held-out test split.
- **Possible train/val leakage.** Images came from sequential walkthroughs and were shuffled before splitting, so near-identical neighbouring frames may appear in both sets. Evaluating on the later video clips, or splitting by aisle or by date, would be a more honest test.
- **Small dataset.** 500 images (about 100 for validation) is small, so per-class numbers for rare classes are noisy. Ultralytics recommends 1,500+ images per class for best results.
- **Single environment.** Results are for one library and may not transfer elsewhere.
 
## Reproducing Train17
 
1. Get the dataset ([data/DATASET.md](../data/DATASET.md)) and point `capstone2.yaml` at it.
2. Run the training command in the Setup table.
3. Your run should end near epoch 165 with a best epoch around 115. Small differences are normal because of random initialisation and augmentation.
 