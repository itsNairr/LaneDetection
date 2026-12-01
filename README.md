# Lane Detection for GM SAE AutoDrive Challenge II (Year 4)

The GM SAE AutoDrive Challenge II is a four-year autonomous vehicle competition run by General Motors (GM) and SAE International. Ten North American university teams modify a Chevrolet Bolt EUV to drive urban courses at SAE Level 4 (full automation inside a defined area). Annual track competitions take place at Mcity, a vehicle test facility at the University of Michigan in Ann Arbor, Michigan.

## Purpose and Localization Pipeline

The lane detection system classifies road markings from vehicle cameras and prepares them for BEV (Bird's-Eye View, a top-down road image) projection. The vehicle state estimator (the module that tracks position and heading) matches those top-down markings against an exact Mcity lane map. This map matching lets the car localize itself on the track.

The pipeline converts raw camera frames into semantic lane data through three stages:

1. Camera inference: The ROS 2 node in [lane_detection.py](ros2/lane_detection_pkg/lane_detection_pkg/lane_detection.py) reads `/cameras/center`, `/cameras/left`, and `/cameras/right`. It runs `yolo11m-seg` inference at `imgsz=1280` using [laneDetection.pt](ros2/lane_detection_pkg/models/laneDetection.pt).
2. Mask and stopline publishing: The node writes class IDs `0` through `7` into grayscale images on `/lane_detection_mask_center`, `/lane_detection_mask_left`, and `/lane_detection_mask_right`. It also publishes `Limit Line` detections on `/stopline`.
3. Top-down projection: The projection scripts in [scripts/birdseyeview](scripts/birdseyeview) and [LD_PreROS.py](scripts/pre_ros/LD_PreROS.py) undistort frames with camera intrinsics and warp masks into BEV coordinates.

## Model Selection

We evaluated SAM 2, FastSAM, and YOLO11 before selecting `yolo11m-seg.pt` (YOLO11 medium instance segmentation, 22.4M parameters, 123.3 GFLOPs) for deployment. Both SAM 2 and FastSAM produce class-agnostic segmentation masks (pixel-level object outlines without class labels). Because our state estimator needs exact lane types, those models require an extra classification stage. By contrast, `yolo11m-seg.pt` outputs all 8 classes in one real-time pass.

| Model | Parameters | Speed Reference | Class Output | Official Source |
| --- | --- | --- | --- | --- |
| SAM 2 (sam2.1_hiera_tiny to large) | 38.9M to 224.4M | 91.2 to 39.5 FPS (A100, torch.compile) | Class-agnostic, prompt-based | [facebookresearch/sam2](https://github.com/facebookresearch/sam2) |
| FastSAM (FastSAM-s / FastSAM-x) | ~11.8M / ~68M | ~40 ms on RTX 3090 (FastSAM-x) | Class-agnostic, prompt-filtered | [Ultralytics FastSAM](https://docs.ultralytics.com/models/fast-sam) |
| YOLO11 (yolo11m-seg.pt, selected) | 22.4M | 6.3 ms on T4 TensorRT 10 (640x640) | Direct 8-class segmentation | [Ultralytics YOLO11](https://docs.ultralytics.com/models/yolo11) |

SAM 2 and FastSAM were too heavy or needed prompts at runtime. Therefore, `yolo11m-seg.pt` gave the best balance of speed and accuracy on the vehicle GPU. On COCO val2017 at 640x640, `yolo11m-seg` scores `51.5` Box mAP50-95 and `41.5` Mask mAP50-95 (mAP means mean Average Precision, an overall accuracy score). We still used SAM offline alongside YOLO in [annotate.ipynb](training/annotate.ipynb) to speed up dataset labeling.

## Training Progression

Training started with a single `Lane` class on `Lane-Marking-Detection-5` to test mask segmentation on straight roads. We then realized the state estimator needs exact marking types, such as `Yellow - Double`, `White - Dashed`, `Curb`, or `Limit Line`. Those types let it match detections to the Mcity track map. Switching to 8-class training on `year-4-lane-detection-4` produced lower mAP numbers than single-class training because of three factors:

1. Equal 8-class averaging: Single-class runs score only `Lane`, while multi-class runs average mAP across 8 separate classes. Strong classes like `Yellow - Double` (`0.729` Mask mAP50) and `White - Solid` (`0.695`) are averaged with `Turn Arrow` (`0.425`) and `White - Dashed` (`0.478`).
2. Harder multi-camera competition scenes: The single-class validation frames show clean straight roads. By contrast, `year-4-lane-detection-4` contains real `center`, `right`, and `long` camera views from intersections and construction zones. The 8-class dataset also has heavy imbalance, from over 60,000 `White - Dashed` labels down to under 2,000 `Yellow - Dashed` labels.
3. Shorter run and early overfitting: Overfitting (memorizing training data while validation error rises) appeared earlier on the 8-class dataset. Validation segmentation loss climbed after epoch 26, and training stopped at epoch 160 under `patience: 50` (epochs without improvement before early stopping).

## Experiment Runs

Four `yolo11m-seg` training runs live in [experiments](experiments), each with its weights, `args.yaml`, `results.csv`, plots, and an analysis document. The v2 and v3 runs used separate single-class dataset versions, so their scores reflect different validation splits. In the v3 single-class runs, `N` stood for new (trained fresh from `yolo11m-seg.pt`) and `ft` stood for fine-tuning (continuing training from earlier custom weights).

| Run | Dataset | Classes | Starting Weights | Epochs Run (Best) | Best Box mAP50 | Best Mask mAP50 | Best Mask mAP50-95 | Analysis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| year4-lanedetect-multiclass-competition | year-4-lane-detection-4 | 8 classes | yolo11m-seg.pt | 160 (110) | 0.6705 | 0.5858 | 0.3411 | [Multiclass Analysis](experiments/year4-lanedetect-multiclass-competition/README.md) |
| year4-lanedetect-singleclass-v3 | Lane-Marking-Detection-5 | 1 (Lane) | yolo11m-seg.pt | 869 (669) | 0.8120 | 0.7755 | 0.4952 | [Single-Class v3 Analysis](experiments/year4-lanedetect-singleclass-v3/README.md) |
| year4-lanedetect-singleclass-v3-finetuned | Lane-Marking-Detection-5 | 1 (Lane) | lanedetectionv2.pt | 550 (450) | 0.8086 | 0.7654 | 0.4815 | [Single-Class v3 Finetuned Analysis](experiments/year4-lanedetect-singleclass-v3-finetuned/README.md) |
| year4-lanedetect-singleclass-v2 | Lane-Marking-Detection-2 | 1 (Lane) | lanedetectionv2.pt | 317 (217) | 0.8581 | 0.8135 | 0.5109 | [Single-Class v2 Analysis](experiments/year4-lanedetect-singleclass-v2/README.md) |

Run highlights:

- [year4-lanedetect-multiclass-competition](experiments/year4-lanedetect-multiclass-competition/README.md): This is the final competition model, and its `best.pt` matches [laneDetection.pt](ros2/lane_detection_pkg/models/laneDetection.pt) (SHA-256 `6593241774bfbcff`). It detects all 8 road marking classes and feeds stoplines and class-indexed masks to the ROS 2 stack.
- [year4-lanedetect-singleclass-v3](experiments/year4-lanedetect-singleclass-v3/README.md): Trained fresh from `yolo11m-seg.pt` for 869 epochs over 16.50 hours. It reached `0.7755` Mask mAP50 and `0.4952` Mask mAP50-95 on `Lane-Marking-Detection-5`.
- [year4-lanedetect-singleclass-v3-finetuned](experiments/year4-lanedetect-singleclass-v3-finetuned/README.md): Fine-tuned from `lanedetectionv2.pt` for 550 epochs over 10.48 hours, it converged faster (8.58 hours vs 12.71 hours). However, it peaked slightly lower (`0.4815` Mask mAP50-95).
- [year4-lanedetect-singleclass-v2](experiments/year4-lanedetect-singleclass-v2/README.md): Earlier single-class milestone trained on `Lane-Marking-Detection-2` from `./lanedetectionv2.pt` for 317 epochs over 5.88 hours. It reached `0.8135` Mask mAP50 and `0.5109` Mask mAP50-95 at epoch 217.

![Multiclass Validation Predictions](experiments/year4-lanedetect-multiclass-competition/val_batch0_pred.jpg)

## Repository Structure

The repository groups training experiments, the deployed ROS 2 node, notebooks, utility scripts, and archived prototypes into clear directories.

```text
LaneDetection/
├── ros2/
│   └── lane_detection_pkg/                        # Deployed ROS 2 Humble perception node and weights
├── experiments/
│   ├── year4-lanedetect-multiclass-competition/   # Final 8-class competition run (deployed)
│   ├── year4-lanedetect-singleclass-v3/           # Fresh single-class v3 run
│   ├── year4-lanedetect-singleclass-v3-finetuned/ # Fine-tuned single-class v3 run
│   └── year4-lanedetect-singleclass-v2/           # Earlier single-class v2 run
├── training/                                      # Dataset auto-annotation and YOLO11 training notebooks
├── scripts/                                       # Bird's-eye view homography, projection, video, and archive scripts
├── requirements.txt
└── README.md
```

Each folder serves a specific part of the workflow:

- [ros2/lane_detection_pkg](ros2/lane_detection_pkg/README.md): Contains the ROS 2 Python node, [laneDetection.pt](ros2/lane_detection_pkg/models/laneDetection.pt), topic documentation, and [system_architecture.svg](ros2/lane_detection_pkg/system_architecture.svg).
- [experiments](experiments): Stores full Ultralytics training artifacts (`args.yaml`, `results.csv`, `best.pt`, `last.pt`, and evaluation plots) alongside one analysis `README.md` per run.
- [training](training): Contains [annotate.ipynb](training/annotate.ipynb) for YOLO and SAM auto-labeling and [trainyolo11dataset.ipynb](training/trainyolo11dataset.ipynb) for dataset download and training.
- [scripts](scripts): Contains pre-ROS inference in [LD_PreROS.py](scripts/pre_ros/LD_PreROS.py), camera projection math in [pixel_projection.py](scripts/pixel_projection.py), video tools ([yoloseg.py](scripts/yoloseg.py), [yoloseg-bird.py](scripts/yoloseg-bird.py)), and four BEV homography scripts in [scripts/birdseyeview](scripts/birdseyeview).
- [scripts/archive](scripts/archive): Stores four legacy files.
