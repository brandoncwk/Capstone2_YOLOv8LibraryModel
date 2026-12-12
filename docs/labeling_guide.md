# Labelling Guide

How the dataset was labelled in [CVAT](https://github.com/cvat-ai/cvat), and why each class exists. The class set was designed around one question: **what could block or endanger a low-mounted robot with a LiDAR, and what does it need to see to choose an aisle?**

## Summary

| | |
|---|---|
| Tool | CVAT (cloud-hosted) |
| Annotation type | Object detection (bounding boxes) |
| Export format | YOLO 1.1 |
| Final classes | 15 |
| Camera | Intel RealSense D435i RGB, mounted 316 mm above the floor |
| Environment | Open Shelf and Harvard sections, Tun Hussein Onn Library, Sunway University |
| Survey date | 21 September 2023 |

**Why bounding boxes?** Whole-image classification doesn't say *where* things are, and instance segmentation costs more labelling effort and compute. Bounding-box detection was the best balance between accuracy and speed for a robot that needs real-time inference.

## Design principles

- **Class set based on robot risk.** Each class is either an obstacle that can block or damage the robot (or hurt someone), or a cue the robot uses to pick a path.
- **Same camera, same viewpoint.** Training images are captured at the robot's expected height so the model sees what the robot will see.
- **Tight boxes.** Following Ultralytics guidance, each object is enclosed in a tightly fitting box for better localisation.
- **Granular classes over one vague class.** Splitting `Pathway` into specific types improved results substantially (see [experiments.md](experiments.md)).
- **Avoid very rare classes.** `Signboard` was removed because rare labels can skew training.
- **Background images.** Images with no objects of interest are included in the dataset to reduce false positives.
- **Reusability.** The label set is meant to be reusable for other obstacle-avoidance projects in library environments.

## Final classes (15)

### Obstacles and objects

| Class | What it is | Why it matters to the robot |
|---|---|---|
| **Person** | Anyone standing or walking in the library area | Pedestrians can collide with the robot; people browsing shelves can block an aisle |
| **Chair** | An *unoccupied* chair belonging to a study area | Misplaced chairs obstruct paths and may be missed by sensors |
| **Trolley** | A book-return trolley | Often left at aisle ends, blocking exits; positions are random |
| **Column** | Structural columns of various sizes and designs | Some fully block a passageway; some have floating workstations that low-mounted LiDAR can't see |
| **Stool** | Wheeled step stool for reaching high books | Only in certain aisles; unattended stools can block paths |
| **Protruding Book** | Irregular or long books sticking out of shelves | Can snag taller robots; invisible to LiDAR mounted low |
| **Garbage Bin** | Either of the two bin styles in the library | Positions shift when emptied, which can disagree with the LiDAR-generated map |
| **Study Area** | Hot-desk / cubicle study areas (may be empty or occupied) | The robot should not enter these areas |
| **Bag** | Backpacks, tote bags and similar placed on the floor | Can entangle the robot or block it; tipped-over bags may be missed by LiDAR |
| **Device Charging Area** | Standing desks at the rear of the library, used for charging devices | Added to distinguish it from cubicle-style `Study Area` |

### Pathway types

These describe how an aisle looks from the robot's current position, so downstream logic can decide whether to go in, or to reposition first.

| Class | Definition |
|---|---|
| **Near Path Entry** | A clearly defined aisle entry, with the path exit visible to the robot, in the **immediate** row |
| **Near Path Exit** | A clearly defined aisle exit visible to the robot, in the **immediate** row |
| **Far Path Entry** | A clearly defined entry whose exit is visible, in the **subsequent** row, behind the near exit |
| **Far Path Exit** | A clearly defined exit in the **subsequent** row, behind the far entry |
| **Path Entry Narrow Angled** | A narrow or angled aisle where no exit is visible. The robot should reposition until an exit is visible, at which point the aisle becomes an "Entry" type |

Intended use: business logic can examine pathway detections together with obstacle detections (e.g. a `Trolley` at a `Near Path Exit`) and decide whether an aisle is safe to traverse.

## Labelling rules

Rules documented in the project:

1. Draw tight boxes around every object of interest in the frame.
2. Use the class definitions above. For pathways, label by how the aisle is seen from the robot's current position (near/far, entry/exit, narrow/angled).
3. Label `Chair` only for unoccupied chairs.
4. Don't label signboards (class removed).

<!-- TODO: add the conventions you actually followed. Reviewers value this section.
     Examples of what to document, if applicable:
     - How you handled partially visible / truncated objects (label them? minimum visible fraction?)
     - How you handled heavily occluded objects
     - Whether a person sitting at a desk counts as `Person`, and how `Study Area` boxes were drawn when people/chairs were inside them
     - How you labelled multiple adjacent identical objects (one box each vs grouped)
     - How you handled objects at the image edge
     - Minimum object size you labelled (important for Protruding Book)
     - Whether the boxes were axis-aligned in the final export (see note below)
-->

> **Note on rotated boxes:** the report states that boxes were "rotated in line with objects" for a tighter fit. Standard YOLO detection labels use axis-aligned boxes, so if CVAT exported rotated boxes into YOLO format they would have been converted to an enclosing axis-aligned box. **[TODO: confirm what ended up in the exported labels and state it here.]**

## Class history

The label set changed between the first and final models.

| Change | Reason |
|---|---|
| `Pathway` replaced by 5 specific pathway classes (Near/Far Entry/Exit, Narrow Angled) | A single generic class was too ambiguous; granular labels can improve performance and match the navigation decision |
| `Signboard` removed | Rare class that could skew results |
| `Device Charging Area` added | A distinct obstacle type that was confusable with `Study Area` |
| Labelling made more consistent (tighter fit) | Initial annotation was inconsistent |

The initial label set had 11 classes (the 9 obstacle classes above, plus `Pathway` and `Signboard`).

## Known labelling-related issues

- **Study Area:** close-up views of hot desks produced multiple duplicate detections. A more specific labelling scheme per viewpoint may help.
- **Chair vs Study Area:** chairs overlap with study areas, so the model sometimes confuses them.
- **Pathway types:** the five pathway classes look alike, and `Near Path Entry` is the most confused (class mAP50 = 0.555).
- **Protruding Book:** small, thin, and inconsistent in appearance, which makes it hard to label and to detect.

## Privacy

Images of the library may include students. **[TODO: describe your approach, such as face blurring, permission, or the cropped/limited release of images containing `Person`.]**
