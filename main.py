#!/usr/bin/env python3
"""
Student Violation Tracking System with Authentication and Face Recognition
Enhanced with user accounts, face login, and violation tracking
"""

import sys
import cv2
import numpy as np
import dlib
import imutils
import os
import time
import json
from imutils import face_utils
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QHBoxLayout, QPushButton, QLabel, QTextEdit,
                            QLineEdit, QMessageBox, QComboBox, QFrame,
                            QGraphicsDropShadowEffect, QScrollArea, QGroupBox,
                            QDialog, QStackedWidget)
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize
from PyQt5.QtGui import QPixmap, QImage, QFont, QColor, QPainter, QPen, QIcon

# Import authentication system
from auth_system import LoginWindow, create_tables

# Try to import MySQL, but don't fail if not available
try:
    import mysql.connector
    from mysql.connector import Error
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False
    print("[WARNING] MySQL not available - using simplified mode")

# Create database tables if they don't exist
create_tables()

class AnimatedButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                          stop:0 #6a11cb, stop:1 #2575fc);
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 25px;
                font-size: 14px;
                font-weight: bold;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                          stop:0 #2575fc, stop:1 #6a11cb);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                          stop:0 #1a5cb3, stop:1 #4a0c8f);
            }
        """)
        self.setCursor(Qt.PointingHandCursor)

def create_shadow(self, radius=20, offset=5):
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(radius)
    shadow.setColor(QColor(0, 0, 0, 80))
    shadow.setOffset(offset, offset)
    return shadow

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.mysql_available = MYSQL_AVAILABLE
        if self.mysql_available:
            self.connect_mysql()
        else:
            print("[INFO] Using file-based storage (violations.json)")

    def connect_mysql(self):
        """Connect to MySQL database"""
        if not self.mysql_available:
            return False

        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                user='root',
                password='ndbeueoUsjs(08)',  # Using the password from your configuration
                database='violation_tracker'
            )
            if self.connection.is_connected():
                print("[OK] Connected to MySQL database")
                return True
        except Error as e:
            print(f"[ERROR] MySQL connection error: {e}")
            print("[INFO] Falling back to file-based storage")

        self.mysql_available = False
        return False

    def save_violation(self, student_name, violation_type, description, reported_by=None):
        """Save violation to database or file"""
        current_timestamp = datetime.now()

        if self.mysql_available and self.connection:
            # Save to MySQL
            try:
                cursor = self.connection.cursor()
                # Map the typed student name to a user account (so violations go to that account)
                cursor.execute("SELECT id FROM users WHERE username = %s", (student_name,))
                row = cursor.fetchone()
                if not row:
                    cursor.close()
                    print("[ERROR] Student username not found in users table")
                    return False

                user_id = row[0]

                # Insert using the actual schema (user_id, violation_type, description, timestamp)
                try:
                    cursor.execute(
                        "INSERT INTO violations (user_id, violation_type, description, reported_by) VALUES (%s, %s, %s, %s)",
                        (user_id, violation_type, description, reported_by or "System")
                    )
                except Error:
                    cursor.execute(
                        "INSERT INTO violations (user_id, violation_type, description) VALUES (%s, %s, %s)",
                        (user_id, violation_type, description)
                    )

                self.connection.commit()
                cursor.close()
                print("[OK] Violation saved to MySQL database")
                return True
            except Error as e:
                print(f"[ERROR] MySQL save error: {e}")
                self.mysql_available = False

        # Fallback to JSON file storage
        return self.save_to_file(student_name, violation_type, description, current_timestamp)

    def save_to_file(self, student_name, violation_type, description, timestamp):
        """Save violation to JSON file"""
        try:
            # Load existing violations
            if os.path.exists('violations.json'):
                with open('violations.json', 'r') as f:
                    violations = json.load(f)
            else:
                violations = []

            # Add new violation
            violation = {
                'id': len(violations) + 1,
                'student_name': student_name,
                'violation_type': violation_type,
                'description': description,
                'timestamp': timestamp.isoformat()
            }
            violations.append(violation)

            # Save back to file
            with open('violations.json', 'w') as f:
                json.dump(violations, f, indent=2)

            print("[OK] Violation saved to file")
            return True
        except Exception as e:
            print(f"[ERROR] File save error: {e}")
            return False

    def get_violations(self, limit=10):
        """Get recent violations from database or file"""
        if self.mysql_available and self.connection:
            # Get from MySQL
            try:
                cursor = self.connection.cursor(dictionary=True)
                query = """
                    SELECT
                        v.id,
                        u.username AS student_name,
                        v.violation_type,
                        v.description,
                        v.timestamp,
                        v.reported_by
                    FROM violations v
                    JOIN users u ON u.id = v.user_id
                    ORDER BY v.timestamp DESC
                    LIMIT %s
                """
                cursor.execute(query, (limit,))
                violations = cursor.fetchall()
                cursor.close()
                return violations
            except Error as e:
                print(f"[ERROR] MySQL read error: {e}")
                self.mysql_available = False

        # Fallback to JSON file
        return self.get_from_file(limit)

    def get_from_file(self, limit=10):
        """Get violations from JSON file"""
        try:
            if os.path.exists('violations.json'):
                with open('violations.json', 'r') as f:
                    violations = json.load(f)
                return violations[-limit:]  # Return last N violations
            else:
                return []
        except Exception as e:
            print(f"[ERROR] File read error: {e}")
            return []

    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("[OK] Database connection closed")

class FaceDetector(QThread):
    update_frame_signal = pyqtSignal(np.ndarray, list, bool)
    violation_detected = pyqtSignal(str, str)
    
    def __init__(self):
        super().__init__()
        self.running = True
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
        self.last_violation_time = 0
        self.violation_cooldown = 5  # seconds between violation detections
        self.last_face_detection = 0
        self.face_detection_interval = 5  # Minimum seconds between face image saves
        
    def run(self):
        """Run the face detection loop"""
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                print("Error: Could not open camera.")
                return
                
            while self.running:
                try:
                    # Get frame from camera
                    ret, frame = cap.read()
                    if not ret:
                        continue
                        
                    # Resize frame for faster processing
                    frame = imutils.resize(frame, width=600)
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    
                    # Detect faces
                    rects = self.detector(gray, 0)
                    
                    # Check for hair violations
                    violation_detected = False
                    for rect in rects:
                        try:
                            # Get facial landmarks
                            shape = self.predictor(gray, rect)
                            shape = face_utils.shape_to_np(shape)
                            
                            # Get forehead and hairline points (approximate)
                            # Points 19-21: left eyebrow
                            # Points 22-26: right eyebrow
                            # Points 27-30: nose bridge
                            # Points 17-21: left eyebrow (including outer point)
                            # Points 22-26: right eyebrow (including outer point)
                            
                            # Calculate average y-coordinate of eyebrows
                            left_eyebrow_avg = np.mean(shape[17:22], axis=0)[1]  # y-coordinate
                            right_eyebrow_avg = np.mean(shape[22:27], axis=0)[1]  # y-coordinate
                            
                            # Get forehead points (points above eyebrows)
                            forehead_left = shape[19]  # Left eyebrow inner point
                            forehead_right = shape[24]  # Right eyebrow inner point
                            
                            # Check if hair is covering eyebrows
                            # We'll check if the area above the eyebrows has significant intensity change
                            # which might indicate hair covering the forehead/eyebrows
                            
                            # Get forehead region (rectangle above eyebrows)
                            y_start = max(0, int(min(forehead_left[1], forehead_right[1]) - 30))
                            y_end = int(max(forehead_left[1], forehead_right[1]) - 10)
                            x_start = int(forehead_left[0])
                            x_end = int(forehead_right[0])
                            
                            if y_end > y_start and x_end > x_start:
                                forehead_region = gray[y_start:y_end, x_start:x_end]
                                
                                # Calculate standard deviation of pixel intensities in forehead region
                                # Lower std dev might indicate hair covering the forehead
                                if forehead_region.size > 0:
                                    std_dev = np.std(forehead_region)
                                    
                                    # If std dev is below threshold, potential hair violation
                                    if std_dev < 20 and (time.time() - self.last_violation_time) > self.violation_cooldown:
                                        violation_detected = True
                                        self.last_violation_time = time.time()
                                        self.violation_detected.emit("Unknown Student", "Hair Violation - Hair covering eyebrows")
                                        # Save the frame when violation is detected
                                        if (time.time() - self.last_face_detection) > self.face_detection_interval:
                                            self.last_face_detection = time.time()
                                            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                                            filename = f"detected_faces/face_{timestamp}.jpg"
                                            os.makedirs(os.path.dirname(filename), exist_ok=True)
                                            cv2.imwrite(filename, frame)
                                        break
                            
                        except Exception as e:
                            print(f"Error processing face: {str(e)}")
                            continue
                    
                    # Convert dlib rectangles to list of (x, y, w, h) tuples
                    rects_list = [(r.left(), r.top(), r.width(), r.height()) for r in rects]
                    
                    # Emit the frame and face rectangles if there are receivers
                    if self.receivers(self.update_frame_signal) > 0:
                        self.update_frame_signal.emit(frame, rects_list, violation_detected)
                    
                except Exception as e:
                    print(f"Error in face detection loop: {str(e)}")
                    time.sleep(0.1)  # Prevent tight loop on error
                    continue
                    
        except Exception as e:
            print(f"Fatal error in face detector thread: {str(e)}")
        finally:
            if 'cap' in locals() and cap.isOpened():
                cap.release()
    
    def stop(self):
        self.running = False
        if self.isRunning():
            self.wait(1000)  # Wait up to 1 second for the thread to finish
            if self.isRunning():
                self.terminate()  # Force terminate if not finished


class ViolationTracker(QMainWindow):
    def __init__(self, user_id, username):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.setWindowTitle(f"VIOLATION TRACKER - Logged in as {username}")
        self.setGeometry(50, 50, 1600, 950)
        
        # Set up the main window with dark 3D theme
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 #0c0c17, stop:0.5 #1a1a2e, stop:1 #16213e);
            }
            QLabel {
                color: #e0e0e0;
                font-size: 14px;
                font-weight: 500;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLineEdit, QTextEdit, QComboBox {
                background: rgba(30, 30, 45, 0.8);
                color: #ffffff;
                border: 2px solid #3a3a4e;
                border-radius: 8px;
                padding: 12px 18px;
                font-size: 14px;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                min-height: 24px;
                selection-background-color: #4a4a6a;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border: 2px solid #6a11cb;
                box-shadow: 0 0 0 2px rgba(106, 17, 203, 0.3);
            }
            QFrame#mainFrame {
                background: rgba(30, 30, 45, 0.85);
                border-radius: 20px;
                border: 1px solid rgba(255, 255, 255, 0.05);
                box-shadow: 0 15px 35px rgba(0, 0, 0, 0.5);
            }
            QLabel#titleLabel {
                font-size: 32px;
                font-weight: 800;
                color: #ffffff;
                padding: 25px 0;
                text-shadow: 0 2px 10px rgba(0, 0, 0, 0.5);
                letter-spacing: 2px;
                font-family: 'Segoe UI', Arial, sans-serif;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6a11cb, stop:1 #2575fc);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6a11cb, stop:1 #2575fc);
                color: white;
                border: none;
                padding: 14px 28px;
                border-radius: 12px;
                font-weight: 600;
                font-size: 14px;
                text-transform: uppercase;
                letter-spacing: 1.5px;
                box-shadow: 0 4px 15px rgba(37, 117, 252, 0.3);
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7d2ae8, stop:1 #3a86ff);
                transform: translateY(-3px);
                box-shadow: 0 8px 25px rgba(37, 117, 252, 0.4);
            }
            QPushButton:pressed {
                transform: translateY(1px);
                box-shadow: 0 2px 10px rgba(37, 117, 252, 0.3);
            }
            QGroupBox {
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 12px;
                margin-top: 15px;
                padding: 15px;
                background: rgba(20, 20, 35, 0.6);
                color: #ffffff;
                font-weight: bold;
                font-size: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
                color: #a0a0c0;
            }
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(30, 30, 45, 0.8);
                width: 10px;
                margin: 0px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #6a11cb;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                image: url(dropdown_arrow.png);
                width: 12px;
                height: 12px;
            }
        """)

        # Initialize components
        self.db_manager = DatabaseManager()
        self.violations = []
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.camera_active = False
        
        # Initialize face detector
        self.face_detector = FaceDetector()
        self.face_detector.update_frame_signal.connect(self.update_frame)
        self.face_detector.violation_detected.connect(self.auto_log_violation)

        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Initialize the user interface"""
        # Create main widget with 3D perspective
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        # Add shadow effect to main widget
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 150))
        shadow.setOffset(0, 10)
        main_widget.setGraphicsEffect(shadow)
        
        # Main layout with 3D perspective
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(30)

        # Left panel - Camera with 3D effect
        left_panel = QFrame()
        left_panel.setFrameShape(QFrame.StyledPanel)
        left_panel.setObjectName("mainFrame")
        
        # Add 3D effect to left panel
        left_shadow = QGraphicsDropShadowEffect()
        left_shadow.setBlurRadius(30)
        left_shadow.setColor(QColor(0, 0, 0, 150))
        left_shadow.setOffset(5, 10)
        left_panel.setGraphicsEffect(left_shadow)
        
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(25, 25, 25, 25)
        left_layout.setSpacing(20)

        # Camera label
        self.camera_label = QLabel("Camera is off")
        self.camera_label.setMinimumSize(640, 480)
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setStyleSheet("""
            background: #f8f9fa;
            border: 2px dashed #e0e0e0;
            border-radius: 10px;
            font-size: 16px;
            color: #666;
        """)
        left_layout.addWidget(self.camera_label)

        # Camera controls
        controls_layout = QHBoxLayout()
        self.start_btn = QPushButton("Start Camera")
        self.start_btn.clicked.connect(self.toggle_camera)
        controls_layout.addWidget(self.start_btn)
        left_layout.addLayout(controls_layout)
        
        # Status label
        self.status_label = QLabel("Camera off")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            font-weight: bold;
            color: black;
            padding: 8px;
            border-radius: 5px;
            background: #f44336;
        """)
        left_layout.addWidget(self.status_label)

        # Create right panel for form and violations list
        right_panel = QFrame()
        right_panel.setFrameShape(QFrame.StyledPanel)
        right_panel.setObjectName("mainFrame")
        
        # Add 3D effect to right panel
        right_shadow = QGraphicsDropShadowEffect()
        right_shadow.setBlurRadius(30)
        right_shadow.setColor(QColor(0, 0, 0, 150))
        right_shadow.setOffset(5, 10)
        right_panel.setGraphicsEffect(right_shadow)
        
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(25, 25, 25, 25)
        right_layout.setSpacing(20)

        # Form
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Form title
        form_title = QLabel("Report Violation")
        form_title.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: 600;
                color: #e0e0e0;
                margin-bottom: 10px;
                padding-bottom: 8px;
                border-bottom: 2px solid #6a11cb;
            }
        """)
        form_layout.addWidget(form_title)

        # Student name
        name_label = QLabel("Student Name:")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter student name")
        form_layout.addWidget(name_label)
        form_layout.addWidget(self.name_input)

        # Violation type
        type_label = QLabel("Violation Type:")
        type_label.setStyleSheet("color: white;")
        self.type_combo = QComboBox()
        self.type_combo.setStyleSheet("""
            QComboBox {
                color: black;
                background-color: white;
                border: 1px solid #ccc;
                padding: 5px;
                border-radius: 4px;
            }
            QComboBox QAbstractItemView {
                color: white;
                background-color: white;
                selection-background-color: #4CAF50;
                selection-color: white;
            }
        """)
        self.type_combo.addItems(["Hair Violation", "Uniform Violation", "Tardiness", "Disrespect", "Other"])
        form_layout.addWidget(type_label)
        form_layout.addWidget(self.type_combo)


        # Description
        desc_label = QLabel("Description:")
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Enter violation details...")
        self.desc_input.setMaximumHeight(100)
        form_layout.addWidget(desc_label)
        form_layout.addWidget(self.desc_input)

        # Log violation button
        self.log_btn = QPushButton("Log Violation")
        self.log_btn.clicked.connect(self.log_violation)
        form_layout.addWidget(self.log_btn)
        form_layout.addStretch()
        
        # Add form to right layout
        right_layout.addLayout(form_layout)

        # Violations list with 3D card effect
        violations_header = QLabel("Recent Violations")
        violations_header.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: 600;
                color: #e0e0e0;
                margin: 20px 0 15px 0;
                padding-bottom: 8px;
                border-bottom: 2px solid #6a11cb;
            }
        """)
        right_layout.addWidget(violations_header)
        
        # Create a scroll area for violations
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: #f0f0f0;
                width: 10px;
                margin: 0px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #bdc3c7;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
        
        # Container widget for scroll area
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setContentsMargins(5, 5, 5, 5)
        scroll_layout.setSpacing(15)
        
        # Violation list as a scrollable area
        self.violation_list_layout = QVBoxLayout()
        scroll_layout.addLayout(self.violation_list_layout)
        scroll_layout.addStretch()
        scroll.setWidget(scroll_widget)
        right_layout.addWidget(scroll)
        scroll_layout.addStretch()
        scroll.setWidget(scroll_widget)
        right_layout.addWidget(scroll, 1)  # The '1' makes it stretchable

        # Add panels to main layout
        main_layout.addWidget(left_panel, 60)
        main_layout.addWidget(right_panel, 40)

        # Add user info label at the top
        user_info = QLabel(f"Logged in as: {self.username}")
        user_info.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-size: 14px;
                font-weight: bold;
                padding: 10px;
                background: rgba(106, 17, 203, 0.3);
                border-radius: 5px;
                margin: 5px;
            }
        """)
        
        # Add logout button
        logout_btn = QPushButton("Logout")
        logout_btn.setFixedWidth(100)
        logout_btn.clicked.connect(self.logout)
        
        # Create a horizontal layout for user info and logout button
        user_bar = QHBoxLayout()
        user_bar.addWidget(user_info)
        user_bar.addStretch()
        user_bar.addWidget(logout_btn)
        
        # Main content layout
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.addLayout(user_bar)
        
        # Add the main content to the central widget
        main_layout.addWidget(content_widget)
        self.setCentralWidget(main_widget)
        
        # Add shadow effect to main widget
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 150))
        shadow.setOffset(0, 10)
        main_widget.setGraphicsEffect(shadow)

    def auto_log_violation(self, student_name, violation_type):
        """Automatically log a violation when detected by face detection"""
        if self.db_manager.save_violation(student_name, violation_type, "Automatically detected by system", self.username):
            self.load_data()  # Refresh violations list
            # Show a brief notification
            self.status_label.setText(f"{violation_type} detected!")
            QTimer.singleShot(3000, lambda: self.status_label.setText("Camera on - Ready") if self.camera_active else None)

    def toggle_camera(self):
        """Toggle camera on/off"""
        if not self.camera_active:
            self.start_btn.setText("Stop Camera")
            self.camera_active = True
            
            # Start face detection in a separate thread
            if not self.face_detector.isRunning():
                self.face_detector.start()
                
            self.status_label.setText("Camera on - Ready")
            self.status_label.setStyleSheet(
                "font-weight: bold;"
                "color: black;"
                "padding: 8px;"
                "border-radius: 5px;"
                "background: #4CAF50;"
            )
        else:
            # Stop face detection thread
            if self.face_detector.isRunning():
                self.face_detector.stop()
                
            self.camera_active = False
            self.start_btn.setText("Start Camera")
            self.camera_label.clear()
            self.camera_label.setText("Camera is off")
            self.status_label.setText("Camera off")
            self.status_label.setStyleSheet(
                "font-weight: bold;"
                "color: white;"
                "padding: 8px;"
                "border-radius: 5px;"
                "background: #f44336;"
            )

    def update_frame(self, frame=None, face_rects=None, violation_detected=False):
        """Update the camera frame with face detection results"""
        if frame is None:
            return

        # Draw face rectangles
        if face_rects is not None:
            for (x, y, w, h) in face_rects:
                color = (0, 0, 255) if violation_detected else (0, 255, 0)
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                
                # Add text with background for better visibility
                label = "VIOLATION" if violation_detected else "FACE DETECTED"
                text_color = (255, 255, 255)  # White text
                bg_color = (0, 0, 255) if violation_detected else (0, 200, 0)  # Red or green background
                
                # Get text size
                (text_width, text_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
                
                # Draw background rectangle
                cv2.rectangle(frame, 
                            (x, y - 25), 
                            (x + text_width + 10, y), 
                            bg_color, -1)
                
                # Put text on the frame
                cv2.putText(frame, label, 
                          (x + 5, y - 5), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, text_color, 2)

        # Convert to QImage
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        q_img = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)

        # Display the image
        self.camera_label.setPixmap(QPixmap.fromImage(q_img).scaled(
            self.camera_label.width(),
            self.camera_label.height(),
            Qt.KeepAspectRatio
        ))

    def log_violation(self):
        """Log a violation to the database"""
        student_name = self.name_input.text().strip()
        violation_type = self.type_combo.currentText()
        description = self.desc_input.toPlainText().strip()

        if not student_name:
            QMessageBox.warning(self, "Error", "Please enter a student name.")
            return

        if not description:
            QMessageBox.warning(self, "Error", "Please enter a description.")
            return

        # Save to database
        if self.db_manager.save_violation(student_name, violation_type, description, self.username):
            # Clear form
            self.name_input.clear()
            self.desc_input.clear()

            # Refresh violations list
            self.load_data()

            QMessageBox.information(self, "Success",
                                 f"Violation logged successfully!\n\n"
                                 f"Student: {student_name}\n"
                                 f"Type: {violation_type}\n"
                                 f"Date/Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            QMessageBox.critical(self, "Error", "Failed to save violation to database.")

    def load_data(self):
        """Load recent violations from database"""
        violations = self.db_manager.get_violations(10)
        self.update_violation_list(violations)

    def update_violation_list(self, violations):
        """Update the violations list display"""
        # Clear existing items
        for i in reversed(range(self.violation_list_layout.count())):
            self.violation_list_layout.itemAt(i).widget().setParent(None)
        
        # Add violations to the list
        for violation in violations:
            # Create violation item widget
            item = QFrame()
            item.setStyleSheet("""
                QFrame {
                    background: rgba(40, 40, 60, 0.8);
                    border-radius: 8px;
                    padding: 15px;
                    margin-bottom: 10px;
                    border-left: 4px solid #6a11cb;
                }
                QLabel {
                    color: #e0e0e0;
                }
                QLabel#violationType {
                    color: #ff6b6b;
                    font-weight: bold;
                    font-size: 15px;
                }
                QLabel#studentName {
                    font-weight: bold;
                    font-size: 16px;
                    color: #ffffff;
                }
            """)
            
            layout = QVBoxLayout(item)
            
            # Student name and violation type
            header = QHBoxLayout()
            name_label = QLabel(violation.get('student_name', 'Unknown'))
            name_label.setObjectName("studentName")
            type_label = QLabel(violation.get('violation_type', 'Unknown'))
            type_label.setObjectName("violationType")
            
            header.addWidget(name_label)
            header.addStretch()
            header.addWidget(type_label)
            
            # Description
            desc_label = QLabel(violation.get('description', 'No description'))
            desc_label.setWordWrap(True)
            
            # Timestamp
            timestamp = violation.get('timestamp', '')
            if isinstance(timestamp, str):
                try:
                    # Try to parse the timestamp string
                    dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                    timestamp = dt.strftime('%b %d, %Y %I:%M %p')
                except:
                    pass
            
            time_label = QLabel(timestamp)
            time_label.setStyleSheet("color: #a0a0c0; font-size: 12px;")
            
            # Reported by
            reported_by = QLabel(f"Reported by: {violation.get('reported_by', 'System')}")
            reported_by.setStyleSheet("color: #a0a0c0; font-size: 12px;")
            
            # Add widgets to layout
            layout.addLayout(header)
            layout.addWidget(desc_label)
            
            footer = QHBoxLayout()
            footer.addWidget(time_label)
            footer.addStretch()
            footer.addWidget(reported_by)
            
            layout.addLayout(footer)
            
            # Add to the list
            self.violation_list_layout.addWidget(item)
    
    def logout(self):
        # Close the current window and show login window
        self.close()
        QApplication.instance().logout()

class MainApplication(QApplication):
    def __init__(self, argv):
        super().__init__(argv)
        self.auth_window = None
        self.main_window = None
        self.show_login()
    
    def show_login(self):
        if self.main_window:
            self.main_window.close()
            self.main_window = None
        
        self.auth_window = LoginWindow()
        self.auth_window.login_success.connect(self.on_login_success)
        try:
            screen = self.primaryScreen()
            if screen is not None:
                geo = screen.availableGeometry()
                x = geo.x() + max(0, (geo.width() - self.auth_window.width()) // 2)
                y = geo.y() + max(0, (geo.height() - self.auth_window.height()) // 2)
                self.auth_window.move(x, y)
        except Exception:
            pass
        self.auth_window.show()
        try:
            self.auth_window.showNormal()
            self.auth_window.raise_()
            self.auth_window.activateWindow()
        except Exception:
            pass
    
    def on_login_success(self, user_id, username):
        if self.auth_window:
            self.auth_window.close()
            self.auth_window = None
        
        self.main_window = ViolationTracker(user_id, username)
        try:
            screen = self.primaryScreen()
            if screen is not None:
                geo = screen.availableGeometry()
                x = geo.x() + max(0, (geo.width() - self.main_window.width()) // 2)
                y = geo.y() + max(0, (geo.height() - self.main_window.height()) // 2)
                self.main_window.move(x, y)
        except Exception:
            pass
        self.main_window.show()
        try:
            self.main_window.showNormal()
            self.main_window.raise_()
            self.main_window.activateWindow()
        except Exception:
            pass
    
    def logout(self):
        if self.main_window:
            self.main_window.close()
            self.main_window = None
        self.show_login()

def main():
    app = MainApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Set global font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Start the application event loop
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
