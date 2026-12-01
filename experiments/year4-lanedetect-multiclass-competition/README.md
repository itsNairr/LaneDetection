# Year 4 Multiclass Competition Run Analysis

This run trained the final 8-class `yolo11m-seg.pt` model used by Queen's AutoDrive for GM SAE AutoDrive Challenge II Year 4. Its [best.pt](best.pt) checkpoint is byte-for-byte identical to [laneDetection.pt](../../ros2/lane_detection_pkg/models/laneDetection.pt). The ROS 2 package uses these 8 classes to assign grayscale pixel IDs (`0` through `7`) and publish `Limit Line` detections on `/stopline`.

## Training Configuration

Training ran on `2025-02-24` using Ultralytics `8.3.78` on the `year-4-lane-detection-4` dataset (original output directory `runs/segment/train31`). The configuration enabled AutoBatch (`batch: -1`) and ran for 160 epochs (21.18 hours). Training stopped early because validation fitness did not improve for 50 consecutive epochs (`patience: 50`, epochs without improvement before early stopping).

| Parameter | Value |
| --- | --- |
| Base model | `./yolo11m-seg.pt` |
| Dataset | `/home/jovyan/year-4-lane-detection-4/data.yaml` (8 classes) |
| Configured epochs / patience | 300 / 50 |
| Epochs completed | 160 (21.18 hours total) |
| Batch size / image size | -1 (AutoBatch) / 640 |
| Optimizer / learning rate | auto / lr0=0.01, lrf=0.01 |
| Mosaic / close_mosaic | 1.0 / 10 |

## Overall Metrics

The best overall checkpoint (`best.pt`) occurred at epoch 110 (14.56 hours). Individual mask metrics peaked at epoch 26 for mAP50 (mean Average Precision at 50% overlap) and epoch 154 for mAP50-95. F1 score (a balance of precision and recall) peaked at `0.60` across all classes at confidence `0.389` in [MaskF1_curve.png](MaskF1_curve.png).

| Checkpoint | Epoch | Time (h) | Box P | Box R | Box mAP50 | Box mAP50-95 | Mask P | Mask R | Mask mAP50 | Mask mAP50-95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Epoch 1 | 1 | 0.14 | 0.6446 | 0.5301 | 0.5538 | 0.3867 | 0.6354 | 0.4817 | 0.5029 | 0.2591 |
| Best Mask mAP50 | 26 | 3.46 | 0.7842 | 0.6177 | 0.6725 | 0.4843 | 0.7019 | 0.5546 | 0.5964 | 0.3338 |
| Best Fitness (best.pt) | 110 | 14.56 | 0.7649 | 0.6220 | 0.6705 | 0.4961 | 0.6848 | 0.5460 | 0.5858 | 0.3411 |
| Best Mask mAP50-95 | 154 | 20.38 | 0.7810 | 0.6008 | 0.6647 | 0.4895 | 0.7085 | 0.5325 | 0.5859 | 0.3431 |
| Last epoch | 160 | 21.18 | 0.7837 | 0.5992 | 0.6639 | 0.4889 | 0.7082 | 0.5313 | 0.5857 | 0.3422 |

## Per-Class Performance

Per-class accuracy varies across the 8 markings in [BoxPR_curve.png](BoxPR_curve.png), [MaskPR_curve.png](MaskPR_curve.png), and [confusion_matrix_normalized.png](confusion_matrix_normalized.png). Primary lane lines (`Yellow - Double`, `White - Solid`, and `Yellow - Solid`) reach `0.684` to `0.729` Mask mAP50. Small or thin markings (`Turn Arrow`, `White - Dashed`, and `Limit Line`) pull down the all-class mean (`0.584`).

| Class ID | Class Name | Box mAP50 | Mask mAP50 | Normalized Recall | Main Error Pattern |
| --- | --- | --- | --- | --- | --- |
| 0 | Curb | 0.603 | 0.586 | 0.67 | 0.33 missed as background |
| 1 | Limit Line | 0.561 | 0.492 | 0.61 | 0.37 missed as background |
| 2 | Turn Arrow | 0.478 | 0.425 | 0.48 | 0.49 missed as background |
| 3 | White - Dashed | 0.663 | 0.478 | 0.61 | 0.38 missed as background |
| 4 | White - Solid | 0.700 | 0.695 | 0.71 | 0.24 missed as background |
| 5 | Yellow - Dashed | 0.792 | 0.580 | 0.68 | 0.20 missed, 0.12 predicted as White - Dashed |
| 6 | Yellow - Double | 0.865 | 0.729 | 0.82 | 0.15 missed as background |
| 7 | Yellow - Solid | 0.703 | 0.684 | 0.64 | 0.21 missed, 0.07 as White - Solid, 0.06 as Yellow - Double |

## Training Dynamics and Error Analysis

Three patterns in the logs and plots explain the final performance of this run:

- Early mask overfitting (memorizing training data while validation error rises): In [results.png](results.png), `val/seg_loss` hits its minimum (`1.1819`) at epoch 26. It then climbs to `1.3323` by epoch 160. Meanwhile, `train/seg_loss` drops from `1.2151` to `0.8493`. Bounding-box localization kept improving until epoch 104 (`0.4974` Box mAP50-95), so `best.pt` was selected at epoch 110.
- Class imbalance: In [labels.jpg](labels.jpg), `White - Dashed` has over 60,000 instances and `White - Solid` has roughly 32,000. By contrast, `Yellow - Dashed` has under 2,000 and `Turn Arrow` has roughly 6,000. Fewer training examples for rare markings contribute to lower recall on `Turn Arrow` (`0.48`).
- Background misses and color confusion: The largest error mode across every class is missed detections against the background (`15%` to `49%` false negatives). Between classes, `Yellow - Dashed` is confused with `White - Dashed` `12%` of the time. `Yellow - Solid` is confused with `White - Solid` (`7%`) and `Yellow - Double` (`6%`).

## Plots and Validation Visuals

![Training Results](results.png)

![Normalized Confusion Matrix](confusion_matrix_normalized.png)

![Mask Precision-Recall Curve](MaskPR_curve.png)

![Box Precision-Recall Curve](BoxPR_curve.png)

![Mask F1 Curve](MaskF1_curve.png)

![Label Distribution](labels.jpg)

![Validation Batch 0 Ground Truth](val_batch0_labels.jpg)

![Validation Batch 0 Predictions](val_batch0_pred.jpg)
