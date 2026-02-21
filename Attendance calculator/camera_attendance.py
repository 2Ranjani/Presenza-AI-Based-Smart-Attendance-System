import cv2
import face_recognition
import pickle
import csv
import os
from datetime import date
import numpy as np

DATA_FILE = "faces.pkl"
ATTENDANCE_FILE = "attendance.csv"

# ---------------- Load face data ----------------
if not os.path.exists(DATA_FILE):
    print("❌ faces.pkl not found. Register faces first.")
    exit()

with open(DATA_FILE, "rb") as f:
    data = pickle.load(f)

known_encodings = data["encodings"]
students = data["students"]

# ---------------- Prepare attendance file ----------------
today = date.today().isoformat()
marked_today = set()

if os.path.exists(ATTENDANCE_FILE):
    with open(ATTENDANCE_FILE, "r", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) > 0 and row[0] == today:
                marked_today.add(row[1])
else:
    with open(ATTENDANCE_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Register Number", "Name", "Status"])

# ---------------- Open Camera ----------------
cap = cv2.VideoCapture(0)
print("🎥 Attendance camera started")
print("➡ Press 'Q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb)
    face_encodings = face_recognition.face_encodings(rgb, face_locations)

    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):

        matches = face_recognition.compare_faces(
            known_encodings, face_encoding, tolerance=0.5
        )
        face_distances = face_recognition.face_distance(
            known_encodings, face_encoding
        )

        name_text = "UNKNOWN"

        if len(face_distances) > 0:
            best_match = np.argmin(face_distances)

            if matches[best_match]:
                student = students[best_match]
                name_text = f"{student['name']} ({student['regno']})"

                # Mark attendance once per day
                if student["regno"] not in marked_today:
                    with open(ATTENDANCE_FILE, "a", newline="") as f:
                        writer = csv.writer(f)
                        writer.writerow([
                            today,
                            student["regno"],
                            student["name"],
                            "Present"
                        ])
                    marked_today.add(student["regno"])

        # Draw box & name
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(
            frame,
            name_text,
            (left, top - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    cv2.imshow("Attendance System", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
print("👋 Attendance closed")
