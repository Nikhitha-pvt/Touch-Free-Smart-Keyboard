

import cv2
import mediapipe as mp
import time
import speech_recognition as sr

# -------------------------------
#   MEDIAPIPE HANDS INITIALIZATION
# -------------------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=2,  # Track up to two hands
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# -------------------------------
#   CAPTURE SETUP
# -------------------------------
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# -------------------------------
#   KEYBOARD LAYOUT & SHIFT MAPPING
# -------------------------------
non_shift_keys = [
    [("", 1), ("1", 1), ("2", 1), ("3", 1), ("4", 1), ("5", 1), ("6", 1), ("7", 1), ("8", 1), ("9", 1), ("0", 1), ("-", 1), ("=", 1), ("Backspace", 1.5)],
    [("Tab", 1.5), ("Q", 1), ("W", 1), ("E", 1), ("R", 1), ("T", 1), ("Y", 1), ("U", 1), ("I", 1), ("O", 1), ("P", 1), ("[", 1), ("]", 1), ("\\", 1)],
    [("Caps", 1.75), ("A", 1), ("S", 1), ("D", 1), ("F", 1), ("G", 1), ("H", 1), ("J", 1), ("K", 1), ("L", 1), (";", 1), ("'", 1), ("Enter", 1.75)],
    [("Shift", 2.25), ("Z", 1), ("X", 1), ("C", 1), ("V", 1), ("B", 1), ("N", 1), ("M", 1), (",", 1), (".", 1), ("/", 1), ("Shift", 2.25)],
    [("Ctrl", 1.5), ("Win", 1.5), ("Alt", 1.5), ("Space", 5), ("Alt", 1.5), ("Menu", 1.5), ("Ctrl", 1.5)]
]

shift_map = {
    "": "~", "1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^",
    "7": "&", "8": "*", "9": "(", "0": ")", "-": "_", "=": "+",
    "[": "{", "]": "}", "\\": "|", ";": ":", "'": "\"", ",": "<",
    ".": ">", "/": "?"
}

typed_text = ""
voice_text = ""  # Variable to store the recognized voice text

# Hover / press detection:
HOVER_DELAY = 0.3  # Reduced for faster typing
hover_data = {}

# Track Caps Lock and Shift states
caps_on = False
shift_on = False

FINGERTIPS = [4, 8, 12, 16, 20]  # for each hand

# -------------------------------
#   KEYBOARD DRAWING
# -------------------------------
def build_shifted_layout(base_layout):
    shifted_layout = []
    for row in base_layout:
        shifted_row = []
        for (key_label, width_mul) in row:
            if len(key_label) == 1:
                if key_label.isalpha():
                    shifted_row.append((key_label.upper(), width_mul))
                elif key_label in shift_map:
                    shifted_row.append((shift_map[key_label], width_mul))
                else:
                    shifted_row.append((key_label, width_mul))
            else:
                shifted_row.append((key_label, width_mul))
        shifted_layout.append(shifted_row)
    return shifted_layout

def draw_keyboard(img, layout):
    key_boxes = {}
    h, w, _ = img.shape
    kb_height = 300
    kb_y = h - kb_height - 10
    margin = 5
    row_height = (kb_height - (len(layout) + 1) * margin) / len(layout)

    for i, row in enumerate(layout):
        y1 = int(kb_y + margin + i * (row_height + margin))
        y2 = int(y1 + row_height)
        total_mul = sum(r[1] for r in row)
        row_width = w - (len(row) + 1) * margin
        unit_width = row_width / total_mul

        x = margin
        for (key_label, mul) in row:
            key_w = int(unit_width * mul)
            x1 = int(x)
            x2 = int(x + key_w)
            cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 0), 2)
            font_scale = 1
            thickness = 2
            (text_w, text_h), _ = cv2.getTextSize(key_label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
            tx = x1 + (key_w - text_w) // 2
            ty = y1 + (int(row_height) + text_h) // 2
            cv2.putText(img, key_label, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 0, 0), thickness)
            key_boxes[key_label] = (x1, y1, x2, y2)
            x += key_w + margin

    return img, key_boxes

# -------------------------------
#   KEY PRESS LOGIC
# -------------------------------
def process_key_press(key):
    global typed_text, caps_on, shift_on

    if key == "Backspace":
        typed_text = typed_text[:-1] if typed_text else ""
    elif key == "Enter":
        typed_text += "\n"
    elif key == "Space":
        typed_text += " "
    elif key == "Tab":
        typed_text += "\t"
    elif key == "Caps":
        caps_on = not caps_on
    elif key == "Shift":
        shift_on = not shift_on
    elif key in ["Ctrl", "Win", "Alt", "Menu"]:
        pass
    else:
        typed_text += key

    if shift_on and key not in ["Shift", "Backspace", "Enter", "Caps", "Tab", "Ctrl", "Win", "Alt", "Menu"]:
        shift_on = False

# -------------------------------
#   VOICE RECOGNITION FUNCTION
# -------------------------------
def listen_for_voice():
    global voice_text
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)
        print("Listening for your voice...")
        audio = recognizer.listen(source)
        try:
            voice_text = recognizer.recognize_google(audio)
            print(f"Recognized voice: {voice_text}")
        except sr.UnknownValueError:
            voice_text = "Sorry, I did not understand that."
        except sr.RequestError:
            voice_text = "Sorry, there was an error with the speech service."

# -------------------------------
#   MAIN LOOP
# -------------------------------
while True:
    success, img = cap.read()
    if not success:
        break
    img = cv2.flip(img, 1)
    h, w, _ = img.shape

    if shift_on or caps_on:
        layout = build_shifted_layout(non_shift_keys)
    else:
        layout = non_shift_keys

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    img, key_boxes = draw_keyboard(img, layout)

    # Display both typed and voice text
    cv2.rectangle(img, (10, 10), (w - 10, 100), (0, 0, 0), -1)
    cv2.putText(img, f"Typed: {typed_text}", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    cv2.putText(img, f"Voice: {voice_text}", (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            for tip_id in FINGERTIPS:
                tip = hand_landmarks.landmark[tip_id]
                fx, fy = int(tip.x * w), int(tip.y * h)
                cv2.circle(img, (fx, fy), 10, (0, 255, 0), cv2.FILLED)

                hovered_key_label = None
                for k_label, (x1, y1, x2, y2) in key_boxes.items():
                    if x1 < fx < x2 and y1 < fy < y2:
                        hovered_key_label = k_label
                        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 3)
                        break

                if tip_id not in hover_data:
                    hover_data[tip_id] = {'hover_key': None, 'hover_start': 0}

                if hovered_key_label is not None:
                    if hover_data[tip_id]['hover_key'] != hovered_key_label:
                        hover_data[tip_id]['hover_key'] = hovered_key_label
                        hover_data[tip_id]['hover_start'] = time.time()
                    else:
                        if time.time() - hover_data[tip_id]['hover_start'] >= HOVER_DELAY:
                            process_key_press(hovered_key_label)
                            hover_data[tip_id]['hover_start'] = time.time() + 0.2
                else:
                    hover_data[tip_id]['hover_key'] = None
                    hover_data[tip_id]['hover_start'] = 0

    cv2.imshow("Virtual Keyboard", img)

    # Call voice recognition function every 5 seconds
    listen_for_voice()

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
