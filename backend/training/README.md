# NutriSpecs training plan

Phase 1 reserves the workspace and documents the proposed CNN. Phase 2 will inspect the source datasets, finalize the class mapping and develop the model.

## Colab workflow

1. Download the selected labelled image dataset after checking its licence.
2. Review image labels and choose food categories with compatible nutrient records.
3. Prepare training, validation and test splits. Keep the final test split for evaluation.
4. Preprocess images as RGB at 128 × 128 pixels and apply augmentation to the training split.
5. Design the custom CNN in PyTorch.
6. Initialize its trainable weights randomly.
7. Train on a Google Colab CUDA GPU when available.
8. Evaluate the trained model on the held-out test split.
9. Export the model checkpoint.
10. Export the ordered class names, preprocessing configuration and measured evaluation metrics.
11. Download the artifacts from Colab.
12. Place the artifacts in `backend/models/`.
13. Use the exported configuration to load the checkpoint for local inference in Phase 3.

Use `data/raw/` for source downloads, `data/processed/` for prepared data, `training/notebooks/` for Colab notebooks and `training/scripts/` for reusable training and export code. These paths are relative to `backend/`.

## Proposed CNN

The input is a 128 × 128 RGB image. Four convolutional blocks use 32, 64, 128 and 256 filters respectively. Each block contains a convolution, batch normalization, ReLU activation and max pooling. Global average pooling follows the convolutional blocks. The classification head consists of a fully connected layer, ReLU, dropout and an output layer that produces one logit per finalized dataset class.

## Initial training settings

| Setting | Starting value |
| --- | --- |
| Framework | PyTorch |
| Environment | Google Colab, with CUDA GPU when available |
| Image size | 128 × 128 RGB |
| Batch size | 32 |
| Epochs | 30 |
| Optimizer | Adam |
| Learning rate | 0.001 |
| Loss | CrossEntropyLoss |
| Early stopping | Enabled |
| Random seed | 42 |
| Weight initialization | Random |

These settings are starting points to review after dataset inspection and validation runs. The final dataset determines the number of output classes.

## Future artifacts

| File in `backend/models/` | Contents |
| --- | --- |
| `food_model.pth` | Trained PyTorch checkpoint |
| `class_names.json` | Canonical class names in model output order |
| `model_config.json` | Architecture and preprocessing configuration |
| `training_metrics.json` | Measured evaluation results |

Model and data dependencies are listed in `backend/requirements-ml.txt`. Phase 1 runs without them. Confirm the selected PyTorch and Torchvision versions against the Colab runtime before training.
