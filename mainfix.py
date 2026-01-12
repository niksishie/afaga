#!/usr/bin/env python3
"""
Student Violation Tracker Launcher
This script checks for required dependencies and installs them if needed,
then launches the main application with enhanced 3D design.
"""

import os
import sys
import subprocess
import importlib.util
from PyQt5.QtWidgets import QGraphicsDropShadowEffect

def check_and_install_dependencies():
    """Check and install required dependencies"""
    required_packages = [
        'PyQt5',
        'cv2',  # opencv-python
        'numpy',
        'PIL',  # Pillow
        'requests'
    ]

    missing_packages = []

    print("Checking dependencies...")
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'PIL':
                from PIL import Image
            elif package == 'PyQt5':
                from PyQt5.QtWidgets import QApplication
            elif package == 'numpy':
                import numpy
            elif package == 'requests':
                import requests
            print(f"[OK] {package} - installed")
        except ImportError:
            missing_packages.append(package)
            print(f"[MISSING] {package} - needs installation")

    if missing_packages:
        print(f"\nInstalling missing packages: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'
            ])

            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
            ])

            print("All dependencies installed successfully!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"Failed to install dependencies: {e}")
            print("Please install manually with: pip install -r requirements.txt")
            return False
    else:
        print("All dependencies are already installed!")
        return True

def create_sample_logo():
    """Create a sample logo if none exists"""
    logo_path = "logo.png"

    if not os.path.exists(logo_path):
        print("Creating sample logo...")

        try:
            from PIL import Image, ImageDraw, ImageFont

            # Create a 200x150 logo with gradient background
            img = Image.new('RGB', (200, 150), color='#3498db')
            draw = ImageDraw.Draw(img)

            # Add some text
            try:
                # Try to use a system font
                font = ImageFont.truetype("arial.ttf", 24)
            except:
                # Fallback to default font
                font = ImageFont.load_default()

            # Draw text
            draw.text((50, 60), "VIOLATION", font=font, fill='white')
            draw.text((70, 85), "TRACKER", font=font, fill='white')

            # Save the logo
            img.save(logo_path)
            print(f"Sample logo created: {logo_path}")

        except ImportError:
            print("Pillow not available, creating text-based logo")
            # Create a simple text file as placeholder
            with open(logo_path.replace('.png', '.txt'), 'w') as f:
                f.write("LOGO PLACEHOLDER\nPlease replace with your actual logo image")

def enhance_main_app():
    """Enhance the main application with logo support and better 3D design"""
    main_py_path = "main.py"

    if not os.path.exists(main_py_path):
        print("main.py not found!")
        return False

    print("Enhancing main application with 3D design...")

    # Read current content
    with open(main_py_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Add logo support to the ViolationTracker class
    logo_enhancement = '''
        # Enhanced 3D design elements
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0f2027, stop:1 #203a43);
            }
            QLabel {
                color: #2c3e50;
                font-size: 14px;
                font-weight: 500;
            }
            QLineEdit, QTextEdit, QComboBox {
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                padding: 10px 15px;
                background: white;
                font-size: 14px;
                transition: all 0.3s ease;
                min-height: 20px;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border: 2px solid #3498db;
                box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.2);
            }
            QFrame#mainFrame {
                background: rgba(255, 255, 255, 0.95);
                border-radius: 20px;
                border: 1px solid rgba(255, 255, 255, 0.2);
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
            }
            QLabel#titleLabel {
                font-size: 28px;
                font-weight: 800;
                color: #2c3e50;
                padding: 20px 0;
                text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
                letter-spacing: 1px;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3498db, stop:1 #2ecc71);
                color: white;
                border: none;
                padding: 12px 25px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
                text-transform: uppercase;
                letter-spacing: 1px;
                box-shadow: 0 4px 15px rgba(46, 204, 113, 0.3);
                transition: all 0.3s ease;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2980b9, stop:1 #27ae60);
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(46, 204, 113, 0.4);
            }
            QPushButton:pressed {
                transform: translateY(1px);
                box-shadow: 0 2px 10px rgba(46, 204, 113, 0.3);
            }
        """)'''

    # Find the __init__ method and enhance it
    init_start = content.find("def __init__(self):")
    if init_start != -1:
        # Find the end of the __init__ method
        next_method = content.find("\n    def ", init_start + 1)
        if next_method == -1:
            next_method = len(content)

        # Insert the enhancement before the init_ui call
        init_ui_call = content.find("        self.init_ui()", init_start, next_method)
        if init_ui_call != -1:
            content = (content[:init_ui_call] +
                      logo_enhancement +
                      content[init_ui_call:])

    # Add logo to the UI initialization
    logo_ui_code = '''
        # Add logo section at the top
        logo_container = QFrame()
        logo_container.setFrameShape(QFrame.StyledPanel)
        logo_container.setStyleSheet("""
            QFrame {
                background: transparent;
                border: none;
                padding: 10px;
                margin: 10px 0;
            }
        """)
        logo_container.setMaximumHeight(180)

        logo_layout = QHBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 0, 0, 0)

        # Logo display
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setMinimumSize(150, 120)
        self.logo_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #3498db, stop:1 #2ecc71);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 15px;
                padding: 20px;
                color: white;
                font-size: 16px;
                font-weight: bold;
                text-align: center;
            }
        """)

        # Try to load actual logo
        if os.path.exists("logo.png"):
            try:
                from PyQt5.QtGui import QPixmap
                pixmap = QPixmap("logo.png")
                scaled_pixmap = pixmap.scaled(130, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.logo_label.setPixmap(scaled_pixmap)
                self.logo_label.setStyleSheet("""
                    QLabel {
                        background: transparent;
                        border: 1px solid rgba(255, 255, 255, 0.2);
                        border-radius: 15px;
                        padding: 10px;
                    }
                """)
            except:
                self.logo_label.setText("STUDENT\\nVIOLATION\\nTRACKER")
        else:
            self.logo_label.setText("STUDENT\\nVIOLATION\\nTRACKER")

        logo_layout.addStretch()
        logo_layout.addWidget(self.logo_label)
        logo_layout.addStretch()

        # Insert logo at the top of right panel
        right_layout.insertWidget(0, logo_container)'''

    # Find the init_ui method and add logo code
    init_ui_start = content.find("    def init_ui(self):")
    if init_ui_start != -1:
        # Find where to insert in the right panel setup
        right_panel_start = content.find("        # Right panel - Form", init_ui_start)
        if right_panel_start != -1:
            # Find the right_layout creation
            right_layout_creation = content.find("        right_layout = QVBoxLayout(right_panel)", right_panel_start)
            if right_layout_creation != -1:
                # Find the end of the right_layout setup
                form_start = content.find("        # Form", right_layout_creation)
                if form_start != -1:
                    content = (content[:form_start] +
                              logo_ui_code +
                              content[form_start:])

    # Write the enhanced version back
    with open(main_py_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print("Main application enhanced with 3D design and logo support!")
    return True

def main():
    """Main launcher function"""
    print("Student Violation Tracker Launcher")
    print("=" * 50)

    # Change to the correct directory
    os.chdir("c:/Users/user/OneDrive/Desktop/afaga")

    # Check and install dependencies
    if not check_and_install_dependencies():
        print("Failed to install dependencies. Please install manually:")
        print("   pip install -r requirements.txt")
        return

    # Create sample logo
    create_sample_logo()

    # Enhance main application
    if not enhance_main_app():
        print("Failed to enhance main application")
        return

    print("\nSetup complete! Starting application...")
    print("Tips:")
    print("   - To add your own logo, replace logo.png in the project directory")
    print("   - The app will automatically detect and use your logo")
    print("   - Enjoy the enhanced 3D design!")
    print()

    # Import and run the main application
    try:
        # Import here to ensure dependencies are available
        from main import main as run_app
        run_app()

    except ImportError as e:
        print(f"Error importing main application: {e}")
        print("Please check that all dependencies are installed correctly.")
    except Exception as e:
        print(f"Error running application: {e}")

if __name__ == "__main__":
    main()
