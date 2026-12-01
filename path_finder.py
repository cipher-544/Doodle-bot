# path_finder.py
# Reads the pattern image, finds the ArUco markers, and prints the move list
# for the Arduino.  Run it with:   python path_finder.py pattern1.png
#
# New: safety checks (so we don't lose points) and arena placement help.

import sys
import cv2
import numpy as np

ARENA_CM = 250        # arena is 250 x 250 cm
MARGIN_CM = 25        # keep the drawing this far from every edge (bot size + safety)

# 1. Which image to read (you can type the name after the command)
image_file = sys.argv[1] if len(sys.argv) > 1 else "pattern1.png"
img = cv2.imread(image_file)
if img is None:
    print("Could not open", image_file, "- check the file name and folder.")
    sys.exit()

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 2. Try the common ArUco dictionaries, on the normal and a 2x bigger image.
#    Keep whichever finds the most markers.
DICTS = ["DICT_4X4_50", "DICT_5X5_50", "DICT_6X6_50", "DICT_7X7_50", "DICT_ARUCO_ORIGINAL"]
corners, ids, used = None, None, None
for scale in (1, 2):
    g = gray if scale == 1 else cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    for name in DICTS:
        dictionary = cv2.aruco.getPredefinedDictionary(getattr(cv2.aruco, name))
        detector = cv2.aruco.ArucoDetector(dictionary, cv2.aruco.DetectorParameters())
        c, i, _ = detector.detectMarkers(g)
        if i is not None and (ids is None or len(i) > len(ids)):
            corners = [x / scale for x in c]
            ids, used = i, name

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

# ---- SAFETY CHECKS: each problem here would cost -5 per wrong turn ----
problems = []
if order != list(range(len(order))):
    missing = sorted(set(range(max(order) + 1)) - set(order))
    problems.append(f"Marker IDs are not 0,1,2... in a row. Missing: {missing}")

lengths = [float(np.linalg.norm(points[k + 1] - points[k])) for k in range(len(points) - 1)]
line_px = float(np.median(lengths)) if lengths else 0
for k, L in enumerate(lengths):
    if abs(L - line_px) > 0.15 * line_px:
        problems.append(f"Line {order[k]}->{order[k+1]} is {L:.0f}px, others are about {line_px:.0f}px")
for k in range(len(points) - 1):
    dx, dy = abs(points[k + 1][0] - points[k][0]), abs(points[k + 1][1] - points[k][1])
    if min(dx, dy) > 0.15 * max(dx, dy):
        problems.append(f"Line {order[k]}->{order[k+1]} is not straight up/down/left/right")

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
        problems.append("Two lines in a row go the same way (no turn) - check result.png")
    moves.append("F")
moves.append("E")                  # end: stop and turn on the LED

print("Moves:", " ".join(moves))
print("Turns:", sum(m in "LR" for m in moves))
print()
print("Copy this line into the Arduino code:")
print("char moves[] = {" + ", ".join("'" + m + "'" for m in moves) + "};")

# ---- ARENA PLACEMENT: so the bot never leaves the arena (-10) ----
if line_px > 0:
    grid = [((p - points[0]) / line_px).round() for p in points]   # in "line" units
    xs, ys = [g[0] for g in grid], [g[1] for g in grid]
    wide, tall = max(xs) - min(xs), max(ys) - min(ys)
    biggest = max(wide, tall, 1)
    max_line_cm = (ARENA_CM - 2 * MARGIN_CM) / biggest
    line_cm = min(round(max_line_cm * 0.9), 60)
    # centre the drawing in the arena; find where START lands
    start_x = ARENA_CM / 2 + (0 - (min(xs) + max(xs)) / 2) * line_cm
    start_y = ARENA_CM / 2 + (0 - (min(ys) + max(ys)) / 2) * line_cm
    face = {(1, 0): "RIGHT", (-1, 0): "LEFT", (0, 1): "DOWN", (0, -1): "UP"}[dirs[0]]
    print()
    print("ARENA PLACEMENT (arena turned the same way as the image):")
    print(f"  Pattern size: {wide:.0f} lines wide x {tall:.0f} lines tall")
    print(f"  Longest safe line: {max_line_cm:.0f} cm  -> use about {line_cm} cm per line")
    print(f"  Tune FORWARD_MS so one line = {line_cm} cm")
    print(f"  Put the PEN at {start_x:.0f} cm from the LEFT edge, {start_y:.0f} cm from the TOP edge")
    print(f"  Bot must FACE {face} (as seen in the image)")

print()
if problems:
    print("WARNING - check result.png before uploading:")
    for p in problems:
        print("  -", p)
else:
    print("All checks passed.")

# 6. Show the result so you can check it by eye (press any key to close)
cv2.aruco.drawDetectedMarkers(img, [c.astype(np.float32) for c in corners], ids)
for p1, p2 in zip(points, points[1:]):
    cv2.line(img, tuple(int(v) for v in p1), tuple(int(v) for v in p2), (0, 0, 255), 3)
cv2.imwrite("result.png", img)
try:
    cv2.imshow("Detected path (press any key)", cv2.resize(img, (720, 720)))
    cv2.waitKey(0)
    cv2.destroyAllWindows()
except cv2.error:
    print("Saved result.png")