import cv2
import numpy as np
import time
import os

# Global variables
drawing = False
ix, iy = -1, -1
roi_coords = None # (x1, y1, x2, y2)
crop_mode = False
color_mode = 'normal' # normal, gray, hsv, lab

def mouse_callback(event, x, y, flags, param):
    global ix, iy, drawing, roi_coords, crop_mode

    if crop_mode:
        return

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        ix, iy = x, y
        roi_coords = (x, y, x, y)

    elif event == cv2.EVENT_MOUSEMOVE:
        if drawing:
            roi_coords = (min(ix, x), min(iy, y), max(ix, x), max(iy, y))

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        roi_coords = (min(ix, x), min(iy, y), max(ix, x), max(iy, y))

def main():
    global crop_mode, color_mode, roi_coords

    print("Opening webcam...")
    print("Controls:")
    print("  Color Modes: 'n' (Normal), 'g' (Gray), 'h' (HSV), 'l' (LAB)")
    print("  Cropping: Drag mouse to select area.")
    print("            Press 'c' to crop to selection.")
    print("            Press 'r' to reset view.")
    print("  Save: 's' to save current view.")
    print("  Quit: 'q'")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    cv2.namedWindow('Color & Crop')
    cv2.setMouseCallback('Color & Crop', mouse_callback)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Apply cropping if in crop mode and we have valid coords
        display_frame = frame.copy()
        
        if crop_mode and roi_coords:
            x1, y1, x2, y2 = roi_coords
            if x2 - x1 > 0 and y2 - y1 > 0:
                display_frame = display_frame[y1:y2, x1:x2]
                # Resize back to original size for better view? Or just show cropped?
                # Let's just show cropped.
            else:
                crop_mode = False # Invalid crop

        # Apply color conversion
        if color_mode == 'gray':
            display_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2GRAY)
            # Convert back to BGR so we can draw colored rectangles if needed (though we usually draw on original)
            # But for display, imshow handles 1 channel fine.
            # However, if we want to save or draw UI on top consistently, keeping 3 channels is easier.
            # Let's keep it 1 channel for true grayscale effect visually.
        elif color_mode == 'hsv':
            display_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2HSV)
        elif color_mode == 'lab':
            display_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2LAB)

        # Draw ROI rectangle if selecting (and not yet cropped)
        if not crop_mode and roi_coords:
            x1, y1, x2, y2 = roi_coords
            # If grayscale, we need to convert to BGR to draw colored rect, or draw white
            if len(display_frame.shape) == 2: # Grayscale
                cv2.rectangle(display_frame, (x1, y1), (x2, y2), (255), 2)
            else:
                cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        cv2.imshow('Color & Crop', display_frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break
        elif key == ord('s'):
            timestamp = int(time.time())
            filename = f"capture_{color_mode}_{timestamp}.jpg"
            cv2.imwrite(filename, display_frame)
            print(f"Saved {filename}")
        
        # Color switching
        elif key == ord('n'):
            color_mode = 'normal'
        elif key == ord('g'):
            color_mode = 'gray'
        elif key == ord('h'):
            color_mode = 'hsv'
        elif key == ord('l'):
            color_mode = 'lab'
        
        # Cropping
        elif key == ord('c'):
            if roi_coords:
                x1, y1, x2, y2 = roi_coords
                if x2 - x1 > 10 and y2 - y1 > 10: # Minimum size
                    crop_mode = True
                    print("Crop mode ON")
                else:
                    print("Selection too small")
        elif key == ord('r'):
            crop_mode = False
            roi_coords = None
            print("Reset view")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
