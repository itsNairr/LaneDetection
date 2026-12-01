#%%
import cv2
import numpy as np
import matplotlib.pyplot as plt
# Camera intrinsic matrix (replace with actual values)
K = np.array([
    [1289.48074,    0.     , 1022.30313],
    [   0.     , 1290.11029,  772.66572],
    [   0.     ,    0.     ,    1.     ]
    # [   1024   ,    0.    ,    1024   ],
    # [   0.     ,  1024    ,    768    ],
    # [   0.     ,    0.    ,    1.     ]
])
D = np.array([-0.220489, 0.092333, 0.000430, -0.000164, 0.000000])

# Original camera height and tilt
d_original = 1.811  # Original height in meters
theta_deg = 90 - 6
theta_rad = np.deg2rad(theta_deg)

# New camera height and translation
d_new = d_original + 4  # New height after moving 4 meters higher
t = np.array([0, -5, -0.5])  # Translation vector: 

# Compute the rotation matrix around the x-axis (tilt)
R = np.array([[1, 0, 0],
              [0, np.cos(theta_rad), -np.sin(theta_rad)],
              [0, np.sin(theta_rad), np.cos(theta_rad)]])

# Ground plane normal vector
n = np.array([0, 0, 1])
normal = R @ n
# Compute the homography matrix H = K * (R - (t * n^T) / d_new) * K^-1
H = K @ (R - (np.outer(t, n) / d_new)) @ np.linalg.inv(K)

H /= H[2,2] #Normalize
# Load and undistort the image
image = cv2.imread("images/000034 1.png")
undistorted_image = cv2.undistort(image, K, D)

# Apply the perspective warp
height, width = undistorted_image.shape[:2]
warped_image = cv2.warpPerspective(undistorted_image, H, (width, height))

# Display the result
plt.title('Bird\'s Eye View')
plt.imshow(cv2.cvtColor(warped_image, cv2.COLOR_BGR2RGB))
plt.axis('on')

plt.show()
