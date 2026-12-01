# Year 4 Single-Class v3 Run Analysis

This run trained a fresh `yolo11m-seg.pt` model on a single `Lane` class. It achieved the highest segmentation accuracy on `Lane-Marking-Detection-5` (`0.7755` Mask mAP50 and `0.4952` Mask mAP50-95). Earlier single-class work ran on `Lane-Marking-Detection-2` in [year4-lanedetect-singleclass-v2](../year4-lanedetect-singleclass-v2/README.md). We later moved to the 8-class competition model because the state estimator needs lane type labels to localize on the Mcity map.

## Training Configuration

Training ran on `2024-11-30` using Ultralytics `8.3.39` on `Lane-Marking-Detection-5` (original output directory `runs/segment/train19`). It ran for 869 epochs (16.50 hours total) and stopped early under `patience: 200` (epochs without improvement before early stopping) after peaking at epoch 669.

| Parameter | Value |
| --- | --- |
| Base model | `./yolo11m-seg.pt` (COCO-pretrained) |
| Dataset | `/home/jovyan/Lane-Marking-Detection-5/data.yaml` (1 class: `Lane`) |
| Configured epochs / patience | 5000 / 200 |
| Epochs completed | 869 (16.50 hours total) |
| Batch size / image size | 16 / 640 |
| Optimizer / learning rate | auto / lr0=0.01, lrf=0.01 |
| Mosaic / close_mosaic | 1.0 / 10 |

## Training Metrics

The best fitness checkpoint (`best.pt`) and peak Mask mAP50-95 (mean Average Precision across 50% to 95% overlap) both landed at epoch 669 (12.71 hours). In [MaskF1_curve.png](MaskF1_curve.png), the F1 score (a balance of precision and recall) reached `0.75` at confidence `0.406`. In [confusion_matrix_normalized.png](confusion_matrix_normalized.png), `Lane` recall reached `0.74` (`0.26` missed as background).

| Checkpoint | Epoch | Time (h) | Box P | Box R | Box mAP50 | Box mAP50-95 | Mask P | Mask R | Mask mAP50 | Mask mAP50-95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Epoch 1 | 1 | 0.02 | 0.8477 | 0.6222 | 0.7140 | 0.5187 | 0.8352 | 0.6039 | 0.6807 | 0.3637 |
| Best Fitness and Mask mAP50-95 (best.pt) | 669 | 12.71 | 0.8766 | 0.7213 | 0.8120 | 0.6384 | 0.8463 | 0.6720 | 0.7755 | 0.4952 |
| Best Mask mAP50 | 689 | 13.09 | 0.8753 | 0.7222 | 0.8108 | 0.6375 | 0.8500 | 0.6722 | 0.7766 | 0.4942 |
| Last epoch | 869 | 16.50 | 0.8869 | 0.7139 | 0.8089 | 0.6350 | 0.8469 | 0.6656 | 0.7710 | 0.4918 |

## Training Dynamics and Comparison

Training fresh from `yolo11m-seg.pt` outperformed the fine-tuned v3 run ([year4-lanedetect-singleclass-v3-finetuned](../year4-lanedetect-singleclass-v3-finetuned/README.md)) on every final accuracy metric (`+0.0137` Mask mAP50-95 and `+0.0100` Mask mAP50 at `best.pt`). Three trends stand out in [results.png](results.png) and [labels.jpg](labels.jpg):

- Steady mask refinement: `val/seg_loss` reached its lowest point (`0.9408`) at epoch 37 and rose to `1.2468` by epoch 669. Even so, Mask mAP50-95 continued rising smoothly for more than 600 epochs.
- Lower validation loss drift: At the best checkpoint, `val/seg_loss` stayed lower than in the fine-tuned run (`1.2468` vs `1.3851`). That gap points to less overfitting (memorizing training data while validation error rises).
- Clean single-class data: As seen in [labels.jpg](labels.jpg) and [val_batch0_pred.jpg](val_batch0_pred.jpg), the dataset holds nearly 16,000 `Lane` labels on straight-road views. That simpler domain explains the higher scores compared to the 8-class competition dataset.

## Plots and Validation Visuals

![Training Results](results.png)

![Normalized Confusion Matrix](confusion_matrix_normalized.png)

![Mask Precision-Recall Curve](MaskPR_curve.png)

![Mask F1 Curve](MaskF1_curve.png)

![Label Distribution](labels.jpg)

![Validation Batch 0 Ground Truth](val_batch0_labels.jpg)

![Validation Batch 0 Predictions](val_batch0_pred.jpg)
