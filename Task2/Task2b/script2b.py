import cv2
import numpy as np

def map_arena():
    """
    Task 2B: Perspective Transformation and Coordinate Mapping
    """
    # Initialize the output dictionary
    result = {
        "corner_points_detected": [],
        "robot_pixel_coord": [],
        "robot_real_world_coord": []
    }

    # ==========================================
    # STEP 1: Corner Detection (Color Tracking)
    # ==========================================
  
    img = cv2.imread('test_images/angled_arena.png')
    if img is None:
        print("Error: Could not read angled_arena.png")
        return result
        
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    def get_centroid(lower, upper):
        mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            largest = max(contours, key=cv2.contourArea)
            M = cv2.moments(largest)
            if M["m00"] != 0:
                return [int(M["m10"] / M["m00"]), int(M["m01"] / M["m00"])]
        return [0, 0]
        
    mask_red1 = cv2.inRange(hsv, np.array([0, 100, 100]), np.array([10, 255, 255]))
    mask_red2 = cv2.inRange(hsv, np.array([160, 100, 100]), np.array([180, 255, 255]))
    mask_red = mask_red1 | mask_red2
    contours_r, _ = cv2.findContours(mask_red, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    cx_r, cy_r = 0, 0
    if contours_r:
        largest_r = max(contours_r, key=cv2.contourArea)
        M_r = cv2.moments(largest_r)
        if M_r["m00"] != 0:
            cx_r, cy_r = int(M_r["m10"] / M_r["m00"]), int(M_r["m01"] / M_r["m00"])

    cx_g, cy_g = get_centroid([40, 100, 100], [80, 255, 255])
    cx_b, cy_b = get_centroid([100, 100, 100], [140, 255, 255])
    cx_y, cy_y = get_centroid([20, 100, 100], [40, 255, 255])
    
    result["corner_points_detected"] = [[cx_r, cy_r], [cx_g, cy_g], [cx_b, cy_b], [cx_y, cy_y]]

    # ==========================================
    # STEP 2: Perspective Transformation
    # ==========================================
   
    src_pts = np.float32(result["corner_points_detected"])
    
    dst_pts = np.float32([[0, 0], [500, 0], [500, 500], [0, 500]])
    
    matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)
    warped = cv2.warpPerspective(img, matrix, (500, 500))

    # ==========================================
    # STEP 3: Robot Detection on Warped Arena
    # ==========================================
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    parameters = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(dictionary, parameters)
    
    corners, ids, rejected = detector.detectMarkers(warped)
    
    if ids is not None:
        for i in range(len(ids)):
            if ids[i][0] == 1: 
                marker_corners = corners[i][0]
                cx = int(np.mean(marker_corners[:, 0]))
                cy = int(np.mean(marker_corners[:, 1]))
                result["robot_pixel_coord"] = [cx, cy]
                break

    # ==========================================
    # STEP 4: Real-World Coordinate Conversion
    # ==========================================
    if result["robot_pixel_coord"]:
        px, py = result["robot_pixel_coord"]
        
        scale = 200.0 / 500.0
        
        result["robot_real_world_coord"] = [round(px * scale, 1), round(py * scale, 1)]

    return result

if __name__ == "__main__":
    # Test your function
    output = map_arena()
    print("Task 2B Output:")
    print(output)
