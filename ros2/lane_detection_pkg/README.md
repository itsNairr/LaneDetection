# lane_detection_pkg (ROS 2)

`lane_detection_pkg` is the deployed ROS 2 Python package. The `lane_detection` node in [lane_detection.py](lane_detection_pkg/lane_detection.py) loads [laneDetection.pt](models/laneDetection.pt). It runs 8-class `yolo11m-seg` segmentation at `imgsz=1280`, publishes grayscale class masks, and publishes `Limit Line` detections for stopline handling.

## Node Architecture

The node converts incoming camera frames into class-indexed masks and stopline bounding boxes in one inference pass.

```mermaid
flowchart LR
    C["/cameras/center (active)"] --> N["lane_detection node (yolo11m-seg @ 1280px)"]
    L["/cameras/left (optional)"] -.-> N
    R["/cameras/right (optional)"] -.-> N
    N --> MC["lane_detection_mask_center (mono8)"]
    N --> ML["lane_detection_mask_left (mono8)"]
    N --> MR["lane_detection_mask_right (mono8)"]
    N --> SL["stopline (autodrive_msgs/Detection)"]
```

For each image callback, `process_camera_image` converts the `bgr8` frame to RGB and runs `self.model` with `imgsz=1280`. It initializes a `mono8` mask to `255` (background), resizes each mask (`> 0.5` with nearest-neighbor interpolation), and writes class IDs `0` through `7`. Every detection labeled `Limit Line` is also appended to an `autodrive_msgs/msg/Detection` message as a `Stopline` entry.

## ROS 2 Interfaces

Camera subscriptions use a best-effort QoS (Quality of Service, rules for message delivery) profile with `KEEP_LAST`, `depth=1`, `BEST_EFFORT`, `VOLATILE`, and `AUTOMATIC` liveliness. Only `/cameras/center` is active in `__init__`, while `/cameras/left`, `/cameras/right`, and an `ApproximateTimeSynchronizer` block remain commented in [lane_detection.py](lane_detection_pkg/lane_detection.py).

| Direction | Topic | Message Type | Status / Queue | Purpose |
| --- | --- | --- | --- | --- |
| Subscription | `/cameras/center` | `sensor_msgs/msg/Image` | Active (`depth=1`, best-effort) | Center camera RGB frames (`bgr8`) |
| Subscription | `/cameras/left` | `sensor_msgs/msg/Image` | Commented out in code | Left camera RGB frames via `left_camera_callback` |
| Subscription | `/cameras/right` | `sensor_msgs/msg/Image` | Commented out in code | Right camera RGB frames via `right_camera_callback` |
| Publisher | `lane_detection_mask_center` | `sensor_msgs/msg/Image` (`mono8`) | Active (queue `10`) | Center camera grayscale class mask |
| Publisher | `lane_detection_mask_left` | `sensor_msgs/msg/Image` (`mono8`) | Active (queue `10`) | Left camera grayscale class mask |
| Publisher | `lane_detection_mask_right` | `sensor_msgs/msg/Image` (`mono8`) | Active (queue `10`) | Right camera grayscale class mask |
| Publisher | `stopline` | `autodrive_msgs/msg/Detection` | Active (queue `10`) | `Limit Line` bounding boxes and confidence scores |

For `stopline` messages, each `Stopline` entry stores `xyxy[0]` in `center.position.y`, `xyxy[3]` in `center.position.z`, `xywh[2]` in `size.y`, `xywh[3]` in `size.z`, and the box confidence in `stopline_confidence`. The node does not listen to TF2 transforms directly because downstream nodes perform BEV (Bird's-Eye View, a top-down road image) projection.

## Mask Pixel Encoding

Each pixel in the published `mono8` mask images stores an integer class ID from `0` to `7` or `255` for background.

| Pixel Value | Class Name | Notes |
| --- | --- | --- |
| 0 | Curb | Road curb boundary |
| 1 | Limit Line | Also published on `stopline` |
| 2 | Turn Arrow | Painted turn arrow |
| 3 | White - Dashed | Dashed white lane line |
| 4 | White - Solid | Solid white lane line |
| 5 | Yellow - Dashed | Dashed yellow lane line |
| 6 | Yellow - Double | Double yellow center line |
| 7 | Yellow - Solid | Solid yellow lane line |
| 255 | Background | Unclassified pixels |
