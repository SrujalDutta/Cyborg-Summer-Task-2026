#!/usr/bin/env python3
import cv2
import numpy as np


def analyze_arena(input_image):

    # ==========================================
    # LOAD IMAGE
    # ==========================================

    image = cv2.imread(input_image)

    if image is None:

        print("Error loading image.")
        return {}

    # ==========================================
    # INITIALIZE OUTPUT
    # ==========================================

    result = {

        "arena_size": None,
        "start": None,
        "goal": None,
        "special_cells": {}

    }

    # ==========================================
    # WRITE YOUR LOGIC BELOW
    # ==========================================

    '''
    Steps you may follow:

    1. Detect arena size
    2. Divide arena into grid cells
    3. Convert image to HSV 
    4. Detect START cell
    5. Detect GOAL cell
    6. Detect special colored cells
    7. Map cells to arena coordinates
    8. Store outputs in result dictionary

    Color Meaning
    Red : Danger Zone
    Green : Safe Zone
    Blue : Refuel Station
    Orange : Slow Terrain
    Yellow : Start Position
    Cyan : Goal Position
    '''
    
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    v = np.median(gray)
    sigma = 0.33
    lower = int(max(0, (1.0 - sigma) * v))
    upper = int(min(255, (1.0 + sigma) * v))
    edges = cv2.Canny(gray, lower, upper)
    proj_x = np.sum(edges, axis=0)/255.0
    proj_y = np.sum(edges, axis=1)/255.0
    peaks_x = np.where(proj_x > image.shape[0] * 0.4)[0]
    peaks_y = np.where(proj_y > image.shape[1] * 0.4)[0]

    def group_peaks(peaks, min_dist=15):
        if len(peaks) == 0:
            return []
        
        curr = [peaks[0]]
        groups = []

        for p in peaks[1:]:
            if p - curr[-1] <= min_dist:
                curr.append(p)
            else:
                groups.append(int(np.mean(curr)))
                curr = [p]
        
        groups.append(int(np.mean(curr)))
        return groups

    grid_x = group_peaks(peaks_x)
    grid_y = group_peaks(peaks_y)

    arena_size_x = len(grid_x) - 1
    arena_size_y = len(grid_y) - 1
    arena_size = max(arena_size_x, arena_size_y)

    result["arena_size"] = arena_size

    start_x, end_x = grid_x[0], grid_x[-1]
    start_y, end_y = grid_y[0], grid_y[-1]

    cell_w = (end_x - start_x)/arena_size
    cell_h = (end_y - start_y)/arena_size

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    for r in range(arena_size):
        for c in range(arena_size):

            cx1 = int(start_x + c * cell_w + cell_w * 0.25)
            cy1 = int(start_y + r * cell_h + cell_h * 0.25)
            cx2 = int(start_x + c * cell_w + cell_w * 0.75)
            cy2 = int(start_y + r * cell_h + cell_h * 0.75) 

            roi_hsv = hsv[cy1:cy2, cx1:cx2]

            color_ranges = {
                "DANGER": [((0, 100, 100), (10, 255, 255)), ((160, 100, 100), (180, 255, 255))],
                "SAFE":   [((40, 100, 100), (80, 255, 255))],
                "REFUEL": [((100, 100, 100), (140, 255, 255))],
                "SLOW":   [((10, 100, 100), (25, 255, 255))],
                "START":  [((25, 100, 100), (35, 255, 255))],
                "GOAL":   [((80, 100, 100), (100, 255, 255))]
            }

            best_color = None
            max_pixels = 0

            for color_name, ranges in color_ranges.items():
                count = 0
                for (lower, upper) in ranges:
                    mask = cv2.inRange(roi_hsv, np.array(lower), np.array(upper))
                    count += cv2.countNonZero(mask)

                if count > max_pixels:
                    max_pixels = count
                    best_color = color_name

            roi_area = roi_hsv.shape[0] * roi_hsv.shape[1]

            if max_pixels > roi_area * 0.05 and best_color is not None:
                col_str = chr(ord('A') + c)
                row_str = str(arena_size - r)
                coord = f"{col_str}{row_str}"
 
                if best_color == "START":
                    result["start"] = coord
                elif best_color == "GOAL":
                    result["goal"] = coord
                else:
                    result["special_cells"][coord] = best_color

    # Example:

    # result["arena_size"] = 8
    # result["start"] = "A1"
    # result["goal"] = "H8"

    # result["special_cells"]["B2"] = "DANGER"
    # result["special_cells"]["D5"] = "SAFE"

    # ==========================================
    # SORT SPECIAL CELLS
    # ==========================================

    sorted_cells = dict(

        sorted(

            result["special_cells"].items(),

            key=lambda item: (

                item[0][0],
                int(item[0][1:])

            )
        )
    )

    result["special_cells"] = sorted_cells

    # ==========================================
    # RETURN FINAL OUTPUT
    # ==========================================

    return result
