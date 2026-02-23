"""
Download or verify the YOLOv8 PPE detection model.
"""
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from backend.config import MODELS_DIR, MODEL_PATH


def download_model():
    """Download the YOLO model."""
    print("=" * 50)
    print("  SafeSight — Model Setup")
    print("=" * 50)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    # Check if model already exists
    if MODEL_PATH.exists():
        print(f"[✓] Model already exists at: {MODEL_PATH}")
        verify_model()
        return

    print("[*] Downloading YOLOv8n model...")
    print("    This will download the base YOLOv8 nano model (~6MB)")
    print()

    try:
        from ultralytics import YOLO

        # Download stock YOLOv8n
        model = YOLO("yolov8n.pt")

        # Move to our models directory
        import shutil
        default_path = Path("yolov8n.pt")
        if default_path.exists():
            shutil.move(str(default_path), str(MODEL_PATH))
            print(f"[✓] Model saved to: {MODEL_PATH}")
        else:
            # ultralytics may cache it elsewhere
            print(f"[✓] Model loaded successfully")
            # Save it to our location
            model.save(str(MODEL_PATH))

        verify_model()

    except ImportError:
        print("[✗] ultralytics not installed. Run: pip install ultralytics")
        sys.exit(1)
    except Exception as e:
        print(f"[✗] Error: {e}")
        sys.exit(1)


def verify_model():
    """Verify the model works by running a test inference."""
    print()
    print("[*] Verifying model...")

    try:
        from ultralytics import YOLO
        import numpy as np

        model = YOLO(str(MODEL_PATH))

        # Create a dummy image (640x480 black)
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        results = model(test_image, verbose=False)

        print(f"[✓] Model verification passed!")
        print(f"    Classes: {model.names}")
        print(f"    Model type: {'PPE-trained' if any(kw in ' '.join(model.names.values()).lower() for kw in ['helmet', 'vest']) else 'COCO (general)'}")
        print()
        print("[TIP] For PPE-specific detection, replace the model with a PPE-trained YOLOv8:")
        print("      1. Download from Roboflow Universe (search 'PPE detection')")
        print("      2. Place the .pt file in the models/ directory")
        print("      3. Update MODEL_PATH in backend/config.py")

    except Exception as e:
        print(f"[✗] Verification failed: {e}")


if __name__ == "__main__":
    download_model()
