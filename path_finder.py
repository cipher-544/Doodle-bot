# path_finder.py
# Reads the pattern image, finds the ArUco markers, and prints the move list
# for the Arduino.  Run it with:   python path_finder.py pattern1.png

import sys
import cv2
import numpy as np

# 1. Which image to read (you can type the name after the command)
image_file = sys.argv[1] if len(sys.argv) > 1 else "pattern1.png"
img = cv2.imread(image_file)
if img is None:
    print("Could not open", image_file, "- check the file name and folder.")
    sys.exit()

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 2. Try the common ArUco "dictionaries" until one finds markers
#    (we don't know which one the organisers used, so we try them all)
DICTS = ["DICT_4X4_50", "DICT_5X5_50", "DICT_6X6_50", "DICT_7X7_50", "DICT_ARUCO_ORIGINAL"]
corners, ids, used = None, None, None
for name in DICTS:
    dictionary = cv2.aruco.getPredefinedDictionary(getattr(cv2.aruco, name))
    detector = cv2.aruco.ArucoDetector(dictionary, cv2.aruco.DetectorParameters())
    c, i, _ = detector.detectMarkers(gray)
    if i is not None and (ids is None or len(i) > len(ids)):
        corners, ids, used = c, i, name

if ids is None:
    print("No ArUco markers found.")
    sys.exit()
print("Dictionary:", used, "| markers found:", len(ids))

# 3. Centre of each marker = average of its 4 corners. Sort by ID (0, 1, 2 ...)
centres = {}
for marker_corners, marker_id in zip(corners, ids.flatten()):
    centres[int(marker_id)] = marker_corners[0].mean(axis=0)
order = sorted(centres)
points = [centres[k] for k in order]
print("Marker order:", order)

# 4. Direction of each line: only up / down / left / right (90 degree pattern)
def direction(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    if abs(dx) > abs(dy):
        return (1, 0) if dx > 0 else (-1, 0)
    return (0, 1) if dy > 0 else (0, -1)   # in images, y grows DOWNWARDS

dirs = [direction(points[k], points[k + 1]) for k in range(len(points) - 1)]

# 5. Compare each line with the next one to get Left or Right
moves = ["F"]                      # first line: go forward
for d1, d2 in zip(dirs, dirs[1:]):
    cross = d1[0] * d2[1] - d1[1] * d2[0]
    if cross > 0:
        moves.append("R")          # clockwise on screen = right turn
    elif cross < 0:
        moves.append("L")
    else:
        moves.append("S")          # same direction, no turn
    moves.append("F")
moves.append("E")                  # end: stop and turn on the LED

print("Moves:", " ".join(moves))
print()
print("Copy this line into the Arduino code:")
print("char moves[] = {" + ", ".join("'" + m + "'" for m in moves) + "};")

# 6. Show the result so you can check it by eye (press any key to close)
cv2.aruco.drawDetectedMarkers(img, corners, ids)
for p1, p2 in zip(points, points[1:]):
    cv2.line(img, tuple(int(v) for v in p1), tuple(int(v) for v in p2), (0, 0, 255), 3)
cv2.imwrite("result.png", img)
try:
    cv2.imshow("Detected path (press any key)", cv2.resize(img, (720, 720)))
    cv2.waitKey(0)
    cv2.destroyAllWindows()
except cv2.error:
    print("Saved result.png")