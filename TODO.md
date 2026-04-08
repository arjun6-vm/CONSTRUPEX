# TODO: Integrate Satellite Building Segmentation Dataset

## Steps to Complete
- [x] Modify convert_coco_to_yolo method in train_model.py to load global _annotations.coco.json and filter by split
- [x] Run the training script to convert dataset and train YOLO model (stopped local training - user training on Kaggle)
- [ ] Monitor training progress until completion (50 epochs across 3 datasets on Kaggle)
- [ ] Verify model training output and handle any errors
- [ ] Test the trained model on sample images for building detection accuracy
- [ ] Update satellite_detector.py to use the newly trained model if needed
