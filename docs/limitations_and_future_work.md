# Limitations and Future Work

An honest account of where the model falls short and what would improve it. Numbers are from the Train17 validation run (93 images, 557 instances); see [experiments.md](experiments.md).

## Limitations

### Data

- **Small dataset.** 500 labelled images from a single library. Ultralytics recommends 1,500+ images and about 10,000 instances per class.
- **Very few examples of some classes.** `Stool` and `Device Charging Area` have only 4 validation instances each, and `Near Path Entry` has 11, so their scores are noisy.
- **One place, one survey period.** Lighting, crowd levels, layouts and rearranged furniture may differ at other times or in other libraries.
- **Single camera and height.** The model is tuned to the D435i RGB sensor mounted at about 316 mm.

### Evaluation

- **No separate test set.** `best.pt` was selected on the validation set, and about 17 runs were compared on it, so the reported numbers are somewhat optimistic.
- **Possible near-duplicates across splits.** Images were taken while moving through the same aisles and then shuffled before splitting, so similar views may appear in both train and validation.
- **Qualitative video testing only.** The later video clips were checked visually; there are no metrics for them.

### Model behaviour

| Issue | Evidence | Likely cause |
|---|---|---|
| `Protruding Book` is often missed | recall 0.325 (precision 0.846); 51 validation instances | Thin, irregular objects, downscaled from 1280 to 640 px. Not a lack of examples |
| `Near Path Entry` is unreliable | precision 0.505, only 11 validation instances | Looks like the other pathway types; too few examples |
| Loose boxes for some classes | mAP50 vs mAP50-95: `Person` 0.766 vs 0.432, `Bag` 0.648 vs 0.417 | Variable shapes, occlusion, labelling consistency |
| `Study Area` gives duplicate detections in close-ups | seen in still-image tests | Large overlapping regions; labelling scheme may need to be more specific |
| `Chair` confused with `Study Area` | confusion matrix | Chairs sit inside study areas |
| Motion blur breaks detection | video tests | No blurred examples in the training data |

### Deployment

- **Live inference at 30 FPS was too slow on the development laptop** with YOLOv8m. On the training workstation's GTX 1080 the model takes about 8 ms per image (batched validation), so the bottleneck was the laptop, not the model. Latency on real robot hardware is untested.
- **Depth is unused.** The model says *what* and *where* in the image, but not *how far*.
- **The decision logic is not implemented.** There is a detector, but no "go / don't go" layer yet.
- **No robot integration.** Nothing was run on a real robot or in ROS.

### Ethics and privacy

- Images in a public library can include students and staff. The `Person` class detects presence only. Check the privacy notes in [../data/DATASET.md](../data/DATASET.md).

## Future work

Roughly ordered by value for effort:

| # | Idea | Why | Effort |
|---|---|---|---|
| 1 | **Fix evaluation.** Create a held-out test set split by aisle or by day (the later video clips are a good start) and report results on it | Gives honest numbers and removes the near-duplicate concern | Low |
| 2 | **Improve `Protruding Book`.** Test a larger input size (960 or 1280 px), add more close-up examples, and check box tightness on thin objects | Targets the biggest recall gap | Medium |
| 3 | **Enrich weak classes.** Collect more `Near Path Entry`, `Stool` and `Device Charging Area` examples, and standardise `Study Area` labelling | Raises the lowest and noisiest scores | Medium |
| 4 | **Add motion-blur data.** Capture or synthesise blurred frames for training | Fixes the clearest failure in the video tests | Low |
| 5 | **Measure and reduce latency.** Benchmark YOLOv8n/s/m on target hardware; try ONNX or TensorRT export, a lower frame rate or a smaller input size | Needed for real-time use on a robot | Medium |
| 6 | **Use depth.** Combine the D435i depth stream with detections to estimate distance to each obstacle | Turns "there is a trolley" into "there is a trolley 1.2 m ahead" | Medium to high |
| 7 | **Implement the decision logic.** A small node that reads detections and outputs go / don't-go for an aisle, with simple rules like those in [methodology.md](methodology.md) | Shows the system end to end | Medium |
| 8 | **ROS 2 integration.** Publish detections as a ROS 2 topic that the navigation stack can consume | Makes it usable on real robots | Medium to high |
| 9 | **Multi-robot sharing.** Let one robot tell others that an aisle is blocked | Extends the idea beyond a single robot | High |
| 10 | **Broader data.** More libraries, lighting conditions and times of day, and re-check newer YOLO versions | Tests generalisation | High |

## What I would do differently

- Hold out a test set from the start, split by location rather than at random.
- Log every training run (what changed and the mAP50) so the Train04 to Train17 improvement can be attributed to specific changes.
- Capture at least a few hundred more images of the rare classes before the first training run.
- Record the exact software environment (versions of Python, PyTorch and Ultralytics) at training time.
