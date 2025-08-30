import cv2

def test_multiple_cams(cam_indexes):
    cameras = []
    
    # Initialize cameras
    for index in cam_indexes:
        cap = cv2.VideoCapture(index)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 15)

        if cap.isOpened():
            cameras.append((index, cap))
        else:
            print(f"Camera {index} could not be opened.")
    
    if not cameras:
        print("No cameras available.")
        return
    
    try:
        while True:
            for index, cap in cameras:
                ret, frame = cap.read()
                if ret:
                    cv2.imshow(f"Camera {index}", frame)
                else:
                    print(f"Camera {index} failed to capture frame.")
            
            # Exit on pressing 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        # Release all cameras and close windows
        for _, cap in cameras:
            cap.release()
        cv2.destroyAllWindows()

# Specify the camera indices to test
camera_indices = [0, 1, 2, 3, 4, 5, 6, 7, 8] 
test_multiple_cams(camera_indices)


# import cv2

# def test_camera(index):
#     cap = cv2.VideoCapture(index)
#     if not cap.isOpened():
#         print(f"Camera {index} could not be opened.")
#         return

#     print(f"Cam   era {index} opened successfully.")
#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             print(f"Camera {index} failed to capture frame.")
#             break

#         cv2.imshow(f"Camera {index}", frame)
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cap.release()
#     cv2.destroyAllWindows()

# # Test camera at index 0
# test_camera(4)
