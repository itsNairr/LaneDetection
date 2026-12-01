import cv2
import numpy as np
import matplotlib.pyplot as plt


# Camera intrinsics
fx = 1289.48074
fy = 1290.11029
cx = 1022.30313
cy = 772.66572

width = 1920
height = 1080

#u is x in pixels
#v is y in pixels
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

Xc_tl, Yc_tl, Zc_tl = -3, 1.811, 20  # top-left,
Xc_tr, Yc_tr, Zc_tr = 3, 1.811, 20  # top-right,
Xc_br, Yc_br, Zc_br = 3, 1.811, 7  # bottom-right,
Xc_bl, Yc_bl, Zc_bl = -3, 1.811, 7  # bottom-left

print(transform_3D_to_2D(Xc_tl, Yc_tl, Zc_tl, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_tr, Yc_tr, Zc_tr, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_br, Yc_br, Zc_br, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_bl, Yc_bl, Zc_bl, fx, fy, cx, cy))
# Xc , Yc, Zc = -1.72104, 0.57618, 2.5
# Xc , Yc, Zc = 1.72104, 0.57618, 2.5
# Xc , Yc, Zc = 1.72104, 0.57618, 12.5
#Xc , Yc, Zc = -1.72104, 0.57618, 12.5
#print(transform_3D_to_2D(Xc, Yc, Zc, fx, fy, cx, cy))
# Pixel coordinates and depth
u, v = 1910, 1070  # Example pixel
u, v = 10, 1070  # Example pixel
depth = 2.5       # Depth in meters
print(trnasform_2D_to_3D(u, v, depth, fx, fy, cx, cy))

## projection from 3D to the top view image plane
Xc_tl, Yc_tl, Zc_tl = -3, 6.5, 30  # top-left,
Xc_tr, Yc_tr, Zc_tr = 3, 6.5, 30  # top-right,
Xc_br, Yc_br, Zc_br = 3, -6.5, 30  # bottom-right,
Xc_bl, Yc_bl, Zc_bl = -3, -6.5, 30  # bottom-left


print(transform_3D_to_2D(Xc_tl, Yc_tl, Zc_tl, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_tr, Yc_tr, Zc_tr, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_br, Yc_br, Zc_br, fx, fy, cx, cy))
print(transform_3D_to_2D(Xc_bl, Yc_bl, Zc_bl, fx, fy, cx, cy))