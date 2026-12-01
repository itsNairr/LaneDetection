import cv2
import numpy as np
import matplotlib.pyplot as plt


def birdseye_view(image, camera_matrix, distortion_coefficients, output_size, ground_height, proj_matrix):
    """
    Generate a bird's-eye view of an image given camera intrinsics.

    Parameters:
    - image: Input landscape image (as a numpy array).
    - camera_matrix: Intrinsic camera matrix (3x3 numpy array).
    - distortion_coefficients: Distortion coefficients (1x5 numpy array).
    - output_size: Tuple (width, height) of the desired bird's-eye view image.
    - ground_height: Height of the ground plane relative to the camera (default is 0).

    Returns:
    - birdseye_img: Transformed bird's-eye view image.
    """
    # Define the ground plane homography matrix (simplified for now)
    # Assuming we want the transformation to a flat plane parallel to the camera
    H_ground = np.array([[1, 0, 0],
                         [0, 1, 0],
                         [0, 0, 0.151]])
    

    center_angle = -6 * np.pi / 180
    # extrinsic_matrix = np.array([[1, 0, 0, 0],
    #                                 [0, np.cos(center_angle), -np.sin(center_angle), 0],
    #                                 [0, np.sin(center_angle), np.cos(center_angle), 0.151],
    #                                 [0, 0, 0, 1]])
    
    R = np.array([
        [1, 0, 0],
        [0, np.cos(center_angle), -np.sin(center_angle)],
        [0, np.sin(center_angle), np.cos(center_angle)]
    ])
    

    ## 
    # R = np.array([
    #     [np.cos(center_angle), -np.sin(center_angle),0],
    #     [np.sin(center_angle), np.cos(center_angle),0],
    #     [0,0,1]
    # ])

    # Translation vector (camera height above ground)
    t = np.array([[0], [1.811], [0]])

    
    # Extrinsic matrix [R | t]
    extrinsic_matrix = np.hstack((R, t))
    # extrinsic_matrix = np.vstack((extrinsic_matrix, np.array([0, 0, 0, 1])))
    print("extrinsic_matrix", extrinsic_matrix.shape)

    # translation_vector = np.array([0,0,ground_height])
    # extrinsic_matrix = np.hstack((rotation_matrix, translation_vector.reshape(3,1)))
    # extrinsic_matrix = np.vstack((extrinsic_matrix, np.array([0, 0, 0, 1])))

    # Compute the effective homography
    H = np.dot(camera_matrix, extrinsic_matrix[:, [0,1,3]])

    print("H before norm:", H)

    # H = H[:,[0,1,3]]

    H /= H[2,2] #Normalize  

    H_INV = np.linalg.inv(H)
    # H_INV = H / H[2,2]

    print("H_norm", H_INV)

    # Undistort the input image
    h, w = image.shape[:2]
    
    new_camera_matrix, _ = cv2.getOptimalNewCameraMatrix(camera_matrix, distortion_coefficients, (w, h), 1, (w, h))
    undistorted_img = cv2.undistort(image, camera_matrix, distortion_coefficients, None, new_camera_matrix)

    # cv2.imshow('Undistored', undistorted_img)
    # cv2.waitKey(0)

    # Warp the undistorted image to create a bird's-eye view
    birdseye_img = cv2.warpPerspective(undistorted_img, H_INV, output_size, flags=cv2.INTER_LINEAR)
    print(np.unique(birdseye_img))

    return birdseye_img

# Load a sample image
image = cv2.imread('birdseyeview/test2.png')

# Define ground height
ground_height = 1.0#1.811

# Define camera intrinsics
camera_matrix = np.array([
    [1289.48074,    0.     , 1022.30313],
    [   0.     , 1290.11029,  772.66572],
    [   0.     ,    0.     ,    1.     ]
    # [   1024   ,    0.    ,    1024   ],
    # [   0.     ,  1024    ,    768    ],
    # [   0.     ,    0.    ,    1.     ]
])


proj_matrix = np.array([
    [1148.34558,    0.     , 1031.50421, 
            0.     , 1211.39136,  786.70816, 
            0.     ,    0.     ,    1.]
])
distortion_coefficients = np.array([-0.220489, 0.092333, 0.000430, -0.000164, 0.000000])

#np.array([-1, 0, 0, 0, 0])

#np.array([-0.220489, 0.092333, 0.000430, -0.000164, 0.000000])

# Output size for bird's-eye view
output_size = (1920, 1080)

# Generate bird's-eye view
birdseye_img = birdseye_view(image, camera_matrix, distortion_coefficients, output_size, ground_height, proj_matrix)

# Display the result
cv2.imshow('Bird\'s Eye View', birdseye_img)
cv2.waitKey(0)
cv2.destroyAllWindows()