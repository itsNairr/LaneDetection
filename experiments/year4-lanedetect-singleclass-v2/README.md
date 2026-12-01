# Year 4 Single-Class v2 Run Analysis

This run represents the earlier v2 single-class `yolo11m-seg.pt` milestone trained on `2024-11-05` for the `Lane` class. Training started from `./lanedetectionv2.pt` on the `Lane-Marking-Detection-2` dataset before the later v3 runs moved to `Lane-Marking-Detection-5`. Its [best.pt](best.pt) checkpoint reached `0.8135` Mask mAP50 (mean Average Precision at 50% overlap) and `0.5109` Mask mAP50-95.

## Training Configuration

Training ran using Ultralytics `8.3.27` on `Lane-Marking-Detection-2` (original output directory `runs/segment/train16`). It ran for 317 epochs (5.88 hours total) and stopped early under `patience: 100` (epochs without improvement before early stopping) after peaking at epoch 217.

| Parameter | Value |
| --- | --- |
| Base model | `./lanedetectionv2.pt` |
| Dataset | `/home/jovyan/Lane-Marking-Detection-2/data.yaml` (1 class: `Lane`) |
| Configured epochs / patience | 1500 / 100 |
| Epochs completed | 317 (5.88 hours total) |
| Batch size / image size | 16 / 640 |
| Optimizer / learning rate | auto / lr0=0.01, lrf=0.01 |
| Mosaic / close_mosaic | 1.0 / 10 |

## Training Metrics

The best fitness checkpoint (`best.pt`) and peak Box mAP50-95 landed at epoch 217 (4.02 hours). Mask mAP50 peaked earlier at epoch 118 (`0.8203`), and Mask mAP50-95 peaked slightly later at epoch 220 (`0.5134`). In [MaskF1_curve.png](MaskF1_curve.png), the F1 score (a balance of precision and recall) reached `0.78` at confidence `0.446`, and [confusion_matrix_normalized.png](confusion_matrix_normalized.png) shows `0.78` recall (`0.22` missed as background).

| Checkpoint | Epoch | Time (h) | Box P | Box R | Box mAP50 | Box mAP50-95 | Mask P | Mask R | Mask mAP50 | Mask mAP50-95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Epoch 1 | 1 | 0.02 | 0.8923 | 0.7752 | 0.8243 | 0.6403 | 0.8714 | 0.7232 | 0.7733 | 0.4574 |
| Best Mask mAP50 | 118 | 2.19 | 0.9065 | 0.7626 | 0.8598 | 0.6791 | 0.8805 | 0.7230 | 0.8203 | 0.5059 |
| Best Fitness (best.pt) | 217 | 4.02 | 0.8810 | 0.7698 | 0.8581 | 0.6857 | 0.8590 | 0.7151 | 0.8135 | 0.5109 |
| Best Mask mAP50-95 | 220 | 4.08 | 0.8898 | 0.7594 | 0.8567 | 0.6831 | 0.8481 | 0.7209 | 0.8133 | 0.5134 |
| Last epoch | 317 | 5.88 | 0.8955 | 0.7599 | 0.8572 | 0.6780 | 0.8566 | 0.7164 | 0.8104 | 0.5078 |

## Training Dynamics and Comparison

Three patterns in [results.png](results.png) and [labels.jpg](labels.jpg) explain how this run behaved compared to [year4-lanedetect-singleclass-v3](../year4-lanedetect-singleclass-v3/README.md) and [year4-lanedetect-singleclass-v3-finetuned](../year4-lanedetect-singleclass-v3-finetuned/README.md):

- Warm start and warmup bump: Because training resumed from `./lanedetectionv2.pt`, epoch 1 opened at `0.7733` Mask mAP50. Training losses bumped briefly during the initial warmup epochs before settling down.
- Mask-boundary overfitting (memorizing training data while validation error rises): In [results.png](results.png), `val/seg_loss` reached its minimum (`1.0855`) at epoch 10. It climbed steadily to `1.4699` by epoch 317. Even with rising mask loss, Mask mAP50-95 kept improving until epoch 220.
- Dataset version difference: v2 scored higher than v3 (`0.8135` vs `0.7755` Mask mAP50) on `Lane-Marking-Detection-2` (~13,800 instances in [labels.jpg](labels.jpg)). The v3 runs trained on `Lane-Marking-Detection-5` (~15,700 instances), so their validation scores are not on the same split.

## Plots and Validation Visuals

![Training Results](results.png)

![Normalized Confusion Matrix](confusion_matrix_normalized.png)

![Mask Precision-Recall Curve](MaskPR_curve.png)

![Mask F1 Curve](MaskF1_curve.png)

![Label Distribution](labels.jpg)

![Validation Batch 0 Ground Truth](val_batch0_labels.jpg)

![Validation Batch 0 Predictions](val_batch0_pred.jpg)
