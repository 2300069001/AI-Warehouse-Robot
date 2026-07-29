# Perception Module (YOLOv11)

`detector.py` wraps ultralytics YOLOv11 (`yolo11n.pt`, pretrained on COCO —
auto-downloaded from ultralytics' GitHub releases on first use). Verified
working: `tests/test_detector.py` runs real inference against ultralytics'
bundled sample photo and asserts real detections (bus + 4 people at
0.62–0.94 confidence — see `output/demo/bus.jpg` for the annotated result).

## What this does and doesn't cover

COCO's 80 classes include `person` — directly usable today for the
human-worker-detection / emergency-stop safety feature
(`WarehouseObjectDetector.humans_present()`). COCO has **no** warehouse-
specific classes (shelf, pallet, forklift, packed box, barcode label) — a
pretrained model will not reliably detect those. Getting warehouse-specific
detection requires fine-tuning on a labeled warehouse dataset. No such
fine-tuning has been done here — this module is a real, tested general
object/human detector, not a warehouse-specific one; don't claim
warehouse-object accuracy numbers that weren't actually measured.

## Dataset options for fine-tuning (not yet done)

- **SKU-110K** — densely packed retail shelf images, good for shelf/product
  detection training.
- **LOCO (Logistics Objects in Context)** — purpose-built logistics dataset
  covering pallets, forklifts, small load carriers.
- **Roboflow Universe** — has several community-published "warehouse",
  "forklift", and "pallet detection" datasets pre-formatted for YOLO
  training; quality varies, verify licensing before use.
- **Synthetic data from this project's own sim** — `simulation/warehouse_sim/render.py`
  already renders schematic top-down frames; a photorealistic Gazebo/Isaac
  Sim world (Phase 4 roadmap) would let synthetic camera frames with
  auto-generated bounding-box labels be produced directly from the
  simulation, which is the natural next step here.

## Running it

```bash
python robot/perception/demo_detect.py
python -m pytest tests/test_detector.py -v
```
