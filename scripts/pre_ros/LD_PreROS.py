import cv2
import numpy as np
from ultralytics import YOLO

def get_perspective_transform(input_points, output_points):
    """
    Given input_points in the source image and corresponding output_points
    in the destination image, compute the perspective transformation matrix.
    """
    matrix = cv2.getPerspectiveTransform(input_points, output_points)
    return matrix

def transform_mask(mask, matrix, output_size):
    """
    Apply perspective transformation to a mask using the provided matrix.
    """
    return cv2.warpPerspective(mask, matrix, output_size)

def adjust_image(image, contrast=0, exposure=0, black_level=0, white_level=0):
    """
    Adjust contrast, exposure, black level, and white level of the given image.
    Returns the adjusted image (uint8).
    """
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

def initializeCamera():
    # Define camera intrinsics
    camera_matrix = np.array([
        [1289.48074,    0.     , 1022.30313],
        [   0.     , 1290.11029,  772.66572],
        [   0.     ,    0.     ,    1.     ]
        # [   1024   ,    0.    ,    1024   ],
        # [   0.     ,  1024    ,    768    ],
        # [   0.     ,    0.    ,    1.     ]
    ])
    distortion_coefficients = np.array([-0.220489, 0.092333, 0.000430, -0.000164, 0.000000])
    return camera_matrix, distortion_coefficients

def refine_mask(mask):
    """
    Cleans up the lane detection mask using morphological operations.
    """
    kernel = np.ones((5, 5), np.uint8)  # Adjust kernel size for tuning
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)  # Fill small gaps
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)   # Remove noise
    mask = cv2.GaussianBlur(mask, (5, 5), 0)  # Smooth edges
    return mask
    

def detectCenter(image, model, camera_matrix, distortion, conf_threshold=0.1):
    input_points = np.float32([[400, 720], [1800, 720], [3500, 875], [-1200, 875]])
    output_points = np.float32([[0, 0], [1920, 0], [1920, 1080], [0, 1080]])
    matrix = get_perspective_transform(input_points, output_points)
    output_size = (1920, 1080)
    
    # Undistort the input image
    h, w = image.shape[:2]
    
    new_camera_matrix, _ = cv2.getOptimalNewCameraMatrix(camera_matrix, distortion, (w, h), 1, (w, h))
    undistorted_img = cv2.undistort(image, camera_matrix, distortion, None, new_camera_matrix)

    
    # Optionally adjust image
    adjusted_img = adjust_image(undistorted_img, contrast=-20, exposure=-20, black_level=0, white_level=0)
    

    # YOLO inference
    results = model(adjusted_img, imgsz=1280, conf=conf_threshold, save=True)

    # Warp (bird’s-eye) version of the original or adjusted image
    birdseye_view = cv2.warpPerspective(adjusted_img, matrix, output_size)

    for result in results:
            if result.masks:
                masks = result.masks.data.cpu().numpy()
                for mask in masks:
                    mask = (mask * 255).astype(np.uint8)
                    mask_resized = cv2.resize(mask, (image.shape[1], image.shape[0]))

                    # Apply mask refinements
                    mask_cleaned = refine_mask(mask_resized)

                    # Warp the mask to top-down view
                    transformed_mask = transform_mask(mask_cleaned, matrix, output_size)

                    # Convert to binary before overlaying
                    _, transformed_mask = cv2.threshold(transformed_mask, 127, 255, cv2.THRESH_BINARY)

                    # Overlay the transformed mask onto birdseye_view
                    birdseye_view[transformed_mask > 0] = [0, 255, 0]  # Green for lanes

    return birdseye_view

def detectRight(image, model, camera_matrix, distortion, conf_threshold=0.1):
    input_points = np.float32([[-550, 400], [1500, 450], [2900, 900], [-2900, 2600]])
    output_points = np.float32([[0, 0], [1920, 0], [1920, 1080], [0, 1080]])
    matrix = get_perspective_transform(input_points, output_points)
    output_size = (1920, 1080)
    
    # Undistort the input image
    h, w = image.shape[:2]
    
    new_camera_matrix, _ = cv2.getOptimalNewCameraMatrix(camera_matrix, distortion, (w, h), 1, (w, h))
    undistorted_img = cv2.undistort(image, camera_matrix, distortion, None, new_camera_matrix)

    
    # Optionally adjust image
    adjusted_img = adjust_image(undistorted_img, contrast=-20, exposure=-20, black_level=0, white_level=0)
    

    # YOLO inference
    results = model(adjusted_img, imgsz=1280, conf=conf_threshold, save=True)

    # Warp (bird’s-eye) version of the original or adjusted image
    birdseye_view = cv2.warpPerspective(adjusted_img, matrix, output_size)

    for result in results:
            if result.masks:
                masks = result.masks.data.cpu().numpy()
                for mask in masks:
                    mask = (mask * 255).astype(np.uint8)
                    mask_resized = cv2.resize(mask, (image.shape[1], image.shape[0]))

                    # Apply mask refinements
                    mask_cleaned = refine_mask(mask_resized)

                    # Warp the mask to top-down view
                    transformed_mask = transform_mask(mask_cleaned, matrix, output_size)

                    # Convert to binary before overlaying
                    _, transformed_mask = cv2.threshold(transformed_mask, 127, 255, cv2.THRESH_BINARY)

                    # Overlay the transformed mask onto birdseye_view
                    birdseye_view[transformed_mask > 0] = [0, 255, 0]  # Green for lanes

    return birdseye_view

# -----------------------------------------------------------------------------
# 4. Main or Sample Usage
# -----------------------------------------------------------------------------

def main():
    # Load YOLO model once
    model = YOLO('./laneV4-FT.pt')
    camera_matrix, distortion = initializeCamera()

    # Here, read your images from disk or from a camera topic, etc.
    # For demonstration, we'll assume you have image paths or frames:
    left_image = cv2.imread("./LD_PreROS/left.png")
    center_image = cv2.imread("./LD_PreROS/center.png")
    right_image = cv2.imread("./LD_PreROS/right.png")

    # Ensure images are loaded
    if left_image is None or center_image is None or right_image is None:
        print("Error: One or more image paths could not be loaded.")
        return

    # Detect lanes for each camera
    # birdseye_left = detectLeft(center_image, model, camera_matrix, distortion)
    #birdseye_center = detectCenter(center_image, model, camera_matrix, distortion)
    birdseye_center = detectRight(right_image, model, camera_matrix, distortion)

    # Show results side by side (for debugging)
    # combined_view = np.hstack((birdseye_left, birdseye_center, birdseye_right))
    cv2.namedWindow("Lane Detection Results", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Lane Detection Results", 1920, 1080)
    

    for i in range(0, birdseye_center.shape[1], 100):
        cv2.line(birdseye_center, (i, 0), (i, birdseye_center.shape[0]), (255, 0, 0), 1)
        cv2.putText(birdseye_center, str(i), (i, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    for j in range(0, birdseye_center.shape[0], 100):
        cv2.line(birdseye_center, (0, j), (birdseye_center.shape[1], j), (255, 0, 0), 1)
        cv2.putText(birdseye_center, str(j), (50, j), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    
    cv2.imshow("Lane Detection Results", birdseye_center)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
