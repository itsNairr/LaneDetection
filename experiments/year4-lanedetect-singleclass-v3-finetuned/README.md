# Year 4 Single-Class v3 Finetuned Run Analysis

This run applied fine-tuning (continuing training from earlier custom weights) from `./lanedetectionv2.pt` on the `Lane` class. See [year4-lanedetect-singleclass-v2](../year4-lanedetect-singleclass-v2/README.md) for the earlier v2 stage on `Lane-Marking-Detection-2`. It reached its best checkpoint in 8.58 hours compared to 12.71 hours for the fresh v3 run. However, it peaked slightly lower (`0.4815` vs `0.4952` Mask mAP50-95).

## Training Configuration

Training ran on `2024-12-01` using Ultralytics `8.3.39` on the same `Lane-Marking-Detection-5` dataset used by the fresh v3 run (original output directory `runs/segment/train19`). It ran for 550 epochs (10.48 hours total) before stopping early under `patience: 100` (epochs without improvement before early stopping).

| Parameter | Value |
| --- | --- |
| Base model | `./lanedetectionv2.pt` (custom v2 lane weights) |
| Dataset | `/home/jovyan/Lane-Marking-Detection-5/data.yaml` (1 class: `Lane`) |
| Configured epochs / patience | 1500 / 100 |
| Epochs completed | 550 (10.48 hours total) |
| Batch size / image size | 16 / 640 |
| Optimizer / learning rate | auto / lr0=0.01, lrf=0.01 |
| Mosaic / close_mosaic | 1.0 / 10 |

## Training Metrics

Because training began from `lanedetectionv2.pt`, epoch 1 started higher than the fresh v3 run (`0.7036` vs `0.6807` Mask mAP50). The best fitness checkpoint (`best.pt`) landed at epoch 450 (8.58 hours). In [MaskF1_curve.png](MaskF1_curve.png), the F1 score (a balance of precision and recall) peaked at `0.74` at confidence `0.527`. In [confusion_matrix_normalized.png](confusion_matrix_normalized.png), `Lane` recall reached `0.74` (`0.26` missed as background).

| Checkpoint | Epoch | Time (h) | Box P | Box R | Box mAP50 | Box mAP50-95 | Mask P | Mask R | Mask mAP50 | Mask mAP50-95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Epoch 1 | 1 | 0.02 | 0.8381 | 0.6946 | 0.7464 | 0.5589 | 0.8116 | 0.6582 | 0.7036 | 0.3841 |
| Best Mask mAP50 | 374 | 7.13 | 0.8722 | 0.7251 | 0.8105 | 0.6312 | 0.8566 | 0.6651 | 0.7696 | 0.4790 |
| Best Mask mAP50-95 | 444 | 8.46 | 0.8663 | 0.7240 | 0.8075 | 0.6315 | 0.8465 | 0.6619 | 0.7659 | 0.4819 |
| Best Fitness (best.pt) | 450 | 8.58 | 0.8669 | 0.7231 | 0.8086 | 0.6330 | 0.8464 | 0.6610 | 0.7654 | 0.4815 |
| Last epoch | 550 | 10.48 | 0.8582 | 0.7296 | 0.8091 | 0.6309 | 0.8460 | 0.6615 | 0.7651 | 0.4807 |

## Training Dynamics and Comparison

Comparing [results.png](results.png) with the fresh v3 run ([year4-lanedetect-singleclass-v3](../year4-lanedetect-singleclass-v3/README.md)) highlights the trade-off between fine-tuning and training from `yolo11m-seg.pt`:

- Faster convergence: Fine-tuning reached its best checkpoint 4.13 hours earlier (epoch 450 vs epoch 669) because weights started pre-adapted to lane features.
- Higher validation segmentation loss: In [results.png](results.png), `val/seg_loss` reached its minimum (`1.0388`) at epoch 5 and climbed to `1.3851` at epoch 450. The fresh v3 run stayed lower at `1.2468`. That steeper rise points to stronger overfitting (memorizing training data while validation error rises).
- Slightly lower ceiling: The fresh v3 run beat this fine-tuned run by `+0.0137` Mask mAP50-95 and `+0.0100` Mask mAP50 at `best.pt`. Training fresh from `yolo11m-seg.pt` generalized better when given more epochs.

## Plots and Validation Visuals

![Training Results](results.png)

![Normalized Confusion Matrix](confusion_matrix_normalized.png)

![Mask Precision-Recall Curve](MaskPR_curve.png)

![Mask F1 Curve](MaskF1_curve.png)

![Label Distribution](labels.jpg)

![Validation Batch 0 Ground Truth](val_batch0_labels.jpg)

![Validation Batch 0 Predictions](val_batch0_pred.jpg)

