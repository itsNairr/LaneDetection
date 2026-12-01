import cv2
import numpy as np
from ultralytics import YOLO

# Function to apply perspective transformation to a mask
def transform_mask(mask, matrix, output_size):
    return cv2.warpPerspective(mask, matrix, output_size)

def adjust_image(image, contrast=0, exposure=0, black_level=0, white_level=0):

    img = image.astype(np.float32) / 255.0

    # Adjust contrast: scale factor derived from contrast value
    contrast_scale = (contrast + 100) / 100
    img = cv2.multiply(img, contrast_scale)

    # Adjust exposure: shift pixel values by adding exposure factor
    exposure_shift = exposure / 100
    img = cv2.add(img, exposure_shift)

    # Adjust black level: increase minimum pixel value
    black_level_shift = black_level / 100
    img = np.maximum(img, black_level_shift)

    # Adjust white level: decrease maximum pixel value
    white_level_shift = white_level / 100
    img = np.minimum(img, 1.0 - white_level_shift)

    # Clip values to ensure they remain within [0, 1] range
    img = np.clip(img, 0, 1)

    # Convert back to uint8
    img = (img * 255).astype(np.uint8)

    return img



# Load YOLO model
model = YOLO('./laneV4-FT.pt')

# Define the input and output video paths
video_path = "./cameras_center.mp4"
output_filename = "./mcity_laneV4-FT.avi"

# Open the video file
cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    print("Error: Could not open video.")
    exit()

# Get video properties
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

# Initialize VideoWriter for output
fourcc = cv2.VideoWriter_fourcc(*'XVID')  # Codec (XVID, MJPG, etc.)
output_size = (1920, 1080)  # Output bird's-eye view size 1600x1600 before
out = cv2.VideoWriter(output_filename, fourcc, fps, output_size)

# Define input and output points for the perspective transformation
input_points = np.float32([[640, 720], [1800, 720], [3500, 1070], [-1200, 1070]])
output_points = np.float32([[0, 0], [1920, 0], [1920, 1080], [0, 1080]])

# Get the perspective transformation matrix
matrix = cv2.getPerspectiveTransform(input_points, output_points)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    adjf = adjust_image(frame, contrast=-20, exposure=-20, black_level=0, white_level=0)

    # Apply YOLO model on the current frame
    results = model(adjf, imgsz=1280, conf=0.1)

    # Create a blank bird's-eye view frame
    birdseye_view = cv2.warpPerspective(adjf, matrix, output_size)

    # results = model(birdseye_view, imgsz=1280, conf=0.1)

    # Process YOLO results
    for result in results:
        if result.masks:
            masks = result.masks.data.cpu().numpy()  # Get segmentation masks
        for mask in masks:
            # Convert the mask to the same size as the original frame
            mask = (mask * 255).astype(np.uint8)
            mask_resized = cv2.resize(mask, (frame_width, frame_height))

            # Transform the mask to the bird's-eye view
            transformed_mask = transform_mask(mask_resized, matrix, output_size)

            # Overlay the transformed mask onto the bird's-eye view
            birdseye_view[transformed_mask > 0] = [0, 255, 0]  # Green for masks

    # Write the bird's-eye view frame to the output video
    out.write(birdseye_view)

    # # Draw results on the frame
    # for result in results:
    #     im_bgr = result.plot() 

    #     # Write the processed frame to the output video file
    #     out.write(im_bgr)

# Release resources
cap.release()
out.release()

print(f"Bird's-eye view video with YOLO segmentation saved as {output_filename}")
