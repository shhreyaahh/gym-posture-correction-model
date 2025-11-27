# streamlit run app.py  

import streamlit as st
import cv2
import mediapipe as mp
import numpy as np

st.set_page_config(page_title="Gym Posture Correction Model", layout="wide")
st.title("🏋️‍♀️ Gym Posture Correction System")
st.markdown("**By Shreya | KIIT University**")

#---------------------------------------------------------------------------------
# adding css

st.markdown("""
    <style>
    /* Overall font size */
    html, body, [class*="css"] {
        font-size: 20px;
        font-family: 'Segoe UI', sans-serif;
    }

    /* Title */
    h1 {
        font-size: 40px !important;
        text-align: center;
        color: #ff4b4b;
        font-weight: 800;
        letter-spacing: 1px;
    }

    /* Subtitle / credits */
    .stMarkdown {
        text-align: center;
        font-size: 20px !important;
        color: #666;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #2a2a2a;
        color: #ffffff;
        border-right: 2px solid #000000;
        
    }
            
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3 {
        color: #ffcc00;
    }

    /* Sidebar radio buttons */
    div[role="radiogroup"] label {
        font-size: 10px !important;
        margin-bottom: 10px;
    }

    /* Buttons / checkboxes */
    .stCheckbox label {
        font-size: 20px !important;
    }

    /* Camera frame */
    img {
        border-radius: 20px;
        box-shadow: 0px 0px 25px rgba(128, 128, 128, 0.2);
        margin-top: 20px;
    }

    /* Light mode fallback */
    @media (prefers-color-scheme: light) {
    section[data-testid="stSidebar"] {
        background: #d3d3d3;
        color: #fcfeff;
        border-right: 2px solid #000000;
    }
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3 {
        color: #ff4b4b;
    }
    img {
        box-shadow: 0 0 25px rgba(128, 128, 128, 0.2);
    }
}
    
    </style>
""", unsafe_allow_html=True)

#-----------------------------------------------------------------------------------

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

st.sidebar.header("💪 Select Exercise")
exercise = st.sidebar.radio("Choose:", ["Bicep Curl", "Squat", "Push-up", "Plank"])
run = st.sidebar.checkbox("Start Camera")

# Create centered layout for the video feed
col1, col2, col3 = st.columns([0.1, 0.8, 0.1])
with col2:
    FRAME_WINDOW = st.image([])

camera = cv2.VideoCapture(0)

counter = 0
stage = None
feedback = ""

def calculate_angle(a,b,c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians*180.0/np.pi)
    if angle > 180.0:
        angle = 360 - angle
    return angle

def bicep_curl(landmarks):
    global stage, counter, feedback
    shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
    elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
             landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
    wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
             landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
    
    angle = calculate_angle(shoulder, elbow, wrist)
    
    if angle > 160:
        stage = "down"
        feedback = "Arm down"
    if angle < 40 and stage == "down":
        stage = "up"
        counter += 1
        feedback = "Good! Rep counted"
    elif stage == "up":
        feedback = "Arm up"
    return angle

def squat(landmarks):
    global stage, counter, feedback
    hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
           landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
    knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
            landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
    ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
             landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
    
    angle = calculate_angle(hip, knee, ankle)
    
    if angle > 160:
        stage = "up"
        feedback = "Stand tall"
    if angle < 90 and stage == "up":
        stage = "down"
        counter += 1
        feedback = "Good squat! Rep counted"
    elif stage == "down":
        feedback = "Squat down"
    return angle

def pushup(landmarks):
    global stage, counter, feedback
    shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
    elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
             landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
    wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
             landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
    
    angle = calculate_angle(shoulder, elbow, wrist)
    
    if angle > 160:
        stage = "up"
        feedback = "Up position"
    if angle < 90 and stage == "up":
        stage = "down"
        counter += 1
        feedback = "Down! Rep counted"
    elif stage == "down":
        feedback = "Lower down"
    return angle

def plank(landmarks):
    global feedback
    shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
    hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
           landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
    ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
             landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
    
    angle = calculate_angle(shoulder, hip, ankle)
    
    if angle < 160:
        feedback = "Keep your back straight!"
    else:
        feedback = "Good posture"
    return angle

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while run:
        ret, frame = camera.read()
        if not ret:
            st.write("⚠️ Cannot access camera.")
            break
        frame = cv2.flip(frame, 1)
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(image)
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

            if exercise == "Bicep Curl":
                angle = bicep_curl(landmarks)
            elif exercise == "Squat":
                angle = squat(landmarks)
            elif exercise == "Push-up":
                angle = pushup(landmarks)
            elif exercise == "Plank":
                angle = plank(landmarks)

            cv2.putText(image, f"Reps: {counter}", (10,50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2, cv2.LINE_AA)
            cv2.putText(image, f"{feedback}", (10,100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2, cv2.LINE_AA)

        # Resize and display with full container width
        image = cv2.resize(image, (1280, 720))
        with col2:
            FRAME_WINDOW.image(image, channels="BGR", use_container_width=True)

camera.release()


