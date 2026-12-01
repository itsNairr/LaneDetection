import cv2
import numpy as np
import matplotlib.pyplot as plt

points = []

# Mouse callback function
def select_points(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        # Add point to the list
        points.append((x, y))
        # Draw the selected point on the image
        cv2.circle(image, (x, y), 5, (0, 0, 255), -1)
        # Display the updated image using matplotlib
        plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        plt.show()

# Load the image
image = cv2.imread("test.png")

# Create a window and set the mouse callback
cv2.namedWindow("Select Points")
cv2.setMouseCallback("Select Points", select_points)

print("Please click on four points in the image...")

# Display the image and wait for points to be selected
while len(points) < 4:
    # Use matplotlib to display the image in a Jupyter-friendly way
    plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    plt.axis('off')
    plt.show()
    cv2.waitKey(1)  # Wait a short time for user interaction

cv2.destroyAllWindows()

# Convert points to NumPy array of type float32 for perspective transform
input_points = np.array(points, dtype=np.float32)
print("Points Selected: ", input_points)