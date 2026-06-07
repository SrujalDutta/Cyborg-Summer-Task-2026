import cv2
import numpy as np
import glob

def localize_bot():
    """
    Task 2A: Camera Calibration and ArUco Pose Estimation
    """
    # Initialize the output dictionary with exact keys required by the evaluator
    result = {
        "camera_matrix_trace": 0.0,
        "markers": {}
    }
    
    # ==========================================
    # STEP 1: Camera Calibration
    # ==========================================
    CHECKERBOARD = (9, 6)
    SQUARE_SIZE = 2.5  # cm

    objp = np.zeros((CHECKERBOARD[0] * CHECKERBOARD[1], 3), np.float32)
    objp[:, :2] = np.mgrid[0:CHECKERBOARD[0], 0:CHECKERBOARD[1]].T.reshape(-1, 2) * SQUARE_SIZE

    objpoints = [] 
    imgpoints = [] 

    images = glob.glob('calibration_images/*.png')
    
    gray_shape = None

    for fname in images:
        img = cv2.imread(fname)
        if img is None:
            continue
            
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray_shape = gray.shape[::-1]
        
        ret, corners = cv2.findChessboardCorners(gray, CHECKERBOARD, None)

        if ret == True:
            objpoints.append(objp)
            imgpoints.append(corners)

    if len(objpoints) > 0:
        ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, gray_shape, None, None)
        
        trace_value = np.trace(mtx)
        result["camera_matrix_trace"] = round(float(trace_value), 2)
    else:
        print("Error: No checkerboard corners found in the calibration images.")
        return result

    # ==========================================
    # STEP 2: Image Undistortion
    # ==========================================
    test_img = cv2.imread('test_images/test_arena.jpg') 
    if test_img is None:
        print("Error: Could not read test_arena.jpg")
        return result

    undistorted_img = cv2.undistort(test_img, mtx, dist, None, mtx)

    # ==========================================
    # STEP 3: ArUco Detection & Pose Estimation
    # ==========================================
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    parameters = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(dictionary, parameters)
    
    corners, ids, rejected = detector.detectMarkers(undistorted_img)
    
    if ids is not None:
        MARKER_SIZE = 5.0
        marker_3d_edges = np.array([
            [-MARKER_SIZE / 2,  MARKER_SIZE / 2, 0],
            [ MARKER_SIZE / 2,  MARKER_SIZE / 2, 0],
            [ MARKER_SIZE / 2, -MARKER_SIZE / 2, 0],
            [-MARKER_SIZE / 2, -MARKER_SIZE / 2, 0]
        ], dtype=np.float32)

        for i in range(len(ids)):
            marker_id = int(ids[i][0])
            marker_corners = corners[i][0]
            
            success, rvec, tvec = cv2.solvePnP(marker_3d_edges, marker_corners, mtx, dist)
            
            if success:
                z_dist = round(float(tvec[2][0]), 1)
                x_offset = round(float(tvec[0][0]), 1)
                
                result["markers"][f"id_{marker_id}"] = {
                    "distance_z": z_dist,
                    "x_offset": x_offset
                }

    # ==========================================
    # SORT MARKERS BY ARUCO ID
    # ==========================================
    result["markers"] = dict(

        sorted(

            result["markers"].items(),

            key=lambda item: int(
                item[0].split("_")[1]
            ),
            reverse=True
        )

    )

    # ==========================================
    # RETURN FINAL OUTPUT
    # ==========================================

    return result

if __name__ == "__main__":
    # Test your function
    output = localize_bot()
    print("Task 2A Output:")
    print(output)
