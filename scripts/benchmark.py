"""
SafeSight Benchmark — CPU vs GPU Performance Comparison
"""
import time
import sys
import numpy as np
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))


def benchmark():
    """Run inference benchmarks on CPU and GPU."""
    from ultralytics import YOLO
    from backend.config import MODEL_PATH

    print("=" * 60)
    print("  SafeSight — Inference Benchmark")
    print("=" * 60)
    print()

    model_path = str(MODEL_PATH) if MODEL_PATH.exists() else "yolov8n.pt"
    print(f"Model: {model_path}")

    # Generate test frames (different sizes to test scaling)
    test_sizes = [(640, 480), (1280, 720), (1920, 1080)]
    num_frames = 50

    results = []

    for device in ["cpu", "cuda"]:
        if device == "cuda":
            try:
                import torch
                if not torch.cuda.is_available():
                    print(f"\n[SKIP] CUDA not available, skipping GPU benchmark")
                    continue
                print(f"\nGPU: {torch.cuda.get_device_name(0)}")
            except ImportError:
                print(f"\n[SKIP] PyTorch CUDA not available")
                continue

        print(f"\n{'='*40}")
        print(f"  Device: {device.upper()}")
        print(f"{'='*40}")

        model = YOLO(model_path)

        for width, height in test_sizes:
            test_frame = np.random.randint(0, 255, (height, width, 3), dtype=np.uint8)

            # Warmup
            for _ in range(5):
                model(test_frame, verbose=False, device=device)

            # Benchmark
            times = []
            for _ in range(num_frames):
                start = time.perf_counter()
                model(test_frame, verbose=False, device=device)
                elapsed = time.perf_counter() - start
                times.append(elapsed)

            avg_time = np.mean(times) * 1000  # ms
            avg_fps = 1000 / avg_time
            min_time = np.min(times) * 1000
            max_time = np.max(times) * 1000

            result = {
                "device": device.upper(),
                "resolution": f"{width}x{height}",
                "avg_ms": round(avg_time, 1),
                "fps": round(avg_fps, 1),
                "min_ms": round(min_time, 1),
                "max_ms": round(max_time, 1),
            }
            results.append(result)

            print(f"\n  Resolution: {width}x{height}")
            print(f"  Avg inference: {avg_time:.1f}ms")
            print(f"  FPS: {avg_fps:.1f}")
            print(f"  Min/Max: {min_time:.1f}ms / {max_time:.1f}ms")

    # Summary table
    print(f"\n\n{'='*60}")
    print("  SUMMARY")
    print(f"{'='*60}")
    print(f"{'Device':<8} {'Resolution':<12} {'Avg (ms)':<10} {'FPS':<8} {'Min (ms)':<10} {'Max (ms)':<10}")
    print("-" * 58)
    for r in results:
        print(f"{r['device']:<8} {r['resolution']:<12} {r['avg_ms']:<10} {r['fps']:<8} {r['min_ms']:<10} {r['max_ms']:<10}")

    print()
    print("[TIP] For real-time (>20 FPS), use 640x480 or lower.")
    print("[TIP] GPU inference is typically 5-10x faster than CPU.")


if __name__ == "__main__":
    benchmark()
