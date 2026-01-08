import cv2
import mediapipe as mp
import platform
import ctypes
import os


OS = platform.system()

def set_system_volume(volume_percentage): # this might cause a little lag on the webcam 
    
    if OS == "Windows": # if OS == "windows" was made w chatgpt because i didnt know how to change the volume on windows
        devices = ctypes.windll.winmm.waveOutGetNumDevs()
        for i in range(devices):
            ctypes.windll.winmm.waveOutSetVolume(i, int(volume_percentage * 655.35) | (int(volume_percentage * 655.35) << 16))
    elif OS == "Darwin":  
        os.system(f"osascript -e 'set volume output volume {volume_percentage}'")
    elif OS == "Linux":
        os.system(f"amixer sset 'Master' {volume_percentage}%")
    else:
        print("your OS is not supported.")


mp_draw = mp.solutions.drawing_utils
mp_hands = mp.solutions.hands
pinching_mode = False
last_volume = 0
cap = cv2.VideoCapture(0)
with mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.5) as hands:
    while True:
        success, frame = cap.read()
        frame = cv2.flip(frame, 1)
        if not success:
            break

        cv2.putText(frame, "Press q to quit", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, "HELP MENU:", (10, 500), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2) 
        cv2.putText(frame, "1. p = Volume control", (10, 540), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        results = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if results.multi_hand_landmarks:
            fingers = 0
            for hand_landmarks in results.multi_hand_landmarks:
                thumb_tip = hand_landmarks.landmark[4]
                index_finger_tip = hand_landmarks.landmark[8]
                distance = ((thumb_tip.x - index_finger_tip.x) ** 2 + (thumb_tip.y - index_finger_tip.y) ** 2) ** 0.5
                if pinching_mode:
                    cv2.line(frame,
                             (int(thumb_tip.x * frame.shape[1]), int(thumb_tip.y * frame.shape[0])),
                             (int(index_finger_tip.x * frame.shape[1]), int(index_finger_tip.y * frame.shape[0])),
                             (0, 255, 255), 2)
                    volumepercentage = max(
                        0, min(100, int((1 - distance / 0.3) * 100))
                    )

                    cv2.rectangle(frame, (10, 560), (210, 590), (255, 255, 255), 1)
                    cv2.rectangle(frame, (10, 560), (10 + volumepercentage * 2, 590), (0, 255, 0), 2)
                    cv2.putText(frame, f"Volume: {volumepercentage}%",
                    (220, 585),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                    if abs(volumepercentage - last_volume) >= 6:
                        set_system_volume(volumepercentage)
                        last_volume = volumepercentage

                finger_tips = [8, 12, 16, 20]
                finger_pips = [6, 10, 14, 18]
                for tip, pip in zip(finger_tips, finger_pips):
                    if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[pip].y:
                        fingers += 1        
                
                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )
            cv2.putText(frame, f'Fingers: {fingers}', (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        if results.multi_hand_landmarks:
            cv2.putText(frame, "Hands detected", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        else:
            cv2.putText(frame, "No hand detected", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

            
        cv2.imshow("Webcam", frame)
        key = cv2.waitKey(1) & 0xFF 

        if key == ord('q'):
            break
        if key == ord('p'):
            pinching_mode = not pinching_mode


cap.release()
cv2.destroyAllWindows()
