import cv2
from ultralytics import YOLO

# Load the model
model = YOLO('./models/laneV3-N.pt')

# Open the video file
video_path = "./videos/sunday.mp4"
cap = cv2.VideoCapture(video_path)

# Check if the video opened successfully
if not cap.isOpened():
    print("Error: Could not open video.")
    exit()

# Get the width and height of the video frames
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Initialize VideoWriter
fourcc = cv2.VideoWriter_fourcc(*'XVID')  # Codec (XVID, MJPG, etc.)
output_filename = "sunday_laneV3-N.avi"  # Output file name
fps = cap.get(cv2.CAP_PROP_FPS)
out = cv2.VideoWriter(output_filename, fourcc, fps, (frame_width, frame_height))

while True:
    ret, frame = cap.read()
    if not ret:
        break
    

    # Process the frame with the model
    results = model(frame, imgsz=1280, show_labels=False, show_boxes=False)

    # Draw results on the frame
    for result in results:
        im_bgr = result.plot()  # Get the annotated image as a NumPy array

        # Write the processed frame to the output video file
        out.write(im_bgr)

# Release the video capture and writer objects
cap.release()
out.release()
# cv2.destroyAllWindows()

print(f"Output video saved as {output_filename}")
