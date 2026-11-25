# Football Engine pipeline

```mermaid
flowchart LR
    A[SoccerNet frames and metadata] --> B[YOLO11n person detections]
    B --> C[ByteTrack shot-local IDs]
    C --> D[Tracks CSV and annotated MP4]
    D --> E[Frame-by-frame review]
    D --> F[Validated pitch calibration]
    F --> G[Visible defender width and depth]
    G --> E
```

Ground-truth boxes are used for inspection and evaluation, not as prediction input. Pitch measurements require independently checked field landmarks and manual defender labels. A camera pan can invalidate a static calibration.
