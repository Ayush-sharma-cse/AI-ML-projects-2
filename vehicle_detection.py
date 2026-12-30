import cv2
import pandas as pd

from traffic_density import calculate_density
from signal_controller import calculate_signal_time


# COCO vehicle class IDs
VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}


def process_video(model, video_path, output_path,
                  max_frames=500, progress_callback=None,
                  confidence=0.25):
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise ValueError("Could not open the uploaded video.")

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        fps = 25

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if width <= 0 or height <= 0:
        cap.release()
        raise ValueError("Invalid video dimensions.")

    # Resize large videos for easier processing
    scale = min(1.0, 1280 / width)

    output_width = int(width * scale)
    output_height = int(height * scale)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    writer = cv2.VideoWriter(
        output_path,
        fourcc,
        fps,
        (output_width, output_height)
    )

    if not writer.isOpened():
        cap.release()
        raise ValueError("Could not create output video.")

    records = []
    frame_number = 0

    try:
        while frame_number < max_frames:

            success, frame = cap.read()

            if not success:
                break

            if scale < 1.0:
                frame = cv2.resize(
                    frame,
                    (output_width, output_height)
                )

            # AI vehicle detection
            results = model.predict(
                frame,
                conf=0.25,
                imgsz=640,
                classes=[2, 3, 5, 7],
                verbose=False
            )

            result = results[0]

            vehicle_counts = {
                "Car": 0,
                "Motorcycle": 0,
                "Bus": 0,
                "Truck": 0
            }

            # Count detected vehicles
            if result.boxes is not None:

                for box in result.boxes:

                    class_id = int(box.cls.item())

                    if class_id in VEHICLE_CLASSES:

                        vehicle_name = VEHICLE_CLASSES[class_id]

                        vehicle_counts[vehicle_name] += 1

            total_vehicles = sum(vehicle_counts.values())

            density = calculate_density(total_vehicles)

            green_time = calculate_signal_time(total_vehicles)

            # Draw bounding boxes
            annotated_frame = result.plot()

            # Display information on video
            cv2.putText(
                annotated_frame,
                f"Vehicles: {total_vehicles}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.putText(
                annotated_frame,
                f"Density: {density}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2
            )

            cv2.putText(
                annotated_frame,
                f"Suggested Green: {green_time}s",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 0),
                2
            )

            writer.write(annotated_frame)

            records.append({
                "Frame": frame_number + 1,
                "Cars": vehicle_counts["Car"],
                "Motorcycles": vehicle_counts["Motorcycle"],
                "Buses": vehicle_counts["Bus"],
                "Trucks": vehicle_counts["Truck"],
                "Total Vehicles": total_vehicles,
                "Traffic Density": density,
                "Suggested Green Time": green_time
            })

            frame_number += 1

            if progress_callback:
                progress_callback(frame_number)

    finally:
        cap.release()
        writer.release()

    if not records:
        raise ValueError("No frames could be processed.")

    return pd.DataFrame(records)