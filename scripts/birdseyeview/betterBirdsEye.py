import cv2
import numpy as np
import matplotlib.pyplot as plt

# def x_distance(distance in meters) return pixel for x

#def y_distance(x distance in meters) return pixel for y
# Camera intrinsics
fx = 1289.48074
fy = 1290.11029
cx = 1022.30313
cy = 772.66572

width = 1920
height = 1080
def trnasform_2D_to_3D(u, v, depth, fx, fy, cx, cy):
    Xc = (u - cx) * depth / fx
    Yc = (v - cy) * depth / fy
    Zc = depth
    return Xc, Yc, Zc

def transform_3D_to_2D(Xc, Yc, Zc, fx, fy, cx, cy):
    u = (Xc * fx / Zc) + cx
    v = (Yc * fy / Zc) + cy
    return u, v


# 3D Camera coordinates
Xc, Yc, Zc = -3, 1.5, 20  # top-left, 
Xc, Yc, Zc = 3, 1.5, 20  # top-right, 
Xc, Yc, Zc = 3, 1.5, 7  # bottom-right, 
Xc, Yc, Zc = -3, 1.5, 7  # bottom-left

x = 5
y = 1.811
max_z = 30
min_z = 7
Xc_tl, Yc_tl, Zc_tl = -x, y, max_z  # top-left,
Xc_tr, Yc_tr, Zc_tr = x, y, max_z  # top-right,
Xc_br, Yc_br, Zc_br = x, y, min_z  # bottom-right,
Xc_bl, Yc_bl, Zc_bl = -x, y, min_z  # bottom-left

print(transform_3D_to_2D(Xc_tl, Yc_tl, Zc_tl, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_tr, Yc_tr, Zc_tr, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_br, Yc_br, Zc_br, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_bl, Yc_bl, Zc_bl, fx, fy, cx, cy))

xc_tl , yc_tl = transform_3D_to_2D(Xc_tl, Yc_tl, Zc_tl, fx, fy, cx, cy)
xc_tr , yc_tr = transform_3D_to_2D(Xc_tr, Yc_tr, Zc_tr, fx, fy, cx, cy)
xc_br , yc_br = transform_3D_to_2D(Xc_br, Yc_br, Zc_br, fx, fy, cx, cy)
xc_bl , yc_bl = transform_3D_to_2D(Xc_bl, Yc_bl, Zc_bl, fx, fy, cx, cy)

print(xc_tl , yc_tl)
yw = (max_z - min_z) / 2
h =15
## projection from 3D to the top view image plane
Xc_tl, Yc_tl, Zc_tl = -x, -yw, h  # top-left,
Xc_tr, Yc_tr, Zc_tr = x, -yw, h  # top-right,
Xc_br, Yc_br, Zc_br = x, yw, h  # bottom-right,
Xc_bl, Yc_bl, Zc_bl = -x, yw, h  # bottom-left

print(transform_3D_to_2D(Xc_tl, Yc_tl, Zc_tl, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_tr, Yc_tr, Zc_tr, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_br, Yc_br, Zc_br, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_bl, Yc_bl, Zc_bl, fx, fy, cx, cy))

xw_tl , yw_tl = transform_3D_to_2D(Xc_tl, Yc_tl, Zc_tl, fx, fy, cx, cy)
xw_tr , yw_tr = transform_3D_to_2D(Xc_tr, Yc_tr, Zc_tr, fx, fy, cx, cy)
xw_br , yw_br = transform_3D_to_2D(Xc_br, Yc_br, Zc_br, fx, fy, cx, cy)
xw_bl , yw_bl = transform_3D_to_2D(Xc_bl, Yc_bl, Zc_bl, fx, fy, cx, cy)
# Load the image
<<<<<<< HEAD:test.py
image = cv2.imread("images/000319 1.png")
=======
image = cv2.imread("./birdseyeview/test2.png")

if image is None:
	raise FileNotFoundError("The image file was not found or could not be loaded.")
>>>>>>> 19c6b8caeb5c0a7b3ff8f5ca5f2d56be69ccb70c:birdseyeview/betterBirdsEye.py

# Define the four points in the input image you want to transform.
# These should represent the region that you want to transform to bird's-eye view.
# Order: top-left, top-right, bottom-right, bottom-left
<<<<<<< HEAD:test.py
input_points = np.float32([[835, 720], [1230, 720], [1910, 1070], [10, 1070]])
input_points = np.float32([[829, 889], [1216, 889], [1575, 1106], [470, 1106]])
input_points = np.float32([[xc_tl, yc_tl], [xc_tr, yc_tr], [xc_br, yc_br], [xc_bl, yc_bl]])
=======
#[835, 720], [1230, 720], [1910, 1070], [10, 1070] is within scope of road
#[640, 720], [1500, 720], [3086, 1070], [-864, 1070] is to get bigger lane view
input_points = np.float32([[640, 720], [1500, 720], [3086, 1070], [-864, 1070]])
>>>>>>> 19c6b8caeb5c0a7b3ff8f5ca5f2d56be69ccb70c:birdseyeview/betterBirdsEye.py

# Define the corresponding points in the output "bird's eye" view image.
# You can adjust these points to determine the desired dimensions and output positioning.
height, width, _ = image.shape
print(height, width)
output_points = np.float32([[0, 0], [1000, 0], [1000, 1000], [0, 1000]])
output_points = np.float32([[893, 1052], [1151, 1052], [1151, 493], [893, 493]])
output_points = np.float32([[xw_tl, yw_tl], [xw_tr, yw_tr], [xw_br, yw_br], [xw_bl, yw_bl]])
# output_points = np.float32([[0, 0], [6, 0], [6, 13], [0, 13]])

# Get the perspective transformation matrix
matrix = cv2.getPerspectiveTransform(input_points, output_points)

<<<<<<< HEAD:test.py
print(matrix)
=======
print("Perspective Transformation matrix:")
print(matrix)

>>>>>>> 19c6b8caeb5c0a7b3ff8f5ca5f2d56be69ccb70c:birdseyeview/betterBirdsEye.py
# Perform the perspective transformation
birdseye_view = cv2.warpPerspective(image, matrix, (1920, 1920))

# Show the input and the bird's-eye view output
<<<<<<< HEAD:test.py
plt.figure(figsize=(12, 6))
plt.subplot(1, 2, 1)
plt.title('Original Image')
plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
plt.axis('on')

plt.subplot(1, 2, 2)
plt.title('Bird\'s Eye View')
plt.imshow(cv2.cvtColor(birdseye_view, cv2.COLOR_BGR2RGB))
plt.axis('on')

plt.show()
=======
cv2.imshow('Bird\'s Eye View', birdseye_view)
cv2.waitKey(0)
cv2.destroyAllWindows()
>>>>>>> 19c6b8caeb5c0a7b3ff8f5ca5f2d56be69ccb70c:birdseyeview/betterBirdsEye.py
