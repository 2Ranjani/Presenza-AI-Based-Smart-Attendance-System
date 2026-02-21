import cv2
import face_recognition
import pickle
import os

DATA_FILE = "faces.pkl"

# ---------------- Load existing data safely ----------------
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "rb") as f:
        data = pickle.load(f)
else:
    data = {
        "encodings": [],
        "students": []
    }

# ---------------- Open Camera ----------------
cap = cv2.VideoCapture(0)

print("📸 Camera started")
print("➡ Press 'S' to save face")
print("➡ Press 'Q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Camera error")
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb)

    # Draw rectangle if ONE face detected
    if len(face_locations) == 1:
        top, right, bottom, left = face_locations[0]
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

    cv2.imshow("Register New Face", frame)
    key = cv2.waitKey(1) & 0xFF

    # ---------------- Save Face ----------------
    if key == ord("s"):
        if len(face_locations) != 1:
            print("⚠ Please ensure exactly ONE face is visible")
            continue

        name = input("Enter Student Name: ").strip().upper()
        regno = input("Enter Register Number: ").strip()

        # Check duplicate register number
        for student in data["students"]:
            if student["regno"] == regno:
                print("❌ Register number already exists!")
                break
        else:
            encoding = face_recognition.face_encodings(rgb, face_locations)[0]

            data["encodings"].append(encoding)
            data["students"].append({
                "name": name,
                "regno": regno
            })

            with open(DATA_FILE, "wb") as f:
                pickle.dump(data, f)

            print("✅ Face registered successfully!")

    # ---------------- Quit ----------------
    if key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
print("👋 Registration closed")
