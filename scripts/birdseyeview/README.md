# Bird's-Eye View (BEV) Projection Scripts

Transforms front camera frames and lane masks into a BEV (Bird's-Eye View, a top-down road image). The state estimator matches those top-down lane markings against the exact Mcity track map. These standalone OpenCV scripts test three methods to compute a homography (a 3x3 matrix mapping one flat plane to another).

## Camera Calibration Parameters

All four scripts share calibration parameters for a `1920x1080` vehicle camera. The parameters include camera intrinsics (internal lens focal length and center values), distortion coefficients (values describing camera lens curvature), and mounting geometry.

| Parameter | Value |
| --- | --- |
| Image resolution | 1920 x 1080 |
| Focal lengths (`fx`, `fy`) | 1289.48074, 1290.11029 |
| Principal point (`cx`, `cy`) | 1022.30313, 772.66572 |
| Distortion coefficients (`D`) | `[-0.220489, 0.092333, 0.000430, -0.000164, 0.000000]` |
| Camera height above ground | 1.811 m |
| Camera downward tilt | 6 deg (`-6 deg` in `intrinsicsBasedBEV.py`, `84 deg` pitch in `birds_eyeview_test.py`) |

## Script Overview and Methods

Each script tests a different way to map camera pixels onto a flat ground plane. Use [general_point_selection.py](general_point_selection.py) as the clean reference for the 3D rectangle method.

| Script | Method | Output Size | Status and Notes |
| --- | --- | --- | --- |
| [general_point_selection.py](general_point_selection.py) | Projects a 3D road rectangle (`x = +/-5 m`, `z = 7 m to 30 m`) to camera and virtual top-down planes (`h = 15 m`), then calls `cv2.getPerspectiveTransform` | 1920 x 1920 | Active clean reference for 3D point selection |
| [birds_eyeview_test.py](birds_eyeview_test.py) | Undistorts with `K` and `D`, then computes plane homography `H = K @ (R - outer(t, n) / d_new) @ inv(K)` (`84 deg` pitch, `d_new = 5.811 m`, `t = [0, -5, -0.5]`) | 1920 x 1080 | Active analytical homography test |
| [intrinsicsBasedBEV.py](intrinsicsBasedBEV.py) | Undistorts with `cv2.getOptimalNewCameraMatrix`, builds `[R \| t]` (`-6 deg` tilt, `1.811 m` height), then warps by `inv(K @ [r1, r2, t])` | 1920 x 1080 | Active extrinsics-based warp test |
| [betterBirdsEye.py](betterBirdsEye.py) | Earlier draft of `general_point_selection.py` with manual and projected point lists | 1920 x 1920 | Contains unresolved Git merge conflict markers |