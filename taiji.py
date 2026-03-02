# Import ctypes library for calling Windows API
import ctypes
# Import json library for JSON data processing
import json
# Import math library for mathematical calculations
import math
# Import os library for operating system related operations
import os
# Import platform library for getting system platform information
import platform
# Import psutil library for system monitoring
import psutil
# Import random library for random number generation
import random
# Import sqlite3 library for database operations
import sqlite3
# Import subprocess library for subprocess management
import subprocess
# Import sys library for system related operations
import sys
# Import time library for time processing
import time
# Import winreg library for Windows registry operations
import winreg

# Import core classes from PyQt5.QtCore
from PyQt5.QtCore import (QPoint, QPropertyAnimation, QEasingCurve, pyqtProperty, 
                         QSize, Qt, QTimer, QMimeData, QDate, QTime)
# Import GUI classes from PyQt5.QtGui
from PyQt5.QtGui import (QBrush, QColor, QIcon, QPainter, QPen, 
                         QPixmap, QPolygonF, QDrag)
# Import window widget classes from PyQt5.QtWidgets
from PyQt5.QtWidgets import (QAction, QApplication, QCalendarWidget, QCheckBox, QComboBox, 
                              QDialog, QFileDialog, QGroupBox, QHBoxLayout, QLabel, QLineEdit, 
                              QMenu, QMessageBox, QPushButton, QScrollArea, QSlider, QSpinBox, 
                              QSystemTrayIcon, QTabWidget, QTextEdit, QVBoxLayout, 
                              QWidget, QGridLayout, QMainWindow, QInputDialog, QDateEdit, QTimeEdit, QColorDialog)


# Define draggable label class, inheriting from QLabel
class DraggableLabel(QLabel):
    # Initialization method
    def __init__(self, parent=None):
        # Call parent class initialization method
        super().__init__(parent)
        # Save parent window reference
        self.parent_window = parent
    
    # Drag enter event handling
    def dragEnterEvent(self, event):
        # Check if drag data contains URLs
        if event.mimeData().hasUrls():
            # Accept drag operation
            event.acceptProposedAction()
        else:
            # Ignore drag operation
            event.ignore()
    
    # Drag move event handling
    def dragMoveEvent(self, event):
        # Check if drag data contains URLs
        if event.mimeData().hasUrls():
            # Accept drag operation
            event.acceptProposedAction()
        else:
            # Ignore drag operation
            event.ignore()
    
    # Drag drop event handling
    def dropEvent(self, event):
        # Check if drag data contains URLs
        if event.mimeData().hasUrls():
            # Get all URLs
            urls = event.mimeData().urls()
            # Iterate through each URL
            for url in urls:
                # Check if it's a local file
                if url.isLocalFile():
                    # Convert to local file path
                    file_path = url.toLocalFile()
                    # Call parent window's file processing method
                    self.parent_window.process_file_drop(file_path)
        # Accept drag operation
        event.acceptProposedAction()


# Define quick launch button class, inheriting from QPushButton
class QuickLaunchButton(QPushButton):
    # Initialization method
    def __init__(self, name, path, parent=None):
        # Call parent class initialization method
        super().__init__(parent)
        # Save application path
        self.app_path = path
        # Save parent widget reference
        self.parent_widget = parent
        # Set custom context menu policy
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        # Connect context menu request signal
        self.customContextMenuRequested.connect(self.show_context_menu)
        
        # Set display name
        display_name = name
        # If name exceeds 8 characters, truncate and add ellipsis
        if len(display_name) > 8:
            display_name = display_name[:8] + "..."
        
        # Set button text
        self.setText(display_name)
        self.full_name = name
        
        # Set button style
        self.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;  /* Background color: Green */
                color: white;               /* Text color: White */
                border: none;               /* No border */
                padding: 6px;              /* Padding */
                border-radius: 2px;         /* Border radius */
                font-weight: bold;          /* Bold font */
                font-size: 13px;            /* Font size */
                min-width: 59px;           /* Minimum width */
                max-width: 59px;           /* Maximum width */
                min-height: 35px;          /* Minimum height */
            }
            QPushButton:hover {
                background-color: #45a049;  /* Mouse hover background color */
            }
            QPushButton:pressed {
                background-color: #3d8b40;  /* Mouse pressed background color */
            }
        """)
    
    # Show context menu method
    def show_context_menu(self, position):
        # Create menu object
        menu = QMenu(self)
        
        # Create rename menu item
        rename_action = QAction("Rename", self)
        # Connect rename signal
        rename_action.triggered.connect(self.rename_app)
        # Add to menu
        menu.addAction(rename_action)
        
        # Create delete menu item
        delete_action = QAction("Delete", self)
        # Connect delete signal
        delete_action.triggered.connect(self.delete_app)
        # Add to menu
        menu.addAction(delete_action)
        
        # Show menu at specified position
        menu.exec_(self.mapToGlobal(position))
    
    # Rename application method
    def rename_app(self):
        # Pop up input dialog to get new name
        new_name, ok = QInputDialog.getText(self, "Rename", "Please enter new name:", text=self.full_name)
        # If user confirms input and name is not empty
        if ok and new_name:
            # Save full name
            self.full_name = new_name
            # Update display name
            display_name = new_name
            # If name exceeds 8 characters, truncate and add ellipsis
            if len(display_name) > 8:
                display_name = display_name[:8] + "..."
            # Update button text
            self.setText(display_name)
            # Iterate through quick launch apps list
            for app in self.parent_widget.quick_launch_apps:
                # Find corresponding app
                if app['path'] == self.app_path:
                    # Update app name
                    app['name'] = new_name
                    break
            # Save quick launch apps list
            self.parent_widget.save_quick_launch_apps()
    
    # Delete application method
    def delete_app(self):
        # Pop up confirmation dialog
        reply = QMessageBox.question(self, "Confirm Delete", 
                                    f"Are you sure you want to delete '{self.full_name}'?", 
                                    QMessageBox.Yes | QMessageBox.No)
        # If user confirms deletion
        if reply == QMessageBox.Yes:
            # Call parent widget's delete method
            self.parent_widget.remove_app(self)


# Define eye nurse window class, inheriting from QWidget
class EyeNurseWindow(QWidget):
    # Initialization method
    def __init__(self, image_path, break_minutes, parent=None, on_break_end=None):
        # Call parent class initialization method
        super().__init__(parent)
        # Set window flags: always on top, frameless, tool window
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        # Set window attribute: transparent background
        self.setAttribute(Qt.WA_TranslucentBackground)
        # Save break duration (minutes)
        self.break_minutes = break_minutes
        # Calculate remaining seconds
        self.remaining_seconds = break_minutes * 60
        # Save break end callback function
        self.on_break_end = on_break_end
        # Create timer
        self.timer = QTimer()
        # Connect timer timeout signal to update countdown method
        self.timer.timeout.connect(self.update_countdown)
        
        # Get screen size
        screen_size = QApplication.desktop().screenGeometry().size()
        
        # Create vertical layout
        layout = QVBoxLayout()
        # Set layout margins to 0
        layout.setContentsMargins(0, 0, 0, 0)
        # Set layout spacing to 0
        layout.setSpacing(0)
        
        # Create image label
        self.image_label = QLabel()
        # Check if image file exists
        if os.path.exists(image_path):
            # Load image
            pixmap = QPixmap(image_path)
            # Scale image to fit screen size
            self.image_label.setPixmap(pixmap.scaled(screen_size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        # Set image alignment to center
        self.image_label.setAlignment(Qt.AlignCenter)
        # Set image label position and size
        self.image_label.setGeometry(0, 0, screen_size.width(), screen_size.height())
        # Bring image label to bottom
        self.image_label.lower()
        
        # Create countdown label
        self.countdown_label = QLabel()
        # Set countdown label alignment to center
        self.countdown_label.setAlignment(Qt.AlignCenter)
        # Set countdown label style
        self.countdown_label.setStyleSheet("""
            QLabel {
                font-size: 40px;              /* Font size */
                font-weight: bold;              /* Bold font */
                color: #FF5722;               /* Text color: Orange-red */
                background-color: rgba(255, 255, 255, 0.9);  /* Background color: Semi-transparent white */
                border: 3px solid #FF5722;     /* Border: Orange-red */
                border-radius: 12px;            /* Border radius */
                padding: 20px 70px;            /* Padding */
            }
        """)
        # Set countdown text
        self.countdown_label.setText(f"{self.break_minutes}:00")
        # Bring countdown label to top
        self.countdown_label.raise_()
        
        # Create end break button
        self.end_button = QPushButton("End Break Early")
        self.end_button.setFixedSize(100, 35)
        self.end_button.setStyleSheet("""
            QPushButton {
                background-color: #808080;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #696969;
            }
            QPushButton:pressed {
                background-color: #505050;
            }
        """)
        self.end_button.clicked.connect(self.end_break)
        self.end_button.raise_()
        
        layout.addWidget(self.image_label)
        self.setLayout(layout)
        
        self.countdown_label.setParent(self)
        self.end_button.setParent(self)
        
    def start_countdown(self):
        self.remaining_seconds = self.break_minutes * 60
        self.timer.start(1000)
        self.show()
        self.showFullScreen()
        
        screen_size = QApplication.desktop().screenGeometry().size()
        self.image_label.setGeometry(0, 0, screen_size.width(), screen_size.height())
        
        self.countdown_label.adjustSize()
        countdown_width = max(self.countdown_label.width(), 280)
        countdown_height = self.countdown_label.height()
        self.countdown_label.setGeometry(
            (screen_size.width() - countdown_width) // 2,
            screen_size.height() // 4,
            countdown_width,
            countdown_height
        )
        self.countdown_label.raise_()
        
        self.end_button.setGeometry(
            (screen_size.width() - 100) // 2,
            screen_size.height() // 4 + countdown_height + 30,
            100,
            35
        )
        self.end_button.raise_()
    
    def update_countdown(self):
        self.remaining_seconds -= 1
        if self.remaining_seconds <= 0:
            self.timer.stop()
            self.close()
            if self.on_break_end:
                self.on_break_end()
            return
        
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        self.countdown_label.setText(f"{minutes:02d}:{seconds:02d}")
    
    def end_break(self):
        self.timer.stop()
        self.close()
        if self.on_break_end:
            self.on_break_end()
    
    def closeEvent(self, event):
        self.timer.stop()
        super().closeEvent(event)


class HourlyClockWindow(QWidget):
    def __init__(self, parent=None, text_color="#2196F3", font_size=48):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.text_color = text_color
        self.font_size = font_size
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.time_label = QLabel()
        self.time_label.setAlignment(Qt.AlignCenter)
        self.time_label.setStyleSheet(f"""
            QLabel {{
                font-family: 'Times New Roman';
                font-size: {self.font_size}px;
                font-weight: bold;
                color: {self.text_color};
                padding: 15px 30px;
            }}
        """)
        self.time_label.setText("00:00")
        layout.addWidget(self.time_label)
        
        self.setLayout(layout)
        
        self.drag_position = None
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_time)
        self.update_timer.start(1000)
    
    def set_text_color(self, color):
        self.text_color = color
        self.time_label.setStyleSheet(f"""
            QLabel {{
                font-family: 'Times New Roman';
                font-size: {self.font_size}px;
                font-weight: bold;
                color: {self.text_color};
                padding: 15px 30px;
            }}
        """)
    
    def set_font_size(self, size):
        self.font_size = size
        self.time_label.setStyleSheet(f"""
            QLabel {{
                font-family: 'Times New Roman';
                font-size: {self.font_size}px;
                font-weight: bold;
                color: {self.text_color};
                padding: 15px 30px;
            }}
        """)
    
    def update_time(self):
        current_time = time.localtime()
        hour = current_time.tm_hour
        minute = current_time.tm_min
        self.time_label.setText(f"{hour:02d}:{minute:02d}")
    
    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.close()
            event.accept()
        elif event.button() == Qt.LeftButton:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and self.drag_position is not None:
            self.move(event.globalPos() - self.drag_position)
            event.accept()
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = None
            event.accept()


class MessagePopupWindow(QWidget):
    def __init__(self, title, border_color, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumSize(210, 53)
        self.border_color = border_color
        self.resize_handle_size = 10
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.message_label = QLabel()
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setWordWrap(True)
        self.message_label.setStyleSheet(f"""
            QLabel {{
                background-color: white;
                color: {border_color};
                border: 1px solid {border_color};
                border-radius: 11px;
                padding: 5px;
                font-size: 12px;
                font-weight: bold;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
            }}
        """)
        
        layout.addWidget(self.message_label)
        self.setLayout(layout)
        
        self.drag_position = None
        self.resize_position = None
        self.resize_edge = None
    
    def update_message(self, message):
        self.message_label.setText(message)
    
    def get_resize_edge(self, pos):
        x = pos.x()
        y = pos.y()
        width = self.width()
        height = self.height()
        margin = self.resize_handle_size
        
        left = x <= margin
        right = x >= width - margin
        top = y <= margin
        bottom = y >= height - margin
        
        if top and left:
            return 'top_left'
        elif top and right:
            return 'top_right'
        elif bottom and left:
            return 'bottom_left'
        elif bottom and right:
            return 'bottom_right'
        elif top:
            return 'top'
        elif bottom:
            return 'bottom'
        elif left:
            return 'left'
        elif right:
            return 'right'
        else:
            return None
    
    def update_cursor(self, edge):
        if edge == 'top_left' or edge == 'bottom_right':
            self.setCursor(Qt.SizeFDiagCursor)
        elif edge == 'top_right' or edge == 'bottom_left':
            self.setCursor(Qt.SizeBDiagCursor)
        elif edge == 'top' or edge == 'bottom':
            self.setCursor(Qt.SizeVerCursor)
        elif edge == 'left' or edge == 'right':
            self.setCursor(Qt.SizeHorCursor)
        else:
            self.setCursor(Qt.ArrowCursor)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            edge = self.get_resize_edge(event.pos())
            if edge:
                self.resize_position = event.globalPos()
                self.resize_edge = edge
                self.resize_start_geometry = self.geometry()
            else:
                self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            if self.resize_position and self.resize_edge:
                self.handle_resize(event.globalPos())
            elif self.drag_position:
                self.move(event.globalPos() - self.drag_position)
            event.accept()
        else:
            edge = self.get_resize_edge(event.pos())
            self.update_cursor(edge)
    
    def handle_resize(self, global_pos):
        delta = global_pos - self.resize_position
        geometry = self.resize_start_geometry
        edge = self.resize_edge
        
        new_x = geometry.x()
        new_y = geometry.y()
        new_width = geometry.width()
        new_height = geometry.height()
        
        if 'left' in edge:
            new_x += delta.x()
            new_width -= delta.x()
        if 'right' in edge:
            new_width += delta.x()
        if 'top' in edge:
            new_y += delta.y()
            new_height -= delta.y()
        if 'bottom' in edge:
            new_height += delta.y()
        
        min_width = self.minimumWidth()
        min_height = self.minimumHeight()
        
        if new_width >= min_width and new_height >= min_height:
            self.setGeometry(new_x, new_y, new_width, new_height)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = None
            self.resize_position = None
            self.resize_edge = None
            event.accept()
    
    def leaveEvent(self, event):
        self.setCursor(Qt.ArrowCursor)
    
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        
        close_action = QAction("Close", self)
        close_action.triggered.connect(self.close)
        menu.addAction(close_action)
        
        menu.exec_(self.mapToGlobal(event.pos()))


class ViewNoteDetailDialog(QDialog):
    def __init__(self, parent, note_data, note_index):
        super().__init__(parent)
        self.parent = parent
        self.note_data = note_data
        self.note_index = note_index
        self.setWindowTitle("View Note Details")
        self.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint)
        self.setMinimumSize(500, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Display creation time
        time_label = QLabel(f"Creation Time: {note_data.get('created_time', '')}")
        time_label.setStyleSheet("color: #666; font-size: 13px; font-weight: bold;")
        layout.addWidget(time_label)
        
        # Content editing area
        layout.addWidget(QLabel("Note Content:"))
        
        self.content_edit = QTextEdit()
        self.content_edit.setPlainText(note_data.get('content', ''))
        self.content_edit.setStyleSheet("""
            QTextEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-size: 13px;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                background-color: white;
            }
        """)
        layout.addWidget(self.content_edit)
        
        # Button area
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        save_btn = QPushButton("Save Changes")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 20px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        save_btn.clicked.connect(self.save_changes)
        buttons_layout.addWidget(save_btn)
        
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #9E9E9E;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 20px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        close_btn.clicked.connect(self.accept)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def save_changes(self):
        new_content = self.content_edit.toPlainText()
        if self.note_index < len(self.parent.notes):
            self.parent.notes[self.note_index]['content'] = new_content
            self.parent.save_notes()
            
            log_time = time.strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{log_time}] Note: Modified quick note - {new_content[:20]}..."
            self.parent.notes_logs.append(log_entry)
            self.parent.update_notes_logs_display()
            
            self.parent.refresh_notes_list(None)
            self.parent.tray_icon.showMessage("Success", "Note updated", QSystemTrayIcon.Information, 2000)
            self.accept()


class NotesPopupWindow(QWidget):
    def __init__(self, parent_window):
        super().__init__(parent_window)
        self.parent_window = parent_window
        self.setWindowTitle("Quick Notes Popup")
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumSize(280, 210)
        self.resize_handle_size = 10
        
        self.drag_position = None
        self.resize_position = None
        self.resize_edge = None
        self.resize_start_geometry = None
        
        layout = QVBoxLayout()
        layout.setContentsMargins(7, 7, 7, 7)
        
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("Enter your thoughts here...")
        self.text_edit.setStyleSheet("""
            QTextEdit {
                background-color: white;
                color: #333;
                border: 1px solid #2196F3;
                border-radius: 7px;
                padding: 5px;
                font-size: 13px;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
            }
        """)
        self.text_edit.textChanged.connect(self.on_text_changed)
        layout.addWidget(self.text_edit)
        
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        save_btn.clicked.connect(self.save_current_note)
        buttons_layout.addWidget(save_btn)
        
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
        
        self.current_note_index = -1
    
    def get_resize_edge(self, pos):
        x = pos.x()
        y = pos.y()
        width = self.width()
        height = self.height()
        margin = self.resize_handle_size
        
        left = x <= margin
        right = x >= width - margin
        top = y <= margin
        bottom = y >= height - margin
        
        if top and left:
            return 'top_left'
        elif top and right:
            return 'top_right'
        elif bottom and left:
            return 'bottom_left'
        elif bottom and right:
            return 'bottom_right'
        elif top:
            return 'top'
        elif bottom:
            return 'bottom'
        elif left:
            return 'left'
        elif right:
            return 'right'
        else:
            return None
    
    def update_cursor(self, edge):
        if edge == 'top_left' or edge == 'bottom_right':
            self.setCursor(Qt.SizeFDiagCursor)
        elif edge == 'top_right' or edge == 'bottom_left':
            self.setCursor(Qt.SizeBDiagCursor)
        elif edge == 'top' or edge == 'bottom':
            self.setCursor(Qt.SizeVerCursor)
        elif edge == 'left' or edge == 'right':
            self.setCursor(Qt.SizeHorCursor)
        else:
            self.setCursor(Qt.ArrowCursor)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            edge = self.get_resize_edge(event.pos())
            if edge:
                self.resize_position = event.globalPos()
                self.resize_edge = edge
                self.resize_start_geometry = self.geometry()
            else:
                self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            if self.resize_position and self.resize_edge:
                self.handle_resize(event.globalPos())
            elif self.drag_position:
                self.move(event.globalPos() - self.drag_position)
            event.accept()
        else:
            edge = self.get_resize_edge(event.pos())
            self.update_cursor(edge)
    
    def handle_resize(self, global_pos):
        delta = global_pos - self.resize_position
        geometry = self.resize_start_geometry
        edge = self.resize_edge
        
        new_x = geometry.x()
        new_y = geometry.y()
        new_width = geometry.width()
        new_height = geometry.height()
        
        if 'left' in edge:
            new_x += delta.x()
            new_width -= delta.x()
        if 'right' in edge:
            new_width += delta.x()
        if 'top' in edge:
            new_y += delta.y()
            new_height -= delta.y()
        if 'bottom' in edge:
            new_height += delta.y()
        
        min_width = self.minimumWidth()
        min_height = self.minimumHeight()
        
        if new_width >= min_width and new_height >= min_height:
            self.setGeometry(new_x, new_y, new_width, new_height)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = None
            self.resize_position = None
            self.resize_edge = None
            event.accept()
    
    def leaveEvent(self, event):
        self.setCursor(Qt.ArrowCursor)
    
    def on_text_changed(self):
        pass
    
    def save_current_note(self):
        content = self.text_edit.toPlainText().strip()
        if content:
            new_note = {
                'content': content,
                'created_time': time.strftime("%Y-%m-%d %H:%M:%S")
            }
            self.parent_window.notes.append(new_note)
            self.parent_window.save_notes()
            self.parent_window.refresh_notes_list(None)
            self.text_edit.clear()
            self.parent_window.tray_icon.showMessage("Success", "Note saved", QSystemTrayIcon.Information, 2000)
        else:
            self.parent_window.tray_icon.showMessage("Tip", "Content cannot be empty", QSystemTrayIcon.Warning, 2000)
    
    def closeEvent(self, event):
        content = self.text_edit.toPlainText().strip()
        if content:
            reply = QMessageBox.question(
                self, "Save Prompt",
                "The current content has not been saved. Do you want to save it?",
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
            )
            if reply == QMessageBox.Yes:
                self.save_current_note()
                event.accept()
            elif reply == QMessageBox.No:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


class RemindersPopupWindow(QWidget):
    def __init__(self, parent_window):
        super().__init__(parent_window)
        self.parent_window = parent_window
        self.setWindowTitle("Timed Reminders Popup")
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumSize(280, 210)
        self.resize_handle_size = 10
        
        self.drag_position = None
        self.resize_position = None
        self.resize_edge = None
        self.resize_start_geometry = None
        
        layout = QVBoxLayout()
        layout.setContentsMargins(7, 7, 7, 7)
        
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #e0e0e0;
                border-radius: 2px;
                background-color: white;
            }
        """)
        
        self.container = QWidget()
        self.container_layout = QVBoxLayout()
        self.container_layout.setSpacing(2)
        self.container_layout.setContentsMargins(5, 5, 5, 5)
        self.container.setLayout(self.container_layout)
        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)
        
        buttons_layout = QHBoxLayout()
        
        back_btn = QPushButton("Back to Settings")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #9E9E9E;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 3px 7px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        back_btn.clicked.connect(self.go_to_settings)
        buttons_layout.addWidget(back_btn)
        
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #9E9E9E;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 3px 7px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        self.refresh_content()
    
    def get_resize_edge(self, pos):
        x = pos.x()
        y = pos.y()
        width = self.width()
        height = self.height()
        margin = self.resize_handle_size
        
        left = x <= margin
        right = x >= width - margin
        top = y <= margin
        bottom = y >= height - margin
        
        if top and left:
            return 'top_left'
        elif top and right:
            return 'top_right'
        elif bottom and left:
            return 'bottom_left'
        elif bottom and right:
            return 'bottom_right'
        elif top:
            return 'top'
        elif bottom:
            return 'bottom'
        elif left:
            return 'left'
        elif right:
            return 'right'
        else:
            return None
    
    def update_cursor(self, edge):
        if edge == 'top_left' or edge == 'bottom_right':
            self.setCursor(Qt.SizeFDiagCursor)
        elif edge == 'top_right' or edge == 'bottom_left':
            self.setCursor(Qt.SizeBDiagCursor)
        elif edge == 'top' or edge == 'bottom':
            self.setCursor(Qt.SizeVerCursor)
        elif edge == 'left' or edge == 'right':
            self.setCursor(Qt.SizeHorCursor)
        else:
            self.setCursor(Qt.ArrowCursor)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            edge = self.get_resize_edge(event.pos())
            if edge:
                self.resize_position = event.globalPos()
                self.resize_edge = edge
                self.resize_start_geometry = self.geometry()
            else:
                self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            if self.resize_position and self.resize_edge:
                self.handle_resize(event.globalPos())
            elif self.drag_position:
                self.move(event.globalPos() - self.drag_position)
            event.accept()
        else:
            edge = self.get_resize_edge(event.pos())
            self.update_cursor(edge)
    
    def handle_resize(self, global_pos):
        delta = global_pos - self.resize_position
        geometry = self.resize_start_geometry
        edge = self.resize_edge
        
        new_x = geometry.x()
        new_y = geometry.y()
        new_width = geometry.width()
        new_height = geometry.height()
        
        if 'left' in edge:
            new_x += delta.x()
            new_width -= delta.x()
        if 'right' in edge:
            new_width += delta.x()
        if 'top' in edge:
            new_y += delta.y()
            new_height -= delta.y()
        if 'bottom' in edge:
            new_height += delta.y()
        
        min_width = self.minimumWidth()
        min_height = self.minimumHeight()
        
        if new_width >= min_width and new_height >= min_height:
            self.setGeometry(new_x, new_y, new_width, new_height)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = None
            self.resize_position = None
            self.resize_edge = None
            event.accept()
    
    def leaveEvent(self, event):
        self.setCursor(Qt.ArrowCursor)
    
    def go_to_settings(self):
        self.close()
        self.parent_window.show_tab(1)
    
    def refresh_content(self):
        for i in reversed(range(self.container_layout.count())):
            widget = self.container_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        if not self.parent_window.reminders:
            no_data_label = QLabel("No timed reminders")
            no_data_label.setStyleSheet("color: #999; font-size: 13px; padding: 14px;")
            no_data_label.setAlignment(Qt.AlignCenter)
            self.container_layout.addWidget(no_data_label)
        else:
            for i, reminder in enumerate(self.parent_window.reminders):
                reminder_widget = QWidget()
                reminder_layout = QVBoxLayout()
                
                content_label = QLabel(f"Reminder Content: {reminder.get('content', '')}")
                content_label.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
                reminder_layout.addWidget(content_label)
                
                interval_label = QLabel(f"Reminder Interval: {reminder.get('interval_minutes', 60)} minutes")
                interval_label.setStyleSheet("color: #666; font-size: 12px;")
                reminder_layout.addWidget(interval_label)
                
                separator = QLabel()
                separator.setStyleSheet("border-bottom: 1px solid #e0e0e0;")
                separator.setFixedHeight(1)
                reminder_layout.addWidget(separator)
                
                reminder_widget.setLayout(reminder_layout)
                self.container_layout.addWidget(reminder_widget)
    
    def showEvent(self, event):
        super().showEvent(event)
        self.refresh_content()


class TodoPopupWindow(QWidget):
    def __init__(self, parent_window):
        super().__init__(parent_window)
        self.parent_window = parent_window
        self.setWindowTitle("Todo List Popup")
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumSize(280, 210)
        self.resize_handle_size = 10
        
        self.drag_position = None
        self.resize_position = None
        self.resize_edge = None
        self.resize_start_geometry = None
        
        layout = QVBoxLayout()
        layout.setContentsMargins(7, 7, 7, 7)
        
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #e0e0e0;
                border-radius: 2px;
                background-color: white;
            }
        """)
        
        self.container = QWidget()
        self.container_layout = QVBoxLayout()
        self.container_layout.setSpacing(1)
        self.container_layout.setContentsMargins(5, 5, 5, 5)
        self.container.setLayout(self.container_layout)
        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)
        
        buttons_layout = QHBoxLayout()
        
        back_btn = QPushButton("Back to Settings")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #9E9E9E;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 3px 7px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        back_btn.clicked.connect(self.go_to_settings)
        buttons_layout.addWidget(back_btn)
        
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #9E9E9E;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 3px 7px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        self.refresh_content()
    
    def get_resize_edge(self, pos):
        x = pos.x()
        y = pos.y()
        width = self.width()
        height = self.height()
        margin = self.resize_handle_size
        
        left = x <= margin
        right = x >= width - margin
        top = y <= margin
        bottom = y >= height - margin
        
        if top and left:
            return 'top_left'
        elif top and right:
            return 'top_right'
        elif bottom and left:
            return 'bottom_left'
        elif bottom and right:
            return 'bottom_right'
        elif top:
            return 'top'
        elif bottom:
            return 'bottom'
        elif left:
            return 'left'
        elif right:
            return 'right'
        else:
            return None
    
    def update_cursor(self, edge):
        if edge == 'top_left' or edge == 'bottom_right':
            self.setCursor(Qt.SizeFDiagCursor)
        elif edge == 'top_right' or edge == 'bottom_left':
            self.setCursor(Qt.SizeBDiagCursor)
        elif edge == 'top' or edge == 'bottom':
            self.setCursor(Qt.SizeVerCursor)
        elif edge == 'left' or edge == 'right':
            self.setCursor(Qt.SizeHorCursor)
        else:
            self.setCursor(Qt.ArrowCursor)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            edge = self.get_resize_edge(event.pos())
            if edge:
                self.resize_position = event.globalPos()
                self.resize_edge = edge
                self.resize_start_geometry = self.geometry()
            else:
                self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            if self.resize_position and self.resize_edge:
                self.handle_resize(event.globalPos())
            elif self.drag_position:
                self.move(event.globalPos() - self.drag_position)
            event.accept()
        else:
            edge = self.get_resize_edge(event.pos())
            self.update_cursor(edge)
    
    def handle_resize(self, global_pos):
        delta = global_pos - self.resize_position
        geometry = self.resize_start_geometry
        edge = self.resize_edge
        
        new_x = geometry.x()
        new_y = geometry.y()
        new_width = geometry.width()
        new_height = geometry.height()
        
        if 'left' in edge:
            new_x += delta.x()
            new_width -= delta.x()
        if 'right' in edge:
            new_width += delta.x()
        if 'top' in edge:
            new_y += delta.y()
            new_height -= delta.y()
        if 'bottom' in edge:
            new_height += delta.y()
        
        min_width = self.minimumWidth()
        min_height = self.minimumHeight()
        
        if new_width >= min_width and new_height >= min_height:
            self.setGeometry(new_x, new_y, new_width, new_height)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = None
            self.resize_position = None
            self.resize_edge = None
            event.accept()
    
    def leaveEvent(self, event):
        self.setCursor(Qt.ArrowCursor)
    
    def go_to_settings(self):
        self.close()
        self.parent_window.show_tab(2)
    
    def refresh_content(self):
        for i in reversed(range(self.container_layout.count())):
            widget = self.container_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        has_items = False
        for i in range(10):
            item = self.parent_window.todo_items[i]
            item_text = item.get('text', '')
            if item_text.strip():
                has_items = True
                item_widget = QWidget()
                item_layout = QHBoxLayout()
                
                checkbox = QCheckBox()
                checkbox.setChecked(self.parent_window.todo_checkboxes[i].isChecked())
                checkbox.setEnabled(False)
                checkbox.setStyleSheet("""
                    QCheckBox {
                        color: #333;
                        font-size: 13px;
                    }
                    QCheckBox::indicator {
                        width: 14px;
                        height: 20px;
                        border-radius: 2px;
                        border: 1px solid #4CAF50;
                        background-color: white;
                    }
                    QCheckBox::indicator:checked {
                        background-color: #4CAF50;
                        border-color: #4CAF50;
                    }
                """)
                item_layout.addWidget(checkbox)
                
                text_label = QLabel(item_text)
                text_label.setStyleSheet("color: #333; font-size: 13px;")
                item_layout.addWidget(text_label)
                
                item_layout.addStretch()
                
                separator = QLabel()
                separator.setStyleSheet("border-bottom: 1px solid #e0e0e0;")
                separator.setFixedHeight(1)
                
                item_widget.setLayout(item_layout)
                self.container_layout.addWidget(item_widget)
                self.container_layout.addWidget(separator)
        
        if not has_items:
            no_data_label = QLabel("No todo items")
            no_data_label.setStyleSheet("color: #999; font-size: 13px; padding: 14px;")
            no_data_label.setAlignment(Qt.AlignCenter)
            self.container_layout.addWidget(no_data_label)
    
    def showEvent(self, event):
        super().showEvent(event)
        self.refresh_content()


# Define Tai Chi Desktop Assistant main window class, inheriting from QMainWindow
class TaijiDesktopPet(QMainWindow):
    # Define effect types dictionary
    EFFECT_TYPES = {
        "Golden Aura": "gold",
        "Colorful Ripple": "colorful",
        "Starlight Sparkle": "star",
        "Particle Explosion": "particle",
        "Fire Jet": "fire",
        "Frost Diffusion": "frost",
        "Lightning Flash": "lightning",
        "Heart Bloom": "heart"
    }
    
    # Define default performance parameters
    DEFAULT_PERFORMANCE_PARAMS = {
        'base_fps': 60,
        'energy_save_fps': 30,
        'cpu_threshold': 70,
        'sleep_timeout': 300
    }
    
    # Define default recycle bin parameters
    DEFAULT_RECYCLE_PARAMS = {
        'auto_clean_enabled': False,
        'clean_interval': 5
    }
    
    # Define default power parameters
    DEFAULT_POWER_PARAMS = {
        'display_off_enabled': False,
        'display_off_minutes': 5,
        'sleep_enabled': False,
        'sleep_minutes': 10,
        'prevent_sleep': False,
        'shutdown_enabled': False,
        'shutdown_minutes': 10
    }
    
    # Define default health parameters
    DEFAULT_HEALTH_PARAMS = {
        'hourly_enabled': False,
        'hourly_sound': True,
        'hourly_clock_enabled': True,
        'hourly_clock_color': '#2196F3',
        'hourly_clock_size': 48,
        'eyenurse_enabled': True,
        'eyenurse_interval': 25,
        'eyenurse_break_minutes': 3
    }
    
    # Define default pomodoro parameters
    DEFAULT_POMODORO_PARAMS = {
        'work_minutes': 25,
        'break_minutes': 5,
        'long_break_minutes': 15,
        'sessions_before_long_break': 4
    }
    
    # Define default configuration
    DEFAULT_CONFIG = {
        'reminders': [],
        'settings': {
            'opacity': 0.8,
            'size': 151,
            'rotation_speed': 0.5,
            'animation_enabled': True,
            'effect_type': 'gold',
            'performance_mode': 'normal',
            'base_fps': 60,
            'energy_save_fps': 30,
            'cpu_threshold': 70,
            'sleep_timeout': 300,
            'panel_hover_effect': True,
            'panel_hover_delay': 2500,
            'always_on_top': True,
            'auto_clean_memory': True,
            'memory_clean_interval': 30
        },
        'health_params': {
            'hourly_enabled': True,
            'hourly_sound': True,
            'hourly_clock_enabled': True,
            'hourly_clock_color': '#2196F3',
            'hourly_clock_size': 48,
            'eyenurse_enabled': True,
            'eyenurse_interval': 25,
            'eyenurse_break_minutes': 3
        },
        'countdown_events': [],
        'autostart_enabled': True,
        'ai_companion_enabled': True,
        'ai_play_mode': 'sequential'
    }
    
    # Static method: Log error
    @staticmethod
    def log_error(message, error=None):
        # Construct error message
        error_msg = f"{message}"
        # If there is an error object, append error information
        if error:
            error_msg += f": {error}"
        # Print error message
        print(error_msg)
        # Return error message
        return error_msg
    
    # Method to open file in editor
    def open_file_in_editor(self, file_path):
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                # If not exists, create empty file
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("")
            
            # Open file according to operating system
            if platform.system() == 'Windows':
                # Windows system: use os.startfile
                os.startfile(file_path)
            else:
                # Other systems: use subprocess
                import subprocess
                subprocess.Popen(['xdg-open', file_path])
        except Exception as e:
            # Log error
            self.log_error("Failed to open file", e)
            # Show error message
            self.tray_icon.showMessage("Error", f"Cannot open file: {e}", QSystemTrayIcon.Warning, 5000)
    
    def __init__(self):
        super().__init__()
        
        if getattr(sys, 'frozen', False):
            application_path = os.path.dirname(sys.executable)
        else:
            application_path = os.path.dirname(os.path.abspath(__file__))
        
        self.data_dir = os.path.join(application_path, "data")
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        
        self.drag_position = None
        self.opacity = 0.8
        self.rotation_angle = 0
        self.click_effect_active = False
        self.click_effect_timer = QTimer()
        self.click_effect_timer.timeout.connect(self.hide_click_effect)
        
        self.effect_types = {
            "Golden Aura": "gold",
            "Colorful Ripple": "colorful",
            "Starlight Sparkle": "star",
            "Particle Explosion": "particle",
            "Fire Jet": "fire",
            "Frost Diffusion": "frost",
            "Lightning Flash": "lightning",
            "Heart Bloom": "heart"
        }        
        self.current_effect = 'gold'
        self.effects_enabled = True
        self.panel_hover_effect = True
        self.panel_hover_delay = 2500
        
        self.panel_hover_timer = QTimer()
        self.panel_hover_timer.setSingleShot(True)
        self.panel_hover_timer.timeout.connect(self.show_panel_on_hover)
        
        self.animation_params = {
            'rotation_speed': 0.5
        }
        
        self.performance_params = self.DEFAULT_PERFORMANCE_PARAMS.copy()
        
        self.last_focus_lost_time = None
        self.is_sleeping = False
        self.current_fps = self.performance_params['base_fps']
        self.start_time = time.time()
        self.taiji_size = 151
        
        screen = QApplication.desktop().screenGeometry()
        self.screen_dpi = QApplication.desktop().logicalDpiX()
        
        self.network_stats = None
        self.last_network_time = None
        self.hourly_network_stats = None
        self.hourly_start_time = None
        self.last_network_status = None
        
        self.recycle_params = self.DEFAULT_RECYCLE_PARAMS.copy()
        self.last_clean_time = None
        self.recycle_timer = QTimer()
        self.recycle_timer.timeout.connect(self.check_auto_clean)
        
        self.power_params = self.DEFAULT_POWER_PARAMS.copy()
        self.display_off_timer = QTimer()
        self.display_off_timer.timeout.connect(self.turn_off_display)
        self.sleep_timer = QTimer()
        self.sleep_timer.timeout.connect(self.sleep_computer)
        self.shutdown_timer = QTimer()
        self.shutdown_timer.timeout.connect(self.execute_shutdown)
        self.prevent_sleep_timer = QTimer()
        self.prevent_sleep_timer.timeout.connect(self.maintain_prevent_sleep)
        
        self.todo_items = [""] * 10
        self.todo_checkboxes = []
        self.todo_lineedits = []
        self.week_buttons = []
        self.week_dates = []
        self.current_week_start = None
        
        self.reminders = []
        self.reminder_timers = []
        self.reminder_logs = []
        self.reminder_display_timer = QTimer()
        self.reminder_display_timer.timeout.connect(self.hide_reminder_display)
        
        self.health_params = self.DEFAULT_HEALTH_PARAMS.copy()
        
        self.hourly_timer = QTimer()
        self.hourly_timer.timeout.connect(self.check_hourly_chime)
        self.hourly_timer.start(1000)
        self.last_hourly_chime = None
        
        self.eyenurse_timer = QTimer()
        self.eyenurse_timer.timeout.connect(self.trigger_eyenurse_break)
        self.eyenurse_window = None
        
        self.pomodoro_params = self.DEFAULT_POMODORO_PARAMS.copy()
        self.pomodoro_timer = QTimer()
        
        # Auto-save records related
        self.autosave_params = {
            'frequency': 0,  # 0: No auto-save, 1: Daily, 2: Weekly, 3: Monthly
            'time': '23:00'  # Save time
        }
        self.autosave_timer = QTimer()
        self.autosave_timer.timeout.connect(self.check_autosave)
        self.autosave_timer.start(60000)  # Check every minute
        

        self.pomodoro_timer.timeout.connect(self.update_pomodoro_timer)
        self.pomodoro_state = 'idle'
        self.pomodoro_remaining = 0
        self.pomodoro_total = 0
        self.pomodoro_completed_sessions = 0
        self.pomodoro_start_time = None
        
        self.countdown_events = []
        self.countdown_widgets = []
        self.habits = []
        self.habit_widgets = []
        
        self.ai_companion_messages = []
        self.ai_companion_interval = 5000
        self.ai_companion_enabled = True
        self.ai_play_mode = 'sequential'
        self.ai_message_index = 0
        self.xiaohua_message_index = 0
        self.xuexi_message_index = 0
        
        self.autostart_enabled = True
        
        self.always_on_top = True
        
        self.auto_clean_memory = True
        self.memory_clean_interval = 30
        self.memory_clean_timer = QTimer()
        self.memory_clean_timer.timeout.connect(self.clean_program_memory)
        self.last_memory_clean_time = None
        
        self.ai_message_enabled = False
        self.ai_message_timer = QTimer()
        self.ai_message_timer.timeout.connect(self.refresh_ai_message)
        
        self.xiaohua_message_enabled = False
        self.xiaohua_message_timer = QTimer()
        self.xiaohua_message_timer.timeout.connect(self.refresh_xiaohua_message)
        
        self.xuexi_message_enabled = False
        self.xuexi_message_timer = QTimer()
        self.xuexi_message_timer.timeout.connect(self.refresh_xuexi_message)
        
        self.ai_popup_window = None
        self.xiaohua_popup_window = None
        self.xuexi_popup_window = None
        self.hourly_clock_window = None
        
        self.quick_launch_apps = []
        self.quick_launch_buttons = []
        
        self.notes = []
        self.notes_popup_window = None
        self.notes_logs = []
        self.reminders_popup_window = None
        self.todo_popup_window = None
        
        self.init_todo_database()
        self.load_reminders()
        self.load_notes()
        
        self.load_taiji_image()
        self.init_ui()
        
        if getattr(sys, 'frozen', False):
            application_path = os.path.dirname(sys.executable)
        else:
            application_path = os.path.dirname(os.path.abspath(__file__))
        
        # Priority use ico file as window icon
        icon_path = os.path.join(application_path, "taiji.ico")
        if not os.path.exists(icon_path):
            # If ico file does not exist, use png file
            icon_path = os.path.join(application_path, "taiji.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        self.load_settings_from_config()
        self.init_tray()
        self.init_animation()
    
    def load_reminders(self):
        self.db_cursor.execute('SELECT id, content, interval_minutes, enabled FROM reminders ORDER BY id')
        results = self.db_cursor.fetchall()
        
        self.reminders = []
        for result in results:
            reminder = {
                'content': result[1],
                'interval_minutes': result[2],
                'enabled': bool(result[3])
            }
            self.reminders.append(reminder)
        
        for i, reminder in enumerate(self.reminders):
            if reminder.get('enabled'):
                self.start_reminder_timer(i)
    
    def load_notes(self):
        config_file = os.path.join(self.data_dir, "notes.json")
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    self.notes = json.load(f)
            except Exception as e:
                print(f"Failed to load quick notes: {e}")
                self.notes = []
        else:
            self.notes = []
        
        logs_file = os.path.join(self.data_dir, "notes_logs.json")
        if os.path.exists(logs_file):
            try:
                with open(logs_file, 'r', encoding='utf-8') as f:
                    self.notes_logs = json.load(f)
            except Exception as e:
                print(f"Failed to load quick notes log: {e}")
                self.notes_logs = []
        else:
            self.notes_logs = []
        
        self.add_old_notes_to_logs()
    
    def add_old_notes_to_logs(self):
        today = time.strftime("%Y-%m-%d")
        for note in self.notes:
            note_date = note.get('created_time', '').split(' ')[0]
            if note_date != today:
                log_entry = f"[{note.get('created_time', '')}] Record: {note.get('content', '')[:30]}..."
                if log_entry not in self.notes_logs:
                    self.notes_logs.append(log_entry)
        
        if hasattr(self, 'notes_logs_text'):
            self.update_notes_logs_display()
        self.save_notes()
    
    def save_notes(self):
        config_file = os.path.join(self.data_dir, "notes.json")
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(self.notes, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Failed to save quick notes: {e}")
        
        logs_file = os.path.join(self.data_dir, "notes_logs.json")
        try:
            with open(logs_file, 'w', encoding='utf-8') as f:
                json.dump(self.notes_logs, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Failed to save quick notes log: {e}")
    
    def save_reminders(self):
        self.db_cursor.execute('DELETE FROM reminders')
        for reminder in self.reminders:
            self.db_cursor.execute('''
                INSERT INTO reminders (content, interval_minutes, enabled) VALUES (?, ?, ?)
            ''', (reminder['content'], reminder['interval_minutes'], int(reminder['enabled'])))
        self.db_conn.commit()
    
    def load_config(self):
        config_file = os.path.join(self.data_dir, "config.json")
        default_config = self.DEFAULT_CONFIG.copy()
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    default_config.update(loaded_config)
            except Exception as e:
                self.log_error("Failed to read config file", e)
        
        return default_config
    
    def save_config(self, config):
        config_file = os.path.join(self.data_dir, "config.json")
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.log_error("Failed to save config file", e)
    
    def load_settings_from_config(self):
        config = self.load_config()
        settings = config.get('settings', {})
        
        if 'opacity' in settings:
            self.opacity = settings['opacity']
        
        if 'size' in settings:
            self.taiji_size = settings['size']
        
        if 'rotation_speed' in settings:
            self.animation_params['rotation_speed'] = settings['rotation_speed']
        
        if 'effect_type' in settings:
            self.current_effect = settings['effect_type']
        
        if 'performance_mode' in settings:
            mode = settings['performance_mode']
            if mode == 'energy_save':
                self.current_fps = self.performance_params['energy_save_fps']
            else:
                self.current_fps = self.performance_params['base_fps']
        
        if 'autostart_enabled' in settings:
            self.autostart_enabled = settings['autostart_enabled']
        
        if 'panel_hover_effect' in settings:
            self.panel_hover_effect = settings['panel_hover_effect']
            if hasattr(self, 'panel_hover_effect_checkbox'):
                self.panel_hover_effect_checkbox.setChecked(self.panel_hover_effect)
        
        if 'panel_hover_delay' in settings:
            self.panel_hover_delay = settings['panel_hover_delay']
            if hasattr(self, 'delay_slider'):
                self.delay_slider.setValue(self.panel_hover_delay)
            if hasattr(self, 'delay_value_label'):
                self.delay_value_label.setText(f"{self.panel_hover_delay/1000:.1f}秒")
        
        if 'always_on_top' in settings:
            self.always_on_top = settings['always_on_top']
            if hasattr(self, 'topmost_checkbox'):
                self.topmost_checkbox.setChecked(self.always_on_top)
            if self.always_on_top:
                self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
            else:
                self.setWindowFlags(self.windowFlags() & ~Qt.WindowStaysOnTopHint)
            self.show()
        
        if 'auto_clean_memory' in settings:
            self.auto_clean_memory = settings['auto_clean_memory'] if settings['auto_clean_memory'] is not None else True
        else:
            self.auto_clean_memory = True
        if hasattr(self, 'auto_clean_memory_checkbox'):
            self.auto_clean_memory_checkbox.setChecked(self.auto_clean_memory)
            if self.auto_clean_memory:
                if self.last_memory_clean_time is None:
                    self.last_memory_clean_time = time.time()
                if not self.memory_clean_timer.isActive():
                    self.memory_clean_timer.start(self.memory_clean_interval * 60 * 1000)
            else:
                if self.memory_clean_timer.isActive():
                    self.memory_clean_timer.stop()
        
        if 'memory_clean_interval' in settings:
            self.memory_clean_interval = settings['memory_clean_interval']
            if hasattr(self, 'memory_interval_spinbox'):
                self.memory_interval_spinbox.setValue(self.memory_clean_interval)
        
        # Load auto-save settings
        if 'autosave_frequency' in settings:
            self.autosave_params['frequency'] = settings['autosave_frequency']
            if hasattr(self, 'autosave_frequency_combo'):
                self.autosave_frequency_combo.setCurrentIndex(self.autosave_params['frequency'])
        
        if 'autosave_time' in settings:
            self.autosave_params['time'] = settings['autosave_time']
            if hasattr(self, 'autosave_time_edit'):
                time_parts = self.autosave_params['time'].split(':')
                if len(time_parts) == 2:
                    try:
                        hour = int(time_parts[0])
                        minute = int(time_parts[1])
                        self.autosave_time_edit.setTime(QTime(hour, minute))
                    except:
                        pass
        

        
        health_params = config.get('health_params', {})
        if health_params:
            self.health_params.update(health_params)
            if self.health_params.get('hourly_clock_enabled', False):
                if self.hourly_clock_window is None:
                    self.hourly_clock_window = HourlyClockWindow(self, self.health_params.get('hourly_clock_color', '#2196F3'), self.health_params.get('hourly_clock_size', 48))
                    # Set clock position near the top-right corner of the display
                    screen = QApplication.desktop().screenGeometry()
                    clock_width = 200
                    clock_height = 100
                    offset_cm = 50  # Offset to make clock closer to top-right corner
                    self.hourly_clock_window.setGeometry(screen.width() - clock_width - offset_cm, 
                                                         offset_cm, 
                                                         clock_width, clock_height)
                    self.hourly_clock_window.show()
            if self.health_params.get('eyenurse_enabled', False):
                self.eyenurse_timer.start(self.health_params['eyenurse_interval'] * 60 * 1000)
        
        pomodoro_params = config.get('pomodoro_params', {})
        if pomodoro_params:
            self.pomodoro_params.update(pomodoro_params)
        
        self.load_ai_companion_settings()
        
        countdown_events = config.get('countdown_events', [])
        if countdown_events:
            self.countdown_events = countdown_events
            for event in self.countdown_events:
                self.create_countdown_widget(event)
            self.update_countdown_display()
        
        habits = config.get('habits', [])
        if habits:
            self.habits = habits
            for habit in self.habits:
                self.create_habit_widget(habit)
    
    def save_settings_to_config(self):
        config = self.load_config()
        config['settings'] = {
            'opacity': self.opacity,
            'size': self.taiji_size,
            'rotation_speed': self.animation_params['rotation_speed'],
            'effect_type': self.current_effect,
            'performance_mode': 'energy_save' if self.current_fps == self.performance_params['energy_save_fps'] else 'normal',
            'base_fps': self.performance_params['base_fps'],
            'energy_save_fps': self.performance_params['energy_save_fps'],
            'cpu_threshold': self.performance_params['cpu_threshold'],
            'sleep_timeout': self.performance_params['sleep_timeout'],
            'autostart_enabled': self.autostart_enabled,
            'panel_hover_effect': self.panel_hover_effect,
            'panel_hover_delay': self.panel_hover_delay,
            'always_on_top': self.always_on_top,
            'auto_clean_memory': self.auto_clean_memory,
            'memory_clean_interval': self.memory_clean_interval,
            'autosave_frequency': self.autosave_params['frequency'],
            'autosave_time': self.autosave_params['time']
        }
        self.save_config(config)
    
    def start_reminder_timer(self, index):
        if index >= len(self.reminders):
            return
        
        reminder = self.reminders[index]
        if not reminder['enabled']:
            return
        
        timer = QTimer()
        timer.timeout.connect(lambda: self.show_reminder(index))
        timer.start(reminder['interval_minutes'] * 60 * 1000)
        
        if index < len(self.reminder_timers):
            self.reminder_timers[index] = timer
        else:
            self.reminder_timers.append(timer)
    
    def show_reminder(self, index):
        if index >= len(self.reminders):
            return
        
        reminder = self.reminders[index]
        content = reminder['content'].strip()
        
        if not content:
            print(f"Reminder content is empty, skipping display")
            self.tray_icon.showMessage("Timed Reminder", "(Empty reminder)", QSystemTrayIcon.Information, 10000)
        else:
            self.tray_icon.showMessage("Timed Reminder", content, QSystemTrayIcon.Information, 10000)
        
        chars_per_label = max(1, len(content) // self.reminder_label_count)
        
        taiji_offset = self.reminder_radius + 50
        center_x = taiji_offset + self.taiji_size / 2
        center_y = taiji_offset + self.taiji_size / 2
        
        for i, label in enumerate(self.reminder_labels):
            start_idx = i * chars_per_label
            end_idx = min(start_idx + chars_per_label, len(content))
            if start_idx < len(content):
                label_text = content[start_idx:end_idx]
                label.setText(label_text)
                
                angle = (2 * math.pi * i) / self.reminder_label_count
                x = center_x + self.reminder_radius * math.cos(angle) - 60
                y = center_y + self.reminder_radius * math.sin(angle) - 25
                label.setGeometry(int(x), int(y), 84, 35)
                label.show()
                print(f"显示标签 {i}: {label_text} 在位置 ({int(x)}, {int(y)})")
            else:
                label.hide()
        
        self.reminder_display_timer.start(15000)
        
        log_time = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{log_time}] Reminder: {content}"
        self.reminder_logs.append(log_entry)
        self.update_reminder_logs_display()
        
        self.stop_reminder_timer(index)
        self.reminders.pop(index)
        self.reminder_timers.pop(index)
        self.save_reminders()
        self.refresh_reminders_list()
    
    def hide_reminder_display(self):
        for label in self.reminder_labels:
            label.hide()
        self.reminder_display_label.hide()
        self.reminder_display_timer.stop()
    
    def update_reminder_logs_display(self):
        self.reminder_logs_text.clear()
        for log in self.reminder_logs:
            self.reminder_logs_text.append(log)
        self.reminder_logs_text.verticalScrollBar().setValue(self.reminder_logs_text.verticalScrollBar().maximum())
    
    def update_notes_logs_display(self):
        if hasattr(self, 'notes_logs_text'):
            self.notes_logs_text.clear()
            for log in self.notes_logs:
                self.notes_logs_text.append(log)
            self.notes_logs_text.verticalScrollBar().setValue(self.notes_logs_text.verticalScrollBar().maximum())
    
    def export_reminder_logs(self):
        if not self.reminder_logs:
            self.tray_icon.showMessage("Tip", "No records to export", QSystemTrayIcon.Warning, 10000)
            return
        
        date_str = time.strftime("%Y%m%d")
        default_filename = f"timed-reminders-records-{time.strftime('%Y%m%d-%H%M%S')}.xlsx"
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Reminder Records",
            os.path.join(self.data_dir, default_filename),
            "Excel files (*.xlsx);;All files (*.*)"
        )
        
        if file_path:
            try:
                from openpyxl import Workbook
                from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
                
                wb = Workbook()
                ws = wb.active
                ws.title = "提醒记录"
                
                header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                header_font = Font(bold=True, size=12, color="FFFFFF")
                header_alignment = Alignment(horizontal="center", vertical="center")
                
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                
                ws.append(["提醒时间", "提醒内容"])
                for cell in ws[1]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = header_alignment
                    cell.border = thin_border
                
                for log in self.reminder_logs:
                    row = ws.max_row + 1
                    try:
                        if "[" in log and "]" in log:
                            time_part = log[log.find("[")+1:log.find("]")]
                            content_part = log[log.find("]")+2:].strip()
                            ws.append([time_part, content_part])
                        else:
                            ws.append([log, ""])
                    except:
                        ws.append([log, ""])
                    
                    for cell in ws[row]:
                        cell.border = thin_border
                        cell.alignment = Alignment(vertical='top', wrap_text=True)
                
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if cell.value:
                                cell_str = str(cell.value)
                                chinese_chars = sum(1 for c in cell_str if '\u4e00' <= c <= '\u9fff')
                                english_chars = len(cell_str) - chinese_chars
                                length = chinese_chars * 2 + english_chars
                                if length > max_length:
                                    max_length = length
                        except:
                            pass
                    if column_letter == 'A':
                        adjusted_width = max(20, min(max_length + 2, 25))
                    else:
                        adjusted_width = max(30, min(max_length + 2, 80))
                    ws.column_dimensions[column_letter].width = adjusted_width
                
                ws.freeze_panes = 'A2'
                ws.row_dimensions[1].height = 25
                
                wb.save(file_path)
                self.tray_icon.showMessage("Export Success", f"Exported {len(self.reminder_logs)} records", QSystemTrayIcon.Information, 10000)
                
                reply = QMessageBox.question(
                    self,
                    "Export Success",
                    f"File saved to:\n{file_path}\n\nDo you want to open the file now?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No
                )
                
                if reply == QMessageBox.Yes:
                    self.open_file_in_editor(file_path)
            except Exception as e:
                print(f"Failed to export records: {e}")
            self.tray_icon.showMessage("Export Failed", f"Cannot export records: {e}", QSystemTrayIcon.Warning, 10000)
    
    def reset_to_default_settings(self):
        reply = QMessageBox.question(
            self,
            "确认重置",
            "确定要恢复所有设置到默认值吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.opacity = 0.8
            self.taiji_size = 151
            self.animation_params = {
                'rotation_speed': 0.5
            }
            self.performance_params = {
                'base_fps': 60,
                'energy_save_fps': 30,
                'cpu_threshold': 70,
                'sleep_timeout': 300
            }
            self.current_fps = 60
            self.current_effect = 'gold'
            self.effects_enabled = True
            self.autostart_enabled = True
            self.panel_hover_effect = True
            self.panel_hover_delay = 2500
            self.always_on_top = True
            
            self.power_params = {
                'shutdown_enabled': False,
                'shutdown_minutes': 60,
                'sleep_enabled': False,
                'sleep_minutes': 30,
                'display_off_enabled': False,
                'display_off_minutes': 30,
                'prevent_sleep': False
            }
            
            self.recycle_params = {
                'auto_clean_enabled': False,
                'clean_interval': 5
            }
            
            self.health_params = {
                'hourly_enabled': True,
                'hourly_sound': True,
                'hourly_clock_enabled': False,
                'hourly_clock_color': '#2196F3',
                'hourly_clock_size': 48,
                'eyenurse_enabled': False,
                'eyenurse_interval': 25,
                'eyenurse_break_minutes': 3
            }
            
            self.pomodoro_params = self.DEFAULT_POMODORO_PARAMS.copy()
            
            self.countdown_events = []
            self.habits = []
            
            self.ai_companion_enabled = True
            self.ai_play_mode = 'sequential'
            self.ai_companion_interval = 5000
            self.xiaohua_message_enabled = False
            self.xuexi_message_enabled = False
            self.ai_message_enabled = False
            
            self.reminders = []
            self.todo_items = [{"text": "", "completed": False}] * 10
            
            self.setWindowOpacity(self.opacity)
            self.opacity_slider.setValue(int(self.opacity * 100))
            self.size_slider.setValue(self.taiji_size)
            cm_value = self.taiji_size / self.screen_dpi * 2.54
            self.size_value_label.setText(f"{cm_value:.1f}cm")
            self.rotation_value_label.setText(f"{self.animation_params['rotation_speed']:.0f}圈/秒")
            self.rotation_slider.setValue(int(self.animation_params['rotation_speed'] * 100))
            self.effect_type_combo.setCurrentText("Golden Aura")
            
            if hasattr(self, 'effects_checkbox'):
                self.effects_checkbox.setChecked(True)
            
            if hasattr(self, 'autostart_checkbox'):
                self.autostart_checkbox.setChecked(True)
            
            if hasattr(self, 'panel_hover_effect_checkbox'):
                self.panel_hover_effect_checkbox.setChecked(True)
            
            if hasattr(self, 'delay_slider'):
                self.delay_slider.setValue(2500)
            
            if hasattr(self, 'delay_value_label'):
                self.delay_value_label.setText("2.5秒")
            
            if hasattr(self, 'shutdown_enabled_checkbox'):
                self.shutdown_enabled_checkbox.setChecked(False)
            
            if hasattr(self, 'shutdown_minutes_spinbox'):
                self.shutdown_minutes_spinbox.setValue(60)
            
            if hasattr(self, 'sleep_enabled_checkbox'):
                self.sleep_enabled_checkbox.setChecked(False)
            
            if hasattr(self, 'sleep_minutes_spinbox'):
                self.sleep_minutes_spinbox.setValue(30)
            
            if hasattr(self, 'display_off_enabled_checkbox'):
                self.display_off_enabled_checkbox.setChecked(False)
            
            if hasattr(self, 'display_off_minutes_spinbox'):
                self.display_off_minutes_spinbox.setValue(30)
            
            if hasattr(self, 'prevent_sleep_checkbox'):
                self.prevent_sleep_checkbox.setChecked(False)
            
            if hasattr(self, 'auto_clean_checkbox'):
                self.auto_clean_checkbox.setChecked(False)
            
            if hasattr(self, 'interval_spinbox'):
                self.interval_spinbox.setValue(5)
            
            if hasattr(self, 'hourly_enabled_checkbox'):
                self.hourly_enabled_checkbox.setChecked(True)
            
            if hasattr(self, 'hourly_sound_checkbox'):
                self.hourly_sound_checkbox.setChecked(True)
            
            if hasattr(self, 'hourly_clock_checkbox'):
                self.hourly_clock_checkbox.setChecked(True)
            
            if hasattr(self, 'hourly_clock_size_spinbox'):
                self.hourly_clock_size_spinbox.setValue(48)
            
            if hasattr(self, 'eyenurse_enabled_checkbox'):
                self.eyenurse_enabled_checkbox.setChecked(True)
            
            if hasattr(self, 'eyenurse_interval_spinbox'):
                self.eyenurse_interval_spinbox.setValue(25)
            
            if hasattr(self, 'eyenurse_break_spinbox'):
                self.eyenurse_break_spinbox.setValue(3)
            
            if hasattr(self, 'ai_companion_checkbox'):
                self.ai_companion_checkbox.setChecked(True)
            
            if hasattr(self, 'ai_play_mode_combo'):
                self.ai_play_mode_combo.setCurrentText("Sequential Play")
            
            if hasattr(self, 'ai_interval_spinbox'):
                self.ai_interval_spinbox.setValue(5000)
            
            if hasattr(self, 'topmost_checkbox'):
                self.topmost_checkbox.setChecked(True)
            
            if hasattr(self, 'xiaohua_checkbox'):
                self.xiaohua_checkbox.setChecked(False)
            
            if hasattr(self, 'xuexi_checkbox'):
                self.xuexi_checkbox.setChecked(False)
            
            if hasattr(self, 'ai_message_checkbox'):
                self.ai_message_checkbox.setChecked(False)
            
            self.save_settings_to_config()
            self.save_reminders()
            self.save_todo_to_database(time.strftime("%Y-%m-%d"))
            self.save_countdown_events()
            self.save_habits()
            
            for widget in self.countdown_widgets:
                widget['widget'].deleteLater()
            self.countdown_widgets.clear()
            
            for widget in self.habit_widgets:
                widget['widget'].deleteLater()
            self.habit_widgets.clear()
            
            self.refresh_reminders_list()
            self.load_todo_for_date(0)
            
            self.update_taiji_display()
            self.tray_icon.showMessage("重置成功", "所有设置已恢复到默认值", QSystemTrayIcon.Information, 10000)
    
    def backup_settings(self):
        backup_time = time.strftime("%Y-%m-%d %H:%M:%S")
        
        settings_data = {
            'backup_time': backup_time,
            'reminders': self.reminders,
            'todo_items': self.todo_items,
            'quick_launch_apps': self.quick_launch_apps,
            'settings': {
                'opacity': self.opacity,
                'size': self.taiji_size,
                'rotation_speed': self.animation_params['rotation_speed'],
                'animation_enabled': self.effects_enabled,
                'effect_type': self.current_effect,
                'performance_mode': 'energy_save' if self.current_fps == self.performance_params['energy_save_fps'] else 'normal',
                'base_fps': self.performance_params['base_fps'],
                'energy_save_fps': self.performance_params['energy_save_fps'],
                'cpu_threshold': self.performance_params['cpu_threshold'],
                'sleep_timeout': self.performance_params['sleep_timeout'],
                'autostart_enabled': self.autostart_enabled,
                'panel_hover_effect': self.panel_hover_effect,
                'panel_hover_delay': self.panel_hover_delay
            },
            'power_params': self.power_params,
            'recycle_params': self.recycle_params,
            'health_params': self.health_params,
            'pomodoro_params': self.pomodoro_params,
            'countdown_events': self.countdown_events,
            'habits': self.habits,
            'ai_companion_params': {
                'ai_companion_enabled': self.ai_companion_enabled,
                'ai_play_mode': self.ai_play_mode,
                'ai_companion_interval': self.ai_companion_interval,
                'xiaohua_message_enabled': self.xiaohua_message_enabled,
                'xuexi_message_enabled': self.xuexi_message_enabled,
                'ai_message_enabled': self.ai_message_enabled
            }
        }
        
        settings_json = json.dumps(settings_data, ensure_ascii=False, indent=2)
        
        self.db_cursor.execute('''
            INSERT INTO settings_backup (backup_time, settings_data) VALUES (?, ?)
        ''', (backup_time, settings_json))
        self.db_conn.commit()
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "备份设置",
            os.path.join(self.data_dir, f"备份_{backup_time.replace(':', '-')}.json"),
            "JSON文件 (*.json)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(settings_json)
                self.tray_icon.showMessage("备份成功", f"设置已备份到: {os.path.basename(file_path)}", QSystemTrayIcon.Information, 10000)
            except Exception as e:
                print(f"备份失败: {e}")
                self.tray_icon.showMessage("备份失败", f"无法备份设置: {e}", QSystemTrayIcon.Warning, 10000)
    
    def restore_settings(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "还原设置",
            self.data_dir,
            "JSON文件 (*.json)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                settings_json = f.read()
            
            settings_data = json.loads(settings_json)
            
            reply = QMessageBox.question(
                self,
                "确认还原",
                f"确定要还原设置吗？\n\n备份时间: {settings_data.get('backup_time', '未知')}",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                if 'reminders' in settings_data:
                    self.reminders = settings_data['reminders']
                    self.save_reminders()
                    self.refresh_reminders_list()
                
                if 'todo_items' in settings_data:
                    self.todo_items = settings_data['todo_items']
                    self.save_todo_to_database(time.strftime("%Y-%m-%d"))
                
                if 'settings' in settings_data:
                    saved_settings = settings_data['settings']
                    if 'opacity' in saved_settings:
                        self.opacity = saved_settings['opacity']
                        self.setWindowOpacity(self.opacity)
                        self.opacity_slider.setValue(int(self.opacity * 100))
                    
                    if 'size' in saved_settings:
                        self.taiji_size = saved_settings['size']
                        self.size_slider.setValue(self.taiji_size)
                        cm_value = self.taiji_size / self.screen_dpi * 2.54
                        self.size_value_label.setText(f"{cm_value:.1f}cm")
                    
                    if 'rotation_speed' in saved_settings:
                        self.animation_params['rotation_speed'] = saved_settings['rotation_speed']
                        self.rotation_value_label.setText(f"{self.animation_params['rotation_speed']:.2f}")
                        self.rotation_slider.setValue(int(self.animation_params['rotation_speed'] * 100))
                    
                    if 'animation_enabled' in saved_settings:
                        self.effects_enabled = saved_settings['animation_enabled']
                        if hasattr(self, 'effects_checkbox'):
                            self.effects_checkbox.setChecked(self.effects_enabled)
                    
                    if 'effect_type' in saved_settings:
                        self.current_effect = saved_settings['effect_type']
                        self.effect_type_combo.setCurrentText(self.current_effect)
                    
                    if 'performance_mode' in saved_settings:
                        mode = saved_settings['performance_mode']
                        if mode == 'energy_save':
                            self.current_fps = self.performance_params['energy_save_fps']
                        else:
                            self.current_fps = self.performance_params['base_fps']
                        self.performance_combo.setCurrentText("Energy Save Mode" if mode == 'energy_save' else "Normal Mode")
                    
                    if 'base_fps' in saved_settings:
                        self.performance_params['base_fps'] = saved_settings['base_fps']
                        self.base_fps_spinbox.setValue(saved_settings['base_fps'])
                    
                    if 'energy_save_fps' in saved_settings:
                        self.performance_params['energy_save_fps'] = saved_settings['energy_save_fps']
                        self.energy_save_fps_spinbox.setValue(saved_settings['energy_save_fps'])
                    
                    if 'cpu_threshold' in saved_settings:
                        self.performance_params['cpu_threshold'] = saved_settings['cpu_threshold']
                        self.cpu_threshold_spinbox.setValue(saved_settings['cpu_threshold'])
                    
                    if 'sleep_timeout' in saved_settings:
                        self.performance_params['sleep_timeout'] = saved_settings['sleep_timeout']
                        self.sleep_timeout_spinbox.setValue(saved_settings['sleep_timeout'])
                    
                    if 'panel_hover_effect' in saved_settings:
                        self.panel_hover_effect = saved_settings['panel_hover_effect']
                        if hasattr(self, 'panel_hover_effect_checkbox'):
                            self.panel_hover_effect_checkbox.setChecked(self.panel_hover_effect)
                    
                    if 'panel_hover_delay' in saved_settings:
                        self.panel_hover_delay = saved_settings['panel_hover_delay']
                        if hasattr(self, 'delay_slider'):
                            self.delay_slider.setValue(self.panel_hover_delay)
                        if hasattr(self, 'delay_value_label'):
                            self.delay_value_label.setText(f"{self.panel_hover_delay/1000:.1f}秒")
                    
                    self.save_settings_to_config()
                    self.update_taiji_display()
                
                if 'quick_launch_apps' in settings_data:
                    self.quick_launch_apps = settings_data['quick_launch_apps']
                    self.save_quick_launch_apps()
                    self.refresh_quick_launch_buttons()
                
                if 'power_params' in settings_data:
                    self.power_params = settings_data['power_params']
                
                if 'recycle_params' in settings_data:
                    self.recycle_params = settings_data['recycle_params']
                
                if 'health_params' in settings_data:
                    self.health_params = settings_data['health_params']
                
                if 'pomodoro_params' in settings_data:
                    self.pomodoro_params = settings_data['pomodoro_params']
                
                if 'countdown_events' in settings_data:
                    self.countdown_events = settings_data['countdown_events']
                    self.save_countdown_events()
                    for widget in self.countdown_widgets:
                        widget['widget'].deleteLater()
                    self.countdown_widgets.clear()
                    for event in self.countdown_events:
                        self.create_countdown_widget(event)
                
                if 'habits' in settings_data:
                    self.habits = settings_data['habits']
                    self.save_habits()
                    for widget in self.habit_widgets:
                        widget['widget'].deleteLater()
                    self.habit_widgets.clear()
                    for habit in self.habits:
                        self.create_habit_widget(habit)
                
                if 'ai_companion_params' in settings_data:
                    ai_params = settings_data['ai_companion_params']
                    if 'ai_companion_enabled' in ai_params:
                        self.ai_companion_enabled = ai_params['ai_companion_enabled']
                        if hasattr(self, 'ai_companion_checkbox'):
                            self.ai_companion_checkbox.setChecked(self.ai_companion_enabled)
                    if 'ai_play_mode' in ai_params:
                        self.ai_play_mode = ai_params['ai_play_mode']
                        if hasattr(self, 'ai_play_mode_combo'):
                            self.ai_play_mode_combo.setCurrentText("Random Play" if self.ai_play_mode == 'random' else "Sequential Play")
                    if 'ai_companion_interval' in ai_params:
                        self.ai_companion_interval = ai_params['ai_companion_interval']
                        if hasattr(self, 'ai_interval_spinbox'):
                            self.ai_interval_spinbox.setValue(self.ai_companion_interval)
                    if 'xiaohua_message_enabled' in ai_params:
                        self.xiaohua_message_enabled = ai_params['xiaohua_message_enabled']
                        if hasattr(self, 'xiaohua_checkbox'):
                            self.xiaohua_checkbox.setChecked(self.xiaohua_message_enabled)
                    if 'xuexi_message_enabled' in ai_params:
                        self.xuexi_message_enabled = ai_params['xuexi_message_enabled']
                        if hasattr(self, 'xuexi_checkbox'):
                            self.xuexi_checkbox.setChecked(self.xuexi_message_enabled)
                    if 'ai_message_enabled' in ai_params:
                        self.ai_message_enabled = ai_params['ai_message_enabled']
                        if hasattr(self, 'ai_message_checkbox'):
                            self.ai_message_checkbox.setChecked(self.ai_message_enabled)
                
                self.tray_icon.showMessage("还原成功", "所有设置已还原", QSystemTrayIcon.Information, 10000)
        except Exception as e:
            print(f"还原失败: {e}")
            self.tray_icon.showMessage("还原失败", f"无法还原设置: {e}", QSystemTrayIcon.Warning, 10000)
    
    def stop_reminder_timer(self, index):
        if index < len(self.reminder_timers):
            timer = self.reminder_timers[index]
            if timer:
                timer.stop()
                timer.deleteLater()
                self.reminder_timers[index] = None
        
    def load_taiji_image(self):
        if getattr(sys, 'frozen', False):
            application_path = os.path.dirname(sys.executable)
        else:
            application_path = os.path.dirname(os.path.abspath(__file__))
        
        # 优先使用png文件
        image_path = os.path.join(application_path, "taiji.png")
        
        if not os.path.exists(image_path):
            # 如果png文件不存在，尝试使用ico文件
            image_path = os.path.join(application_path, "taiji.ico")
        
        if os.path.exists(image_path):
            self.taiji_pixmap = QPixmap(image_path)
            if self.taiji_pixmap.isNull():
                self.taiji_pixmap = self.create_fallback_taiji()
            else:
                # 不缩放原始图片，保持原始清晰度
                pass
        else:
            # 如果找不到图片，尝试在当前目录和上级目录查找
            current_dir = os.getcwd()
            parent_dir = os.path.dirname(current_dir)
            
            # 在当前目录查找
            current_image_path = os.path.join(current_dir, "taiji.png")
            if not os.path.exists(current_image_path):
                current_image_path = os.path.join(current_dir, "taiji.ico")
            
            if os.path.exists(current_image_path):
                self.taiji_pixmap = QPixmap(current_image_path)
                if self.taiji_pixmap.isNull():
                    self.taiji_pixmap = self.create_fallback_taiji()
            # 在上级目录查找
            else:
                parent_image_path = os.path.join(parent_dir, "taiji.png")
                if not os.path.exists(parent_image_path):
                    parent_image_path = os.path.join(parent_dir, "taiji.ico")
                
                if os.path.exists(parent_image_path):
                    self.taiji_pixmap = QPixmap(parent_image_path)
                    if self.taiji_pixmap.isNull():
                        self.taiji_pixmap = self.create_fallback_taiji()
                else:
                    self.taiji_pixmap = self.create_fallback_taiji()
            
    def create_fallback_taiji(self):
        pixmap = QPixmap(250, 250)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        black_color = QColor(0, 0, 0)
        white_color = QColor(255, 255, 255)
        
        painter.setPen(Qt.NoPen)
        
        painter.setBrush(black_color)
        painter.drawPie(25, 25, 200, 200, 90 * 16, 180 * 16)
        
        painter.setBrush(white_color)
        painter.drawPie(25, 25, 200, 200, 270 * 16, 180 * 16)
        
        small_radius = 50
        
        painter.setBrush(black_color)
        painter.drawEllipse(100, 25, 100, 100)
        
        painter.setBrush(white_color)
        painter.drawEllipse(100, 125, 100, 100)
        
        dot_radius = 25
        
        painter.setBrush(white_color)
        painter.drawEllipse(137, 62, 50, 50)
        
        painter.setBrush(black_color)
        painter.drawEllipse(137, 162, 50, 50)
        
        painter.end()
        return pixmap
        
    def init_ui(self):
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowOpacity(self.opacity)
        
        self.reminder_labels = []
        self.reminder_label_count = 8
        self.reminder_radius = 150
        
        screen = QApplication.desktop().screenGeometry()
        window_size = self.taiji_size + self.reminder_radius * 2 + 100
        offset_cm = 50  # Reduce offset to make Tai Chi diagram closer to the bottom right
        self.setGeometry(screen.width() - window_size - offset_cm, 
                        screen.height() - window_size - offset_cm, 
                        window_size, window_size)
        
        self.taiji_label = DraggableLabel(self)
        self.taiji_label.setAlignment(Qt.AlignCenter)
        taiji_offset = self.reminder_radius + 50
        self.taiji_label.setGeometry(taiji_offset, taiji_offset, self.taiji_size, self.taiji_size)
        self.taiji_label.setAcceptDrops(True)
        
        for i in range(self.reminder_label_count):
            label = QLabel(self)
            label.setAlignment(Qt.AlignCenter)
            angle = (2 * math.pi * i) / self.reminder_label_count
            center_x = taiji_offset + self.taiji_size / 2
            center_y = taiji_offset + self.taiji_size / 2
            x = center_x + self.reminder_radius * math.cos(angle) - 60
            y = center_y + self.reminder_radius * math.sin(angle) - 25
            label.setGeometry(int(x), int(y), 84, 35)
            label.setStyleSheet("""
                QLabel {
                    background-color: transparent;
                    color: #333;
                    border: none;
                    padding: 3px;
                    font-size: 13px;
                    font-weight: bold;
                }
            """)
            label.hide()
            self.reminder_labels.append(label)
        
        self.reminder_display_label = QLabel(self)
        self.reminder_display_label.setAlignment(Qt.AlignCenter)
        center_x = taiji_offset + self.taiji_size / 2
        center_y = taiji_offset + self.taiji_size / 2
        self.reminder_display_label.setGeometry(int(center_x - 100), int(center_y - 25), 200, 50)
        self.reminder_display_label.setStyleSheet("""
            QLabel {
                background-color: transparent;
                color: #333;
                border: none;
                padding: 3px;
                font-size: 13px;
                font-weight: bold;
            }
        """)
        self.reminder_display_label.hide()
        
        self.settings_window = QWidget()
        self.settings_window.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint)
        self.settings_window.setWindowTitle("Tai Chi Desktop Assistant")
        
        if getattr(sys, 'frozen', False):
            application_path = os.path.dirname(sys.executable)
        else:
            application_path = os.path.dirname(os.path.abspath(__file__))
        
        icon_path = os.path.join(application_path, "taiji.png")
        if not os.path.exists(icon_path):
            icon_path = os.path.join(application_path, "taiji.ico")
        if os.path.exists(icon_path):
            self.settings_window.setWindowIcon(QIcon(icon_path))
        
        window_width = 480
        window_height = 450
        x = (screen.width() - window_width) // 2
        y = (screen.height() - window_height) // 2
        self.settings_window.setGeometry(x, y, window_width, window_height)
        
        # 设置初始透明度为 95%，与滑块默认值一致
        self.settings_window.setWindowOpacity(0.95)
        self.settings_window.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                color: #333;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                font-size: 13px;
            }
            QTabWidget::pane {
                border: 1px solid #e0e0e0;
                background-color: #ffffff;
                border-radius: 2px;
                padding: 5px;
            }
            QTabBar::tab {
                background-color: #f5f5f5;
                color: #666;
                padding: 4px 8px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                margin-right: 1px;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                font-size: 13px;
                font-weight: 400;
            }
            QTabBar::tab:selected {
                background-color: #4CAF50;
                color: white;
                font-weight: 500;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                font-size: 13px;
            }
            QTabBar::tab:hover:!selected {
                background-color: #e8e8e8;
            }
            QGroupBox {
                border: 1px solid #e0e0e0;
                border-radius: 2px;
                margin-top: 7px;
                padding-top: 7px;
                padding-left: 7px;
                padding-right: 7px;
                padding-bottom: 7px;
                font-weight: 500;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                font-size: 13px;
                background-color: #fafafa;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 7px;
                padding: 2px 5px;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                font-size: 13px;
                font-weight: 500;
                color: #4CAF50;
            }
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QPushButton {
                border-radius: 2px;
                padding: 4px 7px;
                font-size: 13px;
                font-weight: 400;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
            }
            QPushButton:hover {
                border-radius: 2px;
            }
            QCheckBox {
                spacing: 4px;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                font-size: 13px;
            }
            QComboBox {
                border: 1px solid #e0e0e0;
                border-radius: 2px;
                padding: 2px 5px;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                font-size: 13px;
                background-color: white;
            }
            QComboBox:hover {
                border: 1px solid #4CAF50;
            }
            QSpinBox {
                border: 1px solid #e0e0e0;
                border-radius: 2px;
                padding: 2px;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                font-size: 13px;
                background-color: white;
            }
            QSpinBox:hover {
                border: 1px solid #4CAF50;
            }
            QLabel {
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
                font-size: 13px;
            }
        """)
        self.settings_window.hide()
        
        layout = QVBoxLayout()
        layout.setContentsMargins(7, 7, 7, 7)
        
        self.tab_widget = QTabWidget(self.settings_window)
        
        self.create_quick_launch_tab()
        self.create_notes_tab()
        self.create_reminders_tab()
        self.create_todo_tab()
        self.create_windows_control_tab()
        self.create_health_tab()
        self.create_ai_companion_tab()
        self.create_settings_tab()
        
        layout.addWidget(self.tab_widget)
        self.settings_window.setLayout(layout)
        
        self.show()
    
    def create_ai_companion_tab(self):
        ai_companion_tab = QWidget()
        layout = QVBoxLayout()
        
        group_ai = QGroupBox("AI Companion")
        ai_layout = QVBoxLayout()
        
        enable_layout = QHBoxLayout()
        self.ai_enabled_checkbox = QCheckBox("Enable AI Companion")
        self.ai_enabled_checkbox.setStyleSheet("font-size: 13px;")
        self.ai_enabled_checkbox.setChecked(self.ai_companion_enabled)
        self.ai_enabled_checkbox.stateChanged.connect(self.toggle_ai_companion)
        enable_layout.addWidget(self.ai_enabled_checkbox)
        ai_layout.addLayout(enable_layout)
        
        interval_layout = QHBoxLayout()
        interval_label = QLabel("刷新间隔 (2-300秒):")
        interval_label.setStyleSheet("color: #333; font-size: 13px; min-width: 105px;")
        interval_layout.addWidget(interval_label)
        
        self.ai_interval_spinbox = QSpinBox()
        self.ai_interval_spinbox.setRange(2, 300)
        self.ai_interval_spinbox.setValue(self.ai_companion_interval // 1000)
        self.ai_interval_spinbox.setSuffix("秒")
        self.ai_interval_spinbox.setStyleSheet("font-size: 13px;")
        self.ai_interval_spinbox.valueChanged.connect(self.change_ai_interval)
        interval_layout.addWidget(self.ai_interval_spinbox)
        ai_layout.addLayout(interval_layout)
        
        play_mode_layout = QHBoxLayout()
        play_mode_label = QLabel("播放方式:")
        play_mode_label.setStyleSheet("color: #333; font-size: 13px; min-width: 105px;")
        play_mode_layout.addWidget(play_mode_label)
        
        self.play_mode_combo = QComboBox()
        self.play_mode_combo.addItem("Random Play")
        self.play_mode_combo.addItem("Sequential Play")
        self.play_mode_combo.setCurrentText("Sequential Play")
        self.play_mode_combo.currentTextChanged.connect(self.change_ai_play_mode)
        self.play_mode_combo.setStyleSheet("font-size: 13px;")
        play_mode_layout.addWidget(self.play_mode_combo)
        ai_layout.addLayout(play_mode_layout)
        
        ai_title_layout = QHBoxLayout()
        ai_title_label = QLabel("语库消息（")
        ai_title_label.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        ai_title_layout.addWidget(ai_title_label)
        
        ai_file_link = QLabel("yuku.txt")
        ai_file_link.setStyleSheet("""
            QLabel {
                color: #2196F3;
                font-size: 13px;
                font-weight: bold;
                text-decoration: underline;
            }
        """)
        ai_file_link.setCursor(Qt.PointingHandCursor)
        ai_file_link.mousePressEvent = lambda e: self.open_file_in_editor(os.path.join(self.data_dir, "yuku.txt"))
        ai_title_layout.addWidget(ai_file_link)
        
        ai_title_end = QLabel("）")
        ai_title_end.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        ai_title_layout.addWidget(ai_title_end)
        
        ai_title_layout.addStretch()
        ai_layout.addLayout(ai_title_layout)
        
        message_group = QGroupBox()
        message_layout = QVBoxLayout()
        
        self.ai_message_label = QTextEdit()
        self.ai_message_label.setPlainText("Click the button below to get AI companion message")
        self.ai_message_label.setAlignment(Qt.AlignCenter)
        self.ai_message_label.setReadOnly(True)
        self.ai_message_label.setMaximumHeight(84)
        self.ai_message_label.setStyleSheet("""
            QTextEdit {
                background-color: #f0f8ff;
                color: #0000FF;
                border: 1px solid #0000FF;
                border-radius: 7px;
                padding: 5px;
                font-size: 12px;
                font-weight: bold;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
            }
        """)
        message_layout.addWidget(self.ai_message_label)
        
        button_layout = QHBoxLayout()
        
        ai_refresh_btn = QPushButton("Refresh Message")
        ai_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        ai_refresh_btn.clicked.connect(self.refresh_ai_message)
        button_layout.addWidget(ai_refresh_btn)
        
        ai_pause_btn = QPushButton("Pause Message")
        ai_pause_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        ai_pause_btn.clicked.connect(self.pause_ai_message_timer)
        button_layout.addWidget(ai_pause_btn)
        
        ai_copy_btn = QPushButton("Copy Message")
        ai_copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        ai_copy_btn.clicked.connect(self.copy_ai_message)
        button_layout.addWidget(ai_copy_btn)
        
        ai_popup_btn = QPushButton("Popup Window")
        ai_popup_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
        """)
        ai_popup_btn.clicked.connect(self.show_ai_popup_window)
        button_layout.addWidget(ai_popup_btn)
        
        message_layout.addLayout(button_layout)
        message_group.setLayout(message_layout)
        ai_layout.addWidget(message_group)
        
        xiaohua_title_layout = QHBoxLayout()
        xiaohua_title_label = QLabel("笑话消息（")
        xiaohua_title_label.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        xiaohua_title_layout.addWidget(xiaohua_title_label)
        
        xiaohua_file_link = QLabel("xiaohua.txt")
        xiaohua_file_link.setStyleSheet("""
            QLabel {
                color: #E91E63;
                font-size: 13px;
                font-weight: bold;
                text-decoration: underline;
            }
        """)
        xiaohua_file_link.setCursor(Qt.PointingHandCursor)
        xiaohua_file_link.mousePressEvent = lambda e: self.open_file_in_editor(os.path.join(self.data_dir, "xiaohua.txt"))
        xiaohua_title_layout.addWidget(xiaohua_file_link)
        
        xiaohua_title_end = QLabel("）")
        xiaohua_title_end.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        xiaohua_title_layout.addWidget(xiaohua_title_end)
        
        xiaohua_title_layout.addStretch()
        ai_layout.addLayout(xiaohua_title_layout)
        
        xiaohua_group = QGroupBox()
        xiaohua_layout = QVBoxLayout()
        
        self.xiaohua_message_label = QTextEdit()
        self.xiaohua_message_label.setPlainText("Click the button below to get joke message")
        self.xiaohua_message_label.setAlignment(Qt.AlignCenter)
        self.xiaohua_message_label.setReadOnly(True)
        self.xiaohua_message_label.setMaximumHeight(84)
        self.xiaohua_message_label.setStyleSheet("""
            QTextEdit {
                background-color: #fff0f5;
                color: #E91E63;
                border: 1px solid #E91E63;
                border-radius: 7px;
                padding: 5px;
                font-size: 12px;
                font-weight: bold;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
            }
        """)
        xiaohua_layout.addWidget(self.xiaohua_message_label)
        
        xiaohua_button_layout = QHBoxLayout()
        
        xiaohua_refresh_btn = QPushButton("Refresh Message")
        xiaohua_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        xiaohua_refresh_btn.clicked.connect(self.refresh_xiaohua_message)
        xiaohua_button_layout.addWidget(xiaohua_refresh_btn)
        
        xiaohua_pause_btn = QPushButton("Pause Message")
        xiaohua_pause_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        xiaohua_pause_btn.clicked.connect(self.pause_xiaohua_message_timer)
        xiaohua_button_layout.addWidget(xiaohua_pause_btn)
        
        xiaohua_copy_btn = QPushButton("Copy Message")
        xiaohua_copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        xiaohua_copy_btn.clicked.connect(self.copy_xiaohua_message)
        xiaohua_button_layout.addWidget(xiaohua_copy_btn)
        
        xiaohua_popup_btn = QPushButton("Popup Window")
        xiaohua_popup_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
        """)
        xiaohua_popup_btn.clicked.connect(self.show_xiaohua_popup_window)
        xiaohua_button_layout.addWidget(xiaohua_popup_btn)
        
        xiaohua_layout.addLayout(xiaohua_button_layout)
        xiaohua_group.setLayout(xiaohua_layout)
        ai_layout.addWidget(xiaohua_group)
        
        xuexi_title_layout = QHBoxLayout()
        xuexi_title_label = QLabel("学习复习（")
        xuexi_title_label.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        xuexi_title_layout.addWidget(xuexi_title_label)
        
        xuexi_file_link = QLabel("xuexi.txt")
        xuexi_file_link.setStyleSheet("""
            QLabel {
                color: #4CAF50;
                font-size: 13px;
                font-weight: bold;
                text-decoration: underline;
            }
        """)
        xuexi_file_link.setCursor(Qt.PointingHandCursor)
        xuexi_file_link.mousePressEvent = lambda e: self.open_file_in_editor(os.path.join(self.data_dir, "xuexi.txt"))
        xuexi_title_layout.addWidget(xuexi_file_link)
        
        xuexi_title_end = QLabel("）")
        xuexi_title_end.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        xuexi_title_layout.addWidget(xuexi_title_end)
        
        xuexi_title_layout.addStretch()
        ai_layout.addLayout(xuexi_title_layout)
        
        xuexi_group = QGroupBox()
        xuexi_layout = QVBoxLayout()
        
        self.xuexi_message_label = QTextEdit()
        self.xuexi_message_label.setPlainText("Click the button below to get study review message")
        self.xuexi_message_label.setAlignment(Qt.AlignCenter)
        self.xuexi_message_label.setReadOnly(True)
        self.xuexi_message_label.setMaximumHeight(84)
        self.xuexi_message_label.setStyleSheet("""
            QTextEdit {
                background-color: #f0fff4;
                color: #4CAF50;
                border: 1px solid #4CAF50;
                border-radius: 7px;
                padding: 5px;
                font-size: 12px;
                font-weight: bold;
                font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
            }
        """)
        xuexi_layout.addWidget(self.xuexi_message_label)
        
        xuexi_button_layout = QHBoxLayout()
        
        xuexi_refresh_btn = QPushButton("Refresh Message")
        xuexi_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        xuexi_refresh_btn.clicked.connect(self.refresh_xuexi_message)
        xuexi_button_layout.addWidget(xuexi_refresh_btn)
        
        xuexi_pause_btn = QPushButton("Pause Message")
        xuexi_pause_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        xuexi_pause_btn.clicked.connect(self.pause_xuexi_message_timer)
        xuexi_button_layout.addWidget(xuexi_pause_btn)
        
        xuexi_copy_btn = QPushButton("Copy Message")
        xuexi_copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        xuexi_copy_btn.clicked.connect(self.copy_xuexi_message)
        xuexi_button_layout.addWidget(xuexi_copy_btn)
        
        xuexi_popup_btn = QPushButton("Popup Window")
        xuexi_popup_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
        """)
        xuexi_popup_btn.clicked.connect(self.show_xuexi_popup_window)
        xuexi_button_layout.addWidget(xuexi_popup_btn)
        
        xuexi_layout.addLayout(xuexi_button_layout)
        xuexi_group.setLayout(xuexi_layout)
        ai_layout.addWidget(xuexi_group)
        
        group_ai.setLayout(ai_layout)
        layout.addWidget(group_ai)
        
        layout.addStretch()
        ai_companion_tab.setLayout(layout)
        self.tab_widget.addTab(ai_companion_tab, "AI陪伴")
    
    def toggle_ai_companion(self):
        self.ai_companion_enabled = self.ai_enabled_checkbox.isChecked()
        if self.ai_companion_enabled:
            self.ai_message_enabled = True
            self.xiaohua_message_enabled = True
            self.xuexi_message_enabled = True
            self.ai_message_index = 0
            self.xiaohua_message_index = 0
            self.xuexi_message_index = 0
            self.ai_message_timer.start(self.ai_companion_interval)
            self.xiaohua_message_timer.start(self.ai_companion_interval)
            self.xuexi_message_timer.start(self.ai_companion_interval)
            self.refresh_ai_message()
            self.refresh_xiaohua_message()
            self.refresh_xuexi_message()
        else:
            self.ai_message_enabled = False
            self.xiaohua_message_enabled = False
            self.xuexi_message_enabled = False
            self.ai_message_timer.stop()
            self.xiaohua_message_timer.stop()
            self.xuexi_message_timer.stop()
        self.save_ai_companion_settings()
    
    def change_ai_interval(self, value):
        self.ai_companion_interval = value * 1000
        if self.ai_companion_enabled:
            self.ai_message_timer.setInterval(self.ai_companion_interval)
            self.xiaohua_message_timer.setInterval(self.ai_companion_interval)
            self.xuexi_message_timer.setInterval(self.ai_companion_interval)
            self.refresh_ai_message()
            self.refresh_xiaohua_message()
            self.refresh_xuexi_message()
        self.save_ai_companion_settings()
    
    def change_ai_play_mode(self, mode_text):
        if mode_text == "随机播放":
            self.ai_play_mode = 'random'
        else:
            self.ai_play_mode = 'sequential'
            self.ai_message_index = 0
            self.xiaohua_message_index = 0
            self.xuexi_message_index = 0
        self.save_ai_companion_settings()
    
    def refresh_ai_message(self):
        message = self.load_random_message()
        if message:
            self.ai_message_label.setPlainText(message)
            self.ai_companion_messages.append(message)
            if self.ai_popup_window and self.ai_popup_window.isVisible():
                self.ai_popup_window.update_message(message)
    
    def pause_ai_message_timer(self):
        self.ai_message_enabled = not self.ai_message_enabled
        if self.ai_message_enabled:
            self.ai_message_timer.start(self.ai_companion_interval)
        else:
            self.ai_message_timer.stop()
    
    def copy_ai_message(self):
        text = self.ai_message_label.toPlainText()
        if text and text != "点击下方按钮获取AI陪伴消息":
            clipboard = QApplication.clipboard()
            clipboard.setText(text)
            self.tray_icon.showMessage("复制成功", "消息已复制到剪贴板", QSystemTrayIcon.Information, 3000)
    
    def show_ai_popup_window(self):
        if self.ai_popup_window is None:
            self.ai_popup_window = MessagePopupWindow("当前消息", "#0000FF", self)
        self.ai_popup_window.show()
        self.ai_popup_window.update_message(self.ai_message_label.toPlainText())
        self.ai_popup_window.activateWindow()
        self.ai_popup_window.raise_()
    
    def refresh_xiaohua_message(self):
        message = self.load_xiaohua_message()
        if message:
            self.xiaohua_message_label.setPlainText(message)
            if self.xiaohua_popup_window and self.xiaohua_popup_window.isVisible():
                self.xiaohua_popup_window.update_message(message)
    
    def pause_xiaohua_message_timer(self):
        self.xiaohua_message_enabled = not self.xiaohua_message_enabled
        if self.xiaohua_message_enabled:
            self.xiaohua_message_timer.start(self.ai_companion_interval)
        else:
            self.xiaohua_message_timer.stop()
    
    def copy_xiaohua_message(self):
        text = self.xiaohua_message_label.toPlainText()
        if text and text != "点击下方按钮获取笑话消息":
            clipboard = QApplication.clipboard()
            clipboard.setText(text)
            self.tray_icon.showMessage("复制成功", "消息已复制到剪贴板", QSystemTrayIcon.Information, 3000)
    
    def show_xiaohua_popup_window(self):
        if self.xiaohua_popup_window is None:
            self.xiaohua_popup_window = MessagePopupWindow("笑话消息", "#E91E63", self)
        self.xiaohua_popup_window.show()
        self.xiaohua_popup_window.update_message(self.xiaohua_message_label.toPlainText())
        self.xiaohua_popup_window.activateWindow()
        self.xiaohua_popup_window.raise_()
    
    def refresh_xuexi_message(self):
        message = self.load_xuexi_message()
        if message:
            self.xuexi_message_label.setPlainText(message)
            if self.xuexi_popup_window and self.xuexi_popup_window.isVisible():
                self.xuexi_popup_window.update_message(message)
    
    def pause_xuexi_message_timer(self):
        self.xuexi_message_enabled = not self.xuexi_message_enabled
        if self.xuexi_message_enabled:
            self.xuexi_message_timer.start(self.ai_companion_interval)
        else:
            self.xuexi_message_timer.stop()
    
    def copy_xuexi_message(self):
        text = self.xuexi_message_label.toPlainText()
        if text and text != "点击下方按钮获取学习复习消息":
            clipboard = QApplication.clipboard()
            clipboard.setText(text)
            self.tray_icon.showMessage("复制成功", "消息已复制到剪贴板", QSystemTrayIcon.Information, 3000)
    
    def show_xuexi_popup_window(self):
        if self.xuexi_popup_window is None:
            self.xuexi_popup_window = MessagePopupWindow("学习复习", "#4CAF50", self)
        self.xuexi_popup_window.show()
        self.xuexi_popup_window.update_message(self.xuexi_message_label.toPlainText())
        self.xuexi_popup_window.activateWindow()
        self.xuexi_popup_window.raise_()
    
    def load_xuexi_message(self):
        xuexi_file = os.path.join(self.data_dir, "xuexi.txt")
        if not os.path.exists(xuexi_file):
            default_messages = [
                "坚持每天学习一点点，积累就是进步！",
                "复习是巩固知识的关键，不要偷懒哦！",
                "学而时习之，不亦说乎！",
                "温故而知新，可以为师矣！",
                "每天进步一点点，一年就是大进步！",
                "学习需要坚持，复习需要耐心！",
                "知识就是力量，学习改变命运！"
            ]
            with open(xuexi_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(default_messages))
        
        try:
            with open(xuexi_file, 'r', encoding='utf-8') as f:
                messages = [line.strip() for line in f.readlines() if line.strip()]
            
            if messages:
                if self.ai_play_mode == 'random':
                    return random.choice(messages)
                else:
                    message = messages[self.xuexi_message_index % len(messages)]
                    self.xuexi_message_index += 1
                    return message
        except Exception as e:
            self.log_error("读取xuexi.txt失败", e)
        
        return None
    
    def load_random_message(self):
        yuku_file = os.path.join(self.data_dir, "yuku.txt")
        if not os.path.exists(yuku_file):
            default_messages = [
                "今天也要加油哦！",
                "记得多喝水，保持身体健康！",
                "工作再忙也要注意休息！",
                "你是最棒的！",
                "保持积极的心态！",
                "每完成一个小目标都值得庆祝！"
            ]
            with open(yuku_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(default_messages))
        
        try:
            with open(yuku_file, 'r', encoding='utf-8') as f:
                messages = [line.strip() for line in f.readlines() if line.strip()]
            
            if messages:
                if self.ai_play_mode == 'random':
                    return random.choice(messages)
                else:
                    message = messages[self.ai_message_index % len(messages)]
                    self.ai_message_index += 1
                    return message
        except Exception as e:
            self.log_error("读取yuku.txt失败", e)
        
        return None
    
    def load_xiaohua_message(self):
        xiaohua_file = os.path.join(self.data_dir, "xiaohua.txt")
        if not os.path.exists(xiaohua_file):
            default_messages = [
                "小花今天也很开心！",
                "小花陪你度过美好的一天！",
                "记得多喝水，保持身体健康！",
                "工作再忙也要注意休息！",
                "小花相信你是最棒的！",
                "保持积极的心态！",
                "每完成一个小目标都值得庆祝！"
            ]
            with open(xiaohua_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(default_messages))
        
        try:
            with open(xiaohua_file, 'r', encoding='utf-8') as f:
                messages = [line.strip() for line in f.readlines() if line.strip()]
            
            if messages:
                if self.ai_play_mode == 'random':
                    return random.choice(messages)
                else:
                    message = messages[self.xiaohua_message_index % len(messages)]
                    self.xiaohua_message_index += 1
                    return message
        except Exception as e:
            self.log_error("读取xiaohua.txt失败", e)
        
        return None
    
    def save_ai_companion_settings(self):
        config = self.load_config()
        config['ai_companion'] = {
            'enabled': self.ai_companion_enabled,
            'interval': self.ai_companion_interval,
            'play_mode': self.ai_play_mode
        }
        self.save_config(config)
    
    def load_ai_companion_settings(self):
        config = self.load_config()
        ai_config = config.get('ai_companion', {})
        self.ai_companion_enabled = ai_config.get('enabled', True)
        self.ai_companion_interval = ai_config.get('interval', 5000)
        self.ai_play_mode = ai_config.get('play_mode', 'sequential')
        if hasattr(self, 'play_mode_combo'):
            self.play_mode_combo.setCurrentText("Random Play" if self.ai_play_mode == 'random' else "Sequential Play")
        
        if hasattr(self, 'ai_enabled_checkbox'):
            self.ai_enabled_checkbox.setChecked(self.ai_companion_enabled)
            if self.ai_companion_enabled:
                self.ai_message_enabled = True
                self.xiaohua_message_enabled = True
                self.xuexi_message_enabled = True
                self.ai_message_index = 0
                self.xiaohua_message_index = 0
                self.xuexi_message_index = 0
                self.ai_message_timer.start(self.ai_companion_interval)
                self.xiaohua_message_timer.start(self.ai_companion_interval)
                self.xuexi_message_timer.start(self.ai_companion_interval)
                self.refresh_ai_message()
                self.refresh_xiaohua_message()
                self.refresh_xuexi_message()
            else:
                self.ai_message_enabled = False
                self.xiaohua_message_enabled = False
                self.xuexi_message_enabled = False
                self.ai_message_timer.stop()
                self.xiaohua_message_timer.stop()
                self.xuexi_message_timer.stop()
        
        if hasattr(self, 'ai_interval_spinbox'):
            self.ai_interval_spinbox.setValue(self.ai_companion_interval // 1000)
    
    def create_notes_tab(self):
        notes_tab = QWidget()
        layout = QVBoxLayout()
        
        group_notes = QGroupBox("Quick Notes")
        notes_layout = QVBoxLayout()
        
        self.notes_scroll = QScrollArea()
        self.notes_scroll.setWidgetResizable(True)
        # 移除固定高度限制，让内容展示区根据窗口大小自动调整
        self.notes_scroll.setMinimumHeight(390)  # 增加30%的高度
        
        self.notes_container = QWidget()
        self.notes_container_layout = QVBoxLayout()
        self.notes_container.setLayout(self.notes_container_layout)
        self.notes_scroll.setWidget(self.notes_container)
        
        notes_layout.addWidget(self.notes_scroll)
        
        buttons_layout = QHBoxLayout()
        
        add_btn = QPushButton("Add Record")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        add_btn.clicked.connect(self.add_note)
        buttons_layout.addWidget(add_btn)
        
        import_btn = QPushButton("Import Records")
        import_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        import_btn.clicked.connect(self.import_notes)
        buttons_layout.addWidget(import_btn)
        
        export_btn = QPushButton("Export Records")
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #E65100;
            }
        """)
        export_btn.clicked.connect(self.export_notes)
        buttons_layout.addWidget(export_btn)
        
        popup_btn = QPushButton("Popup Record")
        popup_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        popup_btn.clicked.connect(self.show_notes_popup_window)
        buttons_layout.addWidget(popup_btn)
        
        notes_layout.addLayout(buttons_layout)
        group_notes.setLayout(notes_layout)
        layout.addWidget(group_notes)
        
        self.filter_notes_by_date(0)
        
        # 将记录统计放到最底部
        stats_group = QGroupBox("Record Statistics")
        stats_layout = QHBoxLayout()
        
        self.stats_all_btn = QPushButton("All")
        self.stats_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.stats_all_btn.clicked.connect(lambda: self.filter_notes_by_date(3))
        stats_layout.addWidget(self.stats_all_btn)
        
        self.stats_day_before_yesterday_btn = QPushButton("Day Before Yesterday")
        self.stats_day_before_yesterday_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        self.stats_day_before_yesterday_btn.clicked.connect(lambda: self.filter_notes_by_date(2))
        stats_layout.addWidget(self.stats_day_before_yesterday_btn)
        
        self.stats_yesterday_btn = QPushButton("Yesterday")
        self.stats_yesterday_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        self.stats_yesterday_btn.clicked.connect(lambda: self.filter_notes_by_date(1))
        stats_layout.addWidget(self.stats_yesterday_btn)
        
        self.stats_today_btn = QPushButton("Today")
        self.stats_today_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
        """)
        self.stats_today_btn.clicked.connect(lambda: self.filter_notes_by_date(0))
        stats_layout.addWidget(self.stats_today_btn)
        
        stats_layout.addStretch()
        
        # 添加保存为JSON按钮到记录统计区域
        save_json_btn = QPushButton("保存为JSON")
        save_json_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        save_json_btn.clicked.connect(lambda: self.save_notes_to_file("json"))
        stats_layout.addWidget(save_json_btn)
        
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # 添加记录搜索功能
        search_group = QGroupBox("Record Search")
        search_layout = QVBoxLayout()
        
        # 关键词输入区域
        keywords_layout = QHBoxLayout()
        keywords_layout.addWidget(QLabel("关键词1:"))
        self.search_keyword1 = QLineEdit()
        self.search_keyword1.setPlaceholderText("输入关键词")
        keywords_layout.addWidget(self.search_keyword1)
        
        keywords_layout.addWidget(QLabel("关键词2:"))
        self.search_keyword2 = QLineEdit()
        self.search_keyword2.setPlaceholderText("输入关键词")
        keywords_layout.addWidget(self.search_keyword2)
        
        keywords_layout.addWidget(QLabel("关键词3:"))
        self.search_keyword3 = QLineEdit()
        self.search_keyword3.setPlaceholderText("输入关键词")
        keywords_layout.addWidget(self.search_keyword3)
        
        search_layout.addLayout(keywords_layout)
        
        # 搜索结果显示
        self.search_result_label = QLabel("搜索结果: 0 条")
        self.search_result_label.setStyleSheet("color: #666; font-size: 13px; font-weight: bold;")
        search_layout.addWidget(self.search_result_label)
        
        # 搜索按钮
        search_btn = QPushButton("Search")
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        search_btn.clicked.connect(self.search_notes)
        
        # 复位按钮
        reset_btn = QPushButton("Reset")
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #9E9E9E;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        reset_btn.clicked.connect(self.reset_search)
        
        # 结果导出按钮
        export_result_btn = QPushButton("Export Results")
        export_result_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        export_result_btn.clicked.connect(self.export_search_results)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(search_btn)
        buttons_layout.addWidget(reset_btn)
        buttons_layout.addWidget(export_result_btn)
        search_layout.addLayout(buttons_layout)
        
        search_group.setLayout(search_layout)
        layout.addWidget(search_group)
        
        layout.addStretch()
        notes_tab.setLayout(layout)
        self.tab_widget.addTab(notes_tab, "随手记录")
    
    def create_settings_tab(self):
        settings_tab = QWidget()
        layout = QVBoxLayout()
        
        group_basic = QGroupBox("基本设置")
        basic_layout = QVBoxLayout()
        
        opacity_layout = QHBoxLayout()
        opacity_label = QLabel("透明度 (0-100%):")
        opacity_label.setStyleSheet("color: #333; font-size: 13px; min-width: 84px;")
        opacity_layout.addWidget(opacity_label)
        
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.setValue(80)
        self.opacity_slider.valueChanged.connect(self.change_opacity)
        self.opacity_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 12px;
                background: #e0e0e0;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                width: 17px;
                height: 24px;
                background: #4CAF50;
                border: 1px solid #45a049;
                margin: -6px 0;
            }
        """)
        self.opacity_slider.setMinimumWidth(350)
        opacity_layout.addWidget(self.opacity_slider)
        
        self.opacity_value_label = QLabel("80%")
        self.opacity_value_label.setStyleSheet("color: #4CAF50; font-weight: bold; min-width: 35px; font-size: 13px;")
        opacity_layout.addWidget(self.opacity_value_label)
        basic_layout.addLayout(opacity_layout)
        
        size_layout = QHBoxLayout()
        size_label = QLabel("大小 (0-12cm):")
        size_label.setStyleSheet("color: #333; font-size: 13px; min-width: 84px;")
        size_layout.addWidget(size_label)
        
        self.size_slider = QSlider(Qt.Horizontal)
        self.size_slider.setRange(0, 452)
        size_45cm_pixels = int(4.5 / 2.54 * self.screen_dpi)
        self.size_slider.setValue(size_45cm_pixels)
        self.size_slider.setSingleStep(19)
        self.size_slider.valueChanged.connect(self.change_window_size)
        self.size_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 12px;
                background: #e0e0e0;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                width: 17px;
                height: 24px;
                background: #4CAF50;
                border: 1px solid #45a049;
                margin: -6px 0;
            }
        """)
        self.size_slider.setMinimumWidth(350)
        size_layout.addWidget(self.size_slider)
        
        self.size_value_label = QLabel("4.5cm")
        self.size_value_label.setStyleSheet("color: #4CAF50; font-weight: bold; min-width: 42px; font-size: 13px;")
        size_layout.addWidget(self.size_value_label)
        basic_layout.addLayout(size_layout)
        
        
        # 添加控制面板透明度调节
        control_panel_opacity_layout = QHBoxLayout()
        control_panel_opacity_label = QLabel("控制面板透明度 (0-100%):")
        control_panel_opacity_label.setStyleSheet("color: #333; font-size: 13px; min-width: 140px;")
        control_panel_opacity_layout.addWidget(control_panel_opacity_label)
        
        self.control_panel_opacity_slider = QSlider(Qt.Horizontal)
        self.control_panel_opacity_slider.setRange(0, 100)
        # 默认值设为90%
        self.control_panel_opacity_slider.setValue(95)
        self.control_panel_opacity_slider.valueChanged.connect(self.change_control_panel_opacity)
        self.control_panel_opacity_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 12px;
                background: #e0e0e0;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                width: 17px;
                height: 24px;
                background: #4CAF50;
                border: 1px solid #45a049;
                margin: -6px 0;
            }
        """)
        self.control_panel_opacity_slider.setMinimumWidth(300)
        control_panel_opacity_layout.addWidget(self.control_panel_opacity_slider)
        
        self.control_panel_opacity_value_label = QLabel("95%")
        self.control_panel_opacity_value_label.setStyleSheet("color: #4CAF50; font-weight: bold; min-width: 35px; font-size: 13px;")
        control_panel_opacity_layout.addWidget(self.control_panel_opacity_value_label)
        basic_layout.addLayout(control_panel_opacity_layout)
        

        
        self.autostart_checkbox = QCheckBox("开机自启动")
        self.autostart_checkbox.setChecked(self.autostart_enabled)
        self.autostart_checkbox.stateChanged.connect(self.toggle_autostart)
        self.autostart_checkbox.setStyleSheet("color: #333; font-size: 13px;")
        basic_layout.addWidget(self.autostart_checkbox)

        
        group_basic.setLayout(basic_layout)
        layout.addWidget(group_basic)
        
        group_animation = QGroupBox("动画设置")
        animation_layout = QVBoxLayout()
        
        rotation_layout = QHBoxLayout()
        rotation_label = QLabel("转速 (0-8圈/秒):")
        rotation_label.setStyleSheet("color: #333; font-size: 13px; min-width: 126px;")
        rotation_layout.addWidget(rotation_label)
        
        self.rotation_slider = QSlider(Qt.Horizontal)
        self.rotation_slider.setRange(0, 800) # 0-8圈/秒
        self.rotation_slider.setSingleStep(20) # 0.2圈/秒
        self.rotation_slider.setValue(50) # 默认值是0.5圈/秒
        self.rotation_slider.valueChanged.connect(self.change_rotation_speed)
        self.rotation_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 12px;
                background: #e0e0e0;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                width: 17px;
                height: 24px;
                background: #4CAF50;
                border: 1px solid #45a049;
                margin: -6px 0;
            }
        """)
        self.rotation_slider.setMinimumWidth(350)
        rotation_layout.addWidget(self.rotation_slider)
        
        self.rotation_value_label = QLabel("0.5圈/秒")
        self.rotation_value_label.setStyleSheet("color: #4CAF50; font-weight: bold; min-width: 70px; font-size: 13px;")
        rotation_layout.addWidget(self.rotation_value_label)
        animation_layout.addLayout(rotation_layout)
        
        panel_effect_layout = QHBoxLayout()
        
        self.panel_hover_effect_checkbox = QCheckBox("开启面板特效")
        self.panel_hover_effect_checkbox.setChecked(self.panel_hover_effect)
        self.panel_hover_effect_checkbox.stateChanged.connect(self.toggle_panel_hover_effect)
        self.panel_hover_effect_checkbox.setStyleSheet("color: #333; font-size: 13px;")
        panel_effect_layout.addWidget(self.panel_hover_effect_checkbox)
        
        delay_label = QLabel("延迟时间 (0-6秒):")
        delay_label.setStyleSheet("color: #333; font-size: 13px; min-width: 126px;")
        panel_effect_layout.addWidget(delay_label)
        
        self.delay_slider = QSlider(Qt.Horizontal)
        self.delay_slider.setRange(0, 6000)
        self.delay_slider.setSingleStep(100)
        self.delay_slider.setValue(self.panel_hover_delay)
        self.delay_slider.valueChanged.connect(self.change_panel_hover_delay)
        self.delay_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 12px;
                background: #e0e0e0;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                width: 17px;
                height: 24px;
                background: #4CAF50;
                border: 1px solid #45a049;
                margin: -6px 0;
            }
        """)
        self.delay_slider.setMinimumWidth(200)
        panel_effect_layout.addWidget(self.delay_slider)
        
        self.delay_value_label = QLabel(f"{self.panel_hover_delay/1000:.1f}秒")
        self.delay_value_label.setStyleSheet("color: #4CAF50; font-weight: bold; min-width: 70px; font-size: 13px;")
        panel_effect_layout.addWidget(self.delay_value_label)
        
        animation_layout.addLayout(panel_effect_layout)
        
        group_animation.setLayout(animation_layout)
        layout.addWidget(group_animation)
        
        group_effects = QGroupBox("特效设置")
        effects_layout = QVBoxLayout()
        
        self.effects_enabled = True
        self.effects_checkbox = QCheckBox("启用点击特效")
        self.effects_checkbox.setChecked(self.effects_enabled)
        self.effects_checkbox.stateChanged.connect(self.toggle_effects)
        self.effects_checkbox.setStyleSheet("color: #333; font-size: 13px;")
        effects_layout.addWidget(self.effects_checkbox)
        
        effect_type_layout = QHBoxLayout()
        effect_type_label = QLabel("特效类型:")
        effect_type_label.setStyleSheet("color: #333; font-size: 13px; min-width: 84px;")
        effect_type_layout.addWidget(effect_type_label)
        
        self.effect_type_combo = QComboBox()
        for effect_name in self.EFFECT_TYPES.keys():
            self.effect_type_combo.addItem(effect_name)
        self.effect_type_combo.setCurrentText("Golden Aura")
        self.effect_type_combo.currentTextChanged.connect(self.change_effect_type)
        self.effect_type_combo.setStyleSheet("color: #333; font-size: 13px; min-width: 105px;")
        effect_type_layout.addWidget(self.effect_type_combo)
        effects_layout.addLayout(effect_type_layout)
        
        group_effects.setLayout(effects_layout)
        layout.addWidget(group_effects)
        
        group_display_startup = QGroupBox("Tai Chi Display and Startup Settings")
        display_startup_layout = QVBoxLayout()
        
        self.topmost_checkbox = QCheckBox("Keep Tai Chi Window on Top")
        self.topmost_checkbox.setChecked(True)
        self.topmost_checkbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.topmost_checkbox.stateChanged.connect(self.toggle_topmost)
        display_startup_layout.addWidget(self.topmost_checkbox)
        
        self.autostart_checkbox_windows = QCheckBox("开启软件开机自启动")
        self.autostart_checkbox_windows.setChecked(self.autostart_enabled)
        self.autostart_checkbox_windows.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.autostart_checkbox_windows.stateChanged.connect(self.toggle_autostart)
        display_startup_layout.addWidget(self.autostart_checkbox_windows)
        
        memory_clean_layout = QHBoxLayout()
        self.auto_clean_memory_checkbox = QCheckBox("定期清理软件运行内存")
        self.auto_clean_memory_checkbox.setChecked(self.auto_clean_memory)
        self.auto_clean_memory_checkbox.stateChanged.connect(self.toggle_auto_clean_memory)
        self.auto_clean_memory_checkbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        memory_clean_layout.addWidget(self.auto_clean_memory_checkbox)
        
        memory_interval_label = QLabel("间隔(分钟):")
        memory_interval_label.setStyleSheet("color: #333; font-size: 13px;")
        memory_clean_layout.addWidget(memory_interval_label)
        
        self.memory_interval_spinbox = QSpinBox()
        self.memory_interval_spinbox.setRange(10, 120)
        self.memory_interval_spinbox.setValue(30)
        self.memory_interval_spinbox.setSuffix(" 分钟")
        self.memory_interval_spinbox.setStyleSheet("color: #333; font-size: 13px;")
        self.memory_interval_spinbox.valueChanged.connect(self.change_memory_clean_interval)
        memory_clean_layout.addWidget(self.memory_interval_spinbox)
        
        memory_clean_layout.addStretch()
        display_startup_layout.addLayout(memory_clean_layout)
        

        
        group_display_startup.setLayout(display_startup_layout)
        layout.addWidget(group_display_startup)
        
        group_info = QGroupBox("系统信息")
        info_layout = QVBoxLayout()
        
        runtime_cpu_layout = QHBoxLayout()
        self.runtime_label = QLabel("Tai Chi Runtime: Calculating...")
        self.runtime_label.setStyleSheet("color: #333; font-size: 13px;")
        runtime_cpu_layout.addWidget(self.runtime_label)
        
        self.cpu_label = QLabel("CPU使用率: 计算中...")
        self.cpu_label.setStyleSheet("color: #333; font-size: 13px;")
        runtime_cpu_layout.addWidget(self.cpu_label)
        
        info_layout.addLayout(runtime_cpu_layout)
        
        memory_disk_layout = QHBoxLayout()
        self.memory_label = QLabel("内存使用: 计算中...")
        self.memory_label.setStyleSheet("color: #333; font-size: 13px;")
        memory_disk_layout.addWidget(self.memory_label)
        
        self.disk_label = QLabel("磁盘使用: 计算中...")
        self.disk_label.setStyleSheet("color: #333; font-size: 13px;")
        memory_disk_layout.addWidget(self.disk_label)
        
        info_layout.addLayout(memory_disk_layout)
        
        speed_layout = QHBoxLayout()
        
        self.download_speed_label = QLabel("下载速度: 计算中...")
        self.download_speed_label.setStyleSheet("color: #333; font-size: 13px;")
        speed_layout.addWidget(self.download_speed_label)
        
        self.upload_speed_label = QLabel("上传速度: 计算中...")
        self.upload_speed_label.setStyleSheet("color: #333; font-size: 13px;")
        speed_layout.addWidget(self.upload_speed_label)
        
        info_layout.addLayout(speed_layout)
        
        traffic_layout = QHBoxLayout()
        
        self.hourly_download_label = QLabel("1小时下载流量: 计算中...")
        self.hourly_download_label.setStyleSheet("color: #333; font-size: 13px;")
        traffic_layout.addWidget(self.hourly_download_label)
        
        self.hourly_upload_label = QLabel("1小时上传流量: 计算中...")
        self.hourly_upload_label.setStyleSheet("color: #333; font-size: 13px;")
        traffic_layout.addWidget(self.hourly_upload_label)
        
        info_layout.addLayout(traffic_layout)
        
        boot_shutdown_layout = QHBoxLayout()
        self.boot_time_label = QLabel("本次开机时间: 计算中...")
        self.boot_time_label.setStyleSheet("color: #333; font-size: 13px;")
        boot_shutdown_layout.addWidget(self.boot_time_label)
        
        self.daily_traffic_label = QLabel("今日已使用总流量: 计算中...")
        self.daily_traffic_label.setStyleSheet("color: #333; font-size: 13px;")
        boot_shutdown_layout.addWidget(self.daily_traffic_label)
        
        info_layout.addLayout(boot_shutdown_layout)
        

        
        group_info.setLayout(info_layout)
        layout.addWidget(group_info)
        
        reset_btn = QPushButton("Restore Default Settings")
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #E65100;
            }
        """)
        reset_btn.clicked.connect(self.reset_to_default_settings)
        layout.addWidget(reset_btn)
        
        backup_restore_layout = QHBoxLayout()
        
        backup_btn = QPushButton("Backup Settings")
        backup_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        backup_btn.clicked.connect(self.backup_settings)
        backup_restore_layout.addWidget(backup_btn)
        
        restore_btn = QPushButton("Restore Settings")
        restore_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 5px 20px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        restore_btn.clicked.connect(self.restore_settings)
        backup_restore_layout.addWidget(restore_btn)
        
        layout.addLayout(backup_restore_layout)
        
        layout.addStretch()
        settings_tab.setLayout(layout)
        self.tab_widget.addTab(settings_tab, "Tai Chi Settings")
        
    def create_functions_tab(self):
        functions_tab = QWidget()
        layout = QVBoxLayout()
        
        layout.addStretch()
        functions_tab.setLayout(layout)
        self.tab_widget.addTab(functions_tab, "功能")
        
    def create_quick_launch_tab(self):
        quick_launch_tab = QWidget()
        quick_launch_tab.setStyleSheet("""
            QWidget {
                background-color: #F5F5F5;
            }
        """)
        layout = QVBoxLayout()
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(350)
        
        self.quick_launch_container = QWidget()
        self.quick_launch_container.setStyleSheet("""
            QWidget {
                background-color: #F5F5F5;
            }
        """)
        self.quick_launch_layout = QGridLayout()
        self.quick_launch_layout.setSpacing(7)
        
        self.quick_launch_container.setLayout(self.quick_launch_layout)
        scroll.setWidget(self.quick_launch_container)
        layout.addWidget(scroll)
        
        class DropZone(QLabel):
            def __init__(self, parent_window, parent=None):
                super().__init__(parent)
                self.parent_window = parent_window
                self.setAlignment(Qt.AlignCenter)
                self.setAcceptDrops(True)
                self.setStyleSheet("""
                    QLabel {
                        background-color: #E3F2FD;
                        color: #1976D2;
                        border: 2px dashed #2196F3;
                        border-radius: 8px;
                        padding: 14px;
                        font-size: 16px;
                        font-weight: bold;
                    }
                """)
                self.setMinimumHeight(56)
                self.setText("拖拽程序/文件/快捷方式到这里添加")
            
            def dragEnterEvent(self, event):
                if event.mimeData().hasUrls():
                    event.acceptProposedAction()
                    self.setStyleSheet("""
                        QLabel {
                            background-color: #BBDEFB;
                            color: #0D47A1;
                            border: 3px dashed #1976D2;
                            border-radius: 8px;
                            padding: 14px;
                            font-size: 16px;
                            font-weight: bold;
                        }
                    """)
                else:
                    event.ignore()
            
            def dragLeaveEvent(self, event):
                self.setStyleSheet("""
                    QLabel {
                        background-color: #E3F2FD;
                        color: #1976D2;
                        border: 2px dashed #2196F3;
                        border-radius: 8px;
                        padding: 14px;
                        font-size: 16px;
                        font-weight: bold;
                    }
                """)
            
            def dropEvent(self, event):
                if event.mimeData().hasUrls():
                    urls = event.mimeData().urls()
                    for url in urls:
                        if url.isLocalFile():
                            file_path = url.toLocalFile()
                            self.parent_window.add_quick_launch_app(file_path)
                    event.acceptProposedAction()
                    self.setStyleSheet("""
                        QLabel {
                            background-color: #E3F2FD;
                            color: #1976D2;
                            border: 2px dashed #2196F3;
                            border-radius: 8px;
                            padding: 14px;
                            font-size: 16px;
                            font-weight: bold;
                        }
                    """)
                else:
                    event.ignore()
        
        drop_zone_widget = DropZone(self)
        layout.addWidget(drop_zone_widget)
        
        quick_launch_tab.setLayout(layout)
        self.tab_widget.addTab(quick_launch_tab, "快速启动")
        
        self.load_quick_launch_apps()
    
    def load_quick_launch_apps(self):
        config_file = os.path.join(self.data_dir, "quick_launch.json")
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    self.quick_launch_apps = json.load(f)
            except Exception as e:
                print(f"加载快速启动应用失败: {e}")
                self.quick_launch_apps = []
        
        self.refresh_quick_launch_buttons()
    
    def save_quick_launch_apps(self):
        config_file = os.path.join(self.data_dir, "quick_launch.json")
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(self.quick_launch_apps, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存快速启动应用失败: {e}")
    
    def refresh_quick_launch_buttons(self):
        for btn in self.quick_launch_buttons:
            btn.deleteLater()
        self.quick_launch_buttons.clear()
        
        for i, app in enumerate(self.quick_launch_apps):
            btn = QuickLaunchButton(app['name'], app['path'], self)
            btn.clicked.connect(lambda checked, path=app['path']: self.launch_app(path))
            row = i // 6
            col = i % 6
            self.quick_launch_layout.addWidget(btn, row, col)
            self.quick_launch_buttons.append(btn)
    
    def add_quick_launch_app(self, file_path):
        if os.path.exists(file_path):
            file_name = os.path.basename(file_path)
            name, ext = os.path.splitext(file_name)
            
            if ext.lower() == '.lnk':
                try:
                    import win32com.client
                    shell = win32com.client.Dispatch("WScript.Shell")
                    shortcut = shell.CreateShortCut(file_path)
                    target_path = shortcut.Targetpath
                    if target_path:
                        file_path = target_path
                        file_name = os.path.basename(file_path)
                        name, ext = os.path.splitext(file_name)
                except:
                    pass
            
            app = {
                'name': name,
                'path': file_path
            }
            self.quick_launch_apps.append(app)
            self.save_quick_launch_apps()
            self.refresh_quick_launch_buttons()
    
    def remove_app(self, button):
        for i, app in enumerate(self.quick_launch_apps):
            if app['path'] == button.app_path:
                self.quick_launch_apps.pop(i)
                break
        self.save_quick_launch_apps()
        self.refresh_quick_launch_buttons()
    
    def launch_app(self, path):
        try:
            if not os.path.exists(path):
                QMessageBox.warning(self, "错误", f"程序不存在:\n{path}")
                return
            
            if platform.system() == 'Windows':
                os.startfile(path)
            else:
                subprocess.Popen(path)
        except Exception as e:
            print(f"启动程序失败: {e}")
            QMessageBox.warning(self, "错误", f"无法启动程序:\n{path}\n错误: {e}")
        
    def create_windows_control_tab(self):
        windows_tab = QWidget()
        layout = QVBoxLayout()
        
        group_system = QGroupBox("系统控制")
        system_layout = QVBoxLayout()
        
        system_buttons = [
            ("任务管理器", self.open_task_manager),
            ("计算机管理", self.open_computer_management),
            ("控制面板", self.open_control_panel),
            ("命令提示符", self.open_cmd),
            ("桌面个性化", self.open_personalization),
            ("注册表编辑器", self.open_registry_editor),
            ("记事本", self.open_notepad),
            ("计算器", self.open_calculator),
            ("重启", self.restart_computer),
            ("锁定屏幕", self.lock_screen),
            ("休眠", self.sleep_computer),
            ("关机", self.shutdown_computer)
        ]
        
        button_grid = QGridLayout()
        button_grid.setSpacing(7)
        
        for i, (name, func) in enumerate(system_buttons):
            btn = QPushButton(name)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    padding: 15px;
                    border-radius: 8px;
                    font-weight: bold;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
                QPushButton:pressed {
                    background-color: #3d8b40;
                }
            """)
            btn.clicked.connect(func)
            row = i // 3
            col = i % 3
            button_grid.addWidget(btn, row, col)
        
        system_layout.addLayout(button_grid)
        group_system.setLayout(system_layout)
        layout.addWidget(group_system)
        
        group_timer = QGroupBox("定时功能")
        timer_layout = QVBoxLayout()
        
        display_off_layout = QHBoxLayout()
        self.display_off_checkbox = QCheckBox("定时关闭显示器")
        self.display_off_checkbox.setChecked(self.power_params['display_off_enabled'])
        self.display_off_checkbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.display_off_checkbox.stateChanged.connect(self.toggle_display_off)
        display_off_layout.addWidget(self.display_off_checkbox)
        
        display_off_label = QLabel("间隔(分钟):")
        display_off_label.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        display_off_layout.addWidget(display_off_label)
        
        self.display_off_spinbox = QSpinBox()
        self.display_off_spinbox.setRange(1, 60)
        self.display_off_spinbox.setValue(self.power_params['display_off_minutes'])
        self.display_off_spinbox.setSuffix(" 分钟")
        self.display_off_spinbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.display_off_spinbox.valueChanged.connect(self.change_display_off_minutes)
        display_off_layout.addWidget(self.display_off_spinbox)
        
        timer_layout.addLayout(display_off_layout)
        
        sleep_layout = QHBoxLayout()
        self.sleep_checkbox = QCheckBox("定时进入休眠")
        self.sleep_checkbox.setChecked(self.power_params['sleep_enabled'])
        self.sleep_checkbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.sleep_checkbox.stateChanged.connect(self.toggle_sleep)
        sleep_layout.addWidget(self.sleep_checkbox)
        
        sleep_label = QLabel("间隔(分钟):")
        sleep_label.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        sleep_layout.addWidget(sleep_label)
        
        self.sleep_spinbox = QSpinBox()
        self.sleep_spinbox.setRange(1, 60)
        self.sleep_spinbox.setValue(self.power_params['sleep_minutes'])
        self.sleep_spinbox.setSuffix(" 分钟")
        self.sleep_spinbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.sleep_spinbox.valueChanged.connect(self.change_sleep_minutes)
        sleep_layout.addWidget(self.sleep_spinbox)
        
        timer_layout.addLayout(sleep_layout)
        
        shutdown_layout = QHBoxLayout()
        self.shutdown_checkbox = QCheckBox("定时关机")
        self.shutdown_checkbox.setChecked(self.power_params['shutdown_enabled'])
        self.shutdown_checkbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.shutdown_checkbox.stateChanged.connect(self.toggle_shutdown)
        shutdown_layout.addWidget(self.shutdown_checkbox)
        
        shutdown_label = QLabel("间隔(分钟):")
        shutdown_label.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        shutdown_layout.addWidget(shutdown_label)
        
        self.shutdown_spinbox = QSpinBox()
        self.shutdown_spinbox.setRange(1, 120)
        self.shutdown_spinbox.setValue(self.power_params['shutdown_minutes'])
        self.shutdown_spinbox.setSuffix(" 分钟")
        self.shutdown_spinbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.shutdown_spinbox.valueChanged.connect(self.change_shutdown_minutes)
        shutdown_layout.addWidget(self.shutdown_spinbox)
        
        timer_layout.addLayout(shutdown_layout)
        
        self.prevent_sleep_checkbox = QCheckBox("阻止休眠")
        self.prevent_sleep_checkbox.setChecked(self.power_params['prevent_sleep'])
        self.prevent_sleep_checkbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.prevent_sleep_checkbox.stateChanged.connect(self.toggle_prevent_sleep)
        timer_layout.addWidget(self.prevent_sleep_checkbox)
        
        group_timer.setLayout(timer_layout)
        layout.addWidget(group_timer)
        
        group_hourly = QGroupBox("整点报时")
        hourly_layout = QVBoxLayout()
        
        enable_hourly_layout = QHBoxLayout()
        self.hourly_enabled_checkbox = QCheckBox("启用整点报时")
        self.hourly_enabled_checkbox.setStyleSheet("font-size: 13px;")
        self.hourly_enabled_checkbox.setChecked(self.health_params.get('hourly_enabled', False))
        self.hourly_enabled_checkbox.stateChanged.connect(self.toggle_hourly_chime)
        enable_hourly_layout.addWidget(self.hourly_enabled_checkbox)
        
        self.hourly_sound_checkbox = QCheckBox("播放'叮'声")
        self.hourly_sound_checkbox.setStyleSheet("font-size: 13px;")
        self.hourly_sound_checkbox.setChecked(self.health_params.get('hourly_sound', True))
        self.hourly_sound_checkbox.stateChanged.connect(self.toggle_hourly_sound)
        enable_hourly_layout.addWidget(self.hourly_sound_checkbox)
        
        self.hourly_time_label = QLabel("")
        self.hourly_time_label.setStyleSheet("font-size: 13px; color: #4CAF50; font-weight: bold;")
        enable_hourly_layout.addWidget(self.hourly_time_label)
        
        self.hourly_clock_checkbox = QCheckBox("桌面放置时钟")
        self.hourly_clock_checkbox.setStyleSheet("font-size: 13px;")
        self.hourly_clock_checkbox.setChecked(self.health_params.get('hourly_clock_enabled', False))
        self.hourly_clock_checkbox.stateChanged.connect(self.toggle_hourly_clock)
        enable_hourly_layout.addWidget(self.hourly_clock_checkbox)
        
        clock_color_label = QLabel("字体颜色:")
        clock_color_label.setStyleSheet("font-size: 13px;")
        enable_hourly_layout.addWidget(clock_color_label)
        
        self.hourly_clock_color_btn = QPushButton()
        self.hourly_clock_color_btn.setFixedSize(30, 20)
        self.hourly_clock_color_btn.setStyleSheet(f"background-color: {self.health_params.get('hourly_clock_color', '#2196F3')}; border: 1px solid #999;")
        self.hourly_clock_color_btn.clicked.connect(self.choose_hourly_clock_color)
        enable_hourly_layout.addWidget(self.hourly_clock_color_btn)
        
        clock_size_label = QLabel("字体大小:")
        clock_size_label.setStyleSheet("font-size: 13px;")
        enable_hourly_layout.addWidget(clock_size_label)
        
        self.hourly_clock_size_spinbox = QSpinBox()
        self.hourly_clock_size_spinbox.setRange(24, 72)
        self.hourly_clock_size_spinbox.setValue(self.health_params.get('hourly_clock_size', 48))
        self.hourly_clock_size_spinbox.setSuffix("px")
        self.hourly_clock_size_spinbox.setStyleSheet("font-size: 13px;")
        self.hourly_clock_size_spinbox.valueChanged.connect(self.change_hourly_clock_size)
        enable_hourly_layout.addWidget(self.hourly_clock_size_spinbox)
        
        enable_hourly_layout.addStretch()
        hourly_layout.addLayout(enable_hourly_layout)
        
        group_hourly.setLayout(hourly_layout)
        layout.addWidget(group_hourly)
        
        group_recycle = QGroupBox("回收站管理")
        recycle_layout = QVBoxLayout()
        
        recycle_settings_layout = QHBoxLayout()
        
        clean_recycle_btn = QPushButton("Clean Recycle Bin Now")
        clean_recycle_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF5722;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 2px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #E64A19;
            }
            QPushButton:pressed {
                background-color: #D84315;
            }
        """)
        clean_recycle_btn.clicked.connect(self.clean_recycle_bin)
        recycle_settings_layout.addWidget(clean_recycle_btn)
        
        self.auto_clean_checkbox = QCheckBox("定期清理回收站")
        self.auto_clean_checkbox.setChecked(self.recycle_params['auto_clean_enabled'])
        self.auto_clean_checkbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.auto_clean_checkbox.stateChanged.connect(self.toggle_auto_clean)
        recycle_settings_layout.addWidget(self.auto_clean_checkbox)
        
        interval_label = QLabel("间隔(小时):")
        interval_label.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        recycle_settings_layout.addWidget(interval_label)
        
        self.interval_spinbox = QSpinBox()
        self.interval_spinbox.setRange(5, 10)
        self.interval_spinbox.setValue(self.recycle_params['clean_interval'])
        self.interval_spinbox.setSuffix(" 小时")
        self.interval_spinbox.setStyleSheet("color: #333; font-size: 13px; font-weight: bold;")
        self.interval_spinbox.valueChanged.connect(self.change_clean_interval)
        recycle_settings_layout.addWidget(self.interval_spinbox)
        
        recycle_settings_layout.addStretch()
        recycle_layout.addLayout(recycle_settings_layout)
        
        group_recycle.setLayout(recycle_layout)
        layout.addWidget(group_recycle)
        
        group_eyenurse = QGroupBox("眼睛护士")
        eyenurse_layout = QVBoxLayout()
        
        enable_eyenurse_layout = QHBoxLayout()
        self.eyenurse_enabled_checkbox = QCheckBox("启用眼睛护士")
        self.eyenurse_enabled_checkbox.setStyleSheet("font-size: 13px;")
        self.eyenurse_enabled_checkbox.setChecked(self.health_params['eyenurse_enabled'])
        self.eyenurse_enabled_checkbox.stateChanged.connect(self.toggle_eyenurse)
        enable_eyenurse_layout.addWidget(self.eyenurse_enabled_checkbox)
        eyenurse_layout.addLayout(enable_eyenurse_layout)
        
        interval_layout = QHBoxLayout()
        interval_label = QLabel("提醒间隔 (2-60分钟):")
        interval_label.setStyleSheet("color: #333; font-size: 13px; min-width: 110px;")
        interval_layout.addWidget(interval_label)
        
        self.eyenurse_interval_spinbox = QSpinBox()
        self.eyenurse_interval_spinbox.setRange(2, 60)
        self.eyenurse_interval_spinbox.setValue(self.health_params['eyenurse_interval'])
        self.eyenurse_interval_spinbox.setStyleSheet("font-size: 13px;")
        self.eyenurse_interval_spinbox.valueChanged.connect(self.change_eyenurse_interval)
        interval_layout.addWidget(self.eyenurse_interval_spinbox)
        
        interval_layout.addWidget(QLabel("分钟"))
        interval_layout.itemAt(interval_layout.count() - 1).widget().setStyleSheet("font-size: 13px; color: #333;")
        
        eyenurse_layout.addLayout(interval_layout)
        
        break_duration_layout = QHBoxLayout()
        break_duration_label = QLabel("休息时长 (1-10分钟):")
        break_duration_label.setStyleSheet("color: #333; font-size: 13px; min-width: 110px;")
        break_duration_layout.addWidget(break_duration_label)
        
        self.eyenurse_break_spinbox = QSpinBox()
        self.eyenurse_break_spinbox.setRange(1, 10)
        self.eyenurse_break_spinbox.setValue(self.health_params['eyenurse_break_minutes'])
        self.eyenurse_break_spinbox.setStyleSheet("font-size: 13px;")
        self.eyenurse_break_spinbox.valueChanged.connect(self.change_eyenurse_break_duration)
        break_duration_layout.addWidget(self.eyenurse_break_spinbox)
        
        break_duration_layout.addWidget(QLabel("分钟"))
        break_duration_layout.itemAt(break_duration_layout.count() - 1).widget().setStyleSheet("font-size: 13px; color: #333;")
        
        eyenurse_layout.addLayout(break_duration_layout)
        
        group_eyenurse.setLayout(eyenurse_layout)
        layout.addWidget(group_eyenurse)
        
        layout.addStretch()
        windows_tab.setLayout(layout)
        self.tab_widget.addTab(windows_tab, "电脑控制")
        
    def create_reminders_tab(self):
        reminders_tab = QWidget()
        layout = QVBoxLayout()
        
        group_reminders = QGroupBox("定时提醒")
        reminders_layout = QVBoxLayout()
        
        self.reminders_scroll = QScrollArea()
        self.reminders_scroll.setWidgetResizable(True)
        self.reminders_scroll.setMinimumHeight(266)
        self.reminders_scroll.setMaximumHeight(266)
        
        self.reminders_container = QWidget()
        self.reminders_container_layout = QVBoxLayout()
        self.reminders_container.setLayout(self.reminders_container_layout)
        self.reminders_scroll.setWidget(self.reminders_container)
        
        self.refresh_reminders_list()
        
        reminders_layout.addWidget(self.reminders_scroll)
        
        buttons_layout = QHBoxLayout()
        
        add_btn = QPushButton("Add Reminder")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        add_btn.clicked.connect(self.add_reminder)
        buttons_layout.addWidget(add_btn)
        
        export_btn = QPushButton("Export Records")
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        export_btn.clicked.connect(self.export_reminder_logs)
        buttons_layout.addWidget(export_btn)
        
        popup_btn = QPushButton("Popup Display")
        popup_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #E65100;
            }
        """)
        popup_btn.clicked.connect(self.show_reminders_popup_window)
        buttons_layout.addWidget(popup_btn)
        
        reminders_layout.addLayout(buttons_layout)
        
        group_reminders.setLayout(reminders_layout)
        layout.addWidget(group_reminders)
        
        logs_group = QGroupBox("提醒日志")
        logs_layout = QVBoxLayout()
        
        self.reminder_logs_text = QTextEdit()
        self.reminder_logs_text.setReadOnly(True)
        self.reminder_logs_text.setMaximumHeight(126)
        self.reminder_logs_text.setStyleSheet("""
            QTextEdit {
                background-color: #f5f5f5;
                border: 1px solid #ddd;
                border-radius: 2px;
                padding: 8px;
                font-size: 13px;
                font-family: 'Microsoft YaHei';
            }
        """)
        logs_layout.addWidget(self.reminder_logs_text)
        
        logs_group.setLayout(logs_layout)
        layout.addWidget(logs_group)
        
        # 添加番茄钟模块
        pomodoro_group = QGroupBox("番茄钟")
        pomodoro_layout = QVBoxLayout()
        pomodoro_layout.setSpacing(5)
        pomodoro_layout.setContentsMargins(6, 6, 6, 6)
        
        timer_layout = QVBoxLayout()
        timer_layout.setSpacing(3)
        timer_layout.setAlignment(Qt.AlignCenter)
        
        self.pomodoro_timer_label = QLabel("25:00")
        self.pomodoro_timer_label.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: bold;
                color: #4CAF50;
                background-color: #f9f9f9;
                border: 1px solid #4CAF50;
                border-radius: 2px;
                padding: 8px 20px;
                min-width: 70px;
                max-width: 100px;
            }
        """)
        self.pomodoro_timer_label.setAlignment(Qt.AlignCenter)
        timer_layout.addWidget(self.pomodoro_timer_label)
        
        pomodoro_layout.addLayout(timer_layout)
        
        timer_info_layout = QHBoxLayout()
        timer_info_layout.setSpacing(10)
        
        sessions_label = QLabel("已完成个数:")
        sessions_label.setStyleSheet("font-size: 13px; color: #333;")
        timer_info_layout.addWidget(sessions_label)
        
        self.pomodoro_sessions_label = QLabel("0")
        self.pomodoro_sessions_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                font-weight: bold;
                color: #4CAF50;
                padding: 2px 6px;
                background-color: #e8f5e9;
                border-radius: 2px;
            }
        """)
        timer_info_layout.addWidget(self.pomodoro_sessions_label)
        
        self.pomodoro_status_label = QLabel("准备开始")
        self.pomodoro_status_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                color: #666;
                font-weight: bold;
                padding: 1px;
            }
        """)
        self.pomodoro_status_label.setAlignment(Qt.AlignCenter)
        timer_info_layout.addWidget(self.pomodoro_status_label)
        
        timer_info_layout.addStretch()
        pomodoro_layout.addLayout(timer_info_layout)
        
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(8)
        
        self.pomodoro_start_btn = QPushButton("Start")
        self.pomodoro_start_btn.setFixedSize(56, 25)
        self.pomodoro_start_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        self.pomodoro_start_btn.clicked.connect(self.start_pomodoro)
        controls_layout.addWidget(self.pomodoro_start_btn)
        
        self.pomodoro_pause_btn = QPushButton("Pause")
        self.pomodoro_pause_btn.setFixedSize(56, 25)
        self.pomodoro_pause_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 2px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #EF6C00;
            }
        """)
        self.pomodoro_pause_btn.clicked.connect(self.pause_pomodoro)
        self.pomodoro_pause_btn.setEnabled(False)
        controls_layout.addWidget(self.pomodoro_pause_btn)
        
        self.pomodoro_reset_btn = QPushButton("Reset")
        self.pomodoro_reset_btn.setFixedSize(56, 25)
        self.pomodoro_reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 2px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QPushButton:pressed {
                background-color: #b71c1c;
            }
        """)
        self.pomodoro_reset_btn.clicked.connect(self.reset_pomodoro)
        controls_layout.addWidget(self.pomodoro_reset_btn)
        
        pomodoro_layout.addLayout(controls_layout)
        
        settings_layout = QHBoxLayout()
        settings_layout.setSpacing(10)
        
        work_label = QLabel("工作:")
        work_label.setStyleSheet("font-size: 13px; color: #333;")
        settings_layout.addWidget(work_label)
        
        self.pomodoro_work_spinbox = QSpinBox()
        self.pomodoro_work_spinbox.setRange(0, 60)
        self.pomodoro_work_spinbox.setValue(self.pomodoro_params['work_minutes'])
        self.pomodoro_work_spinbox.setSuffix("分")
        self.pomodoro_work_spinbox.setFixedWidth(55)
        self.pomodoro_work_spinbox.setStyleSheet("""
            QSpinBox {
                border: 1px solid #ddd;
                border-radius: 2px;
                padding: 1px 3px;
                font-size: 13px;
                background-color: white;
            }
            QSpinBox:focus {
                border: 1px solid #4CAF50;
            }
        """)
        self.pomodoro_work_spinbox.valueChanged.connect(self.change_pomodoro_work)
        settings_layout.addWidget(self.pomodoro_work_spinbox)
        
        break_label = QLabel("休息:")
        break_label.setStyleSheet("font-size: 13px; color: #333;")
        settings_layout.addWidget(break_label)
        
        self.pomodoro_break_spinbox = QSpinBox()
        self.pomodoro_break_spinbox.setRange(0, 30)
        self.pomodoro_break_spinbox.setValue(self.pomodoro_params['break_minutes'])
        self.pomodoro_break_spinbox.setSuffix("分")
        self.pomodoro_break_spinbox.setFixedWidth(55)
        self.pomodoro_break_spinbox.setStyleSheet("""
            QSpinBox {
                border: 1px solid #ddd;
                border-radius: 2px;
                padding: 1px 3px;
                font-size: 13px;
                background-color: white;
            }
            QSpinBox:focus {
                border: 1px solid #4CAF50;
            }
        """)
        self.pomodoro_break_spinbox.valueChanged.connect(self.change_pomodoro_break)
        settings_layout.addWidget(self.pomodoro_break_spinbox)
        
        long_break_label = QLabel("长期休息:")
        long_break_label.setStyleSheet("font-size: 13px; color: #333;")
        settings_layout.addWidget(long_break_label)
        
        self.pomodoro_long_break_spinbox = QSpinBox()
        self.pomodoro_long_break_spinbox.setRange(0, 60)
        self.pomodoro_long_break_spinbox.setValue(self.pomodoro_params['long_break_minutes'])
        self.pomodoro_long_break_spinbox.setSuffix("分")
        self.pomodoro_long_break_spinbox.setFixedWidth(55)
        self.pomodoro_long_break_spinbox.setStyleSheet("""
            QSpinBox {
                border: 1px solid #ddd;
                border-radius: 2px;
                padding: 1px 3px;
                font-size: 13px;
                background-color: white;
            }
            QSpinBox:focus {
                border: 1px solid #4CAF50;
            }
        """)
        self.pomodoro_long_break_spinbox.valueChanged.connect(self.change_pomodoro_long_break)
        settings_layout.addWidget(self.pomodoro_long_break_spinbox)
        
        pomodoro_layout.addLayout(settings_layout)
        
        pomodoro_group.setLayout(pomodoro_layout)
        layout.addWidget(pomodoro_group)
        
        hint_label = QLabel("提示：提醒会在电脑右下角弹窗出现，在系统>通知中1-开启taiji所有权限；2-关闭 请勿打扰")
        hint_label.setStyleSheet("color: #999; font-size: 12px; font-style: italic;")
        layout.addWidget(hint_label)
        
        layout.addStretch()
        reminders_tab.setLayout(layout)
        self.tab_widget.addTab(reminders_tab, "定时提醒")
    
    def refresh_reminders_list(self):
        for i in reversed(range(self.reminders_container_layout.count())):
            item = self.reminders_container_layout.itemAt(i)
            if item:
                widget = item.widget()
                if widget:
                    widget.deleteLater()
        
        for i, reminder in enumerate(self.reminders):
            reminder_widget = self.create_reminder_widget(i, reminder)
            self.reminders_container_layout.addWidget(reminder_widget)
    
    def create_reminder_widget(self, index, reminder):
        widget = QWidget()
        layout = QHBoxLayout()
        
        content_edit = QLineEdit()
        content_edit.setText(reminder['content'])
        content_edit.setPlaceholderText("提醒内容")
        content_edit.setStyleSheet("padding: 3px; border: 1px solid #ddd; border-radius: 2px;")
        content_edit.textChanged.connect(lambda text, idx=index: self.update_reminder_content(idx, text))
        layout.addWidget(content_edit, 3)
        
        time_combo = QComboBox()
        time_combo.addItems([
            "1分钟", "5分钟", "10分钟", "15分钟", "30分钟", 
            "1小时", "2小时", "3小时", "6小时", "12小时",
            "1天", "2天", "3天", "5天", "1周"
        ])
        time_values = [1, 5, 10, 15, 30, 60, 120, 180, 360, 720, 1440, 2880, 4320, 7200, 10080]
        
        current_index = 0
        for j, val in enumerate(time_values):
            if val == reminder['interval_minutes']:
                current_index = j
                break
        time_combo.setCurrentIndex(current_index)
        time_combo.currentIndexChanged.connect(lambda idx, r_index=index: self.update_reminder_time(r_index, time_values[idx]))
        layout.addWidget(time_combo, 1)
        
        enabled_checkbox = QCheckBox("启用")
        enabled_checkbox.setChecked(reminder['enabled'])
        enabled_checkbox.setStyleSheet("color: #333;")
        enabled_checkbox.stateChanged.connect(lambda state, idx=index: self.toggle_reminder_enabled(idx, state))
        layout.addWidget(enabled_checkbox)
        
        delete_btn = QPushButton("Delete")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 4px 7px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QPushButton:pressed {
                background-color: #b71c1c;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_reminder(index))
        layout.addWidget(delete_btn)
        
        if reminder.get('triggered', False):
            widget.setStyleSheet("""
                QWidget {
                    background-color: #2196F3;
                    border-radius: 2px;
                    padding: 3px;
                }
            """)
        
        widget.setLayout(layout)
        return widget
    
    def add_reminder(self):
        if len(self.reminders) >= 6:
            self.tray_icon.showMessage("提示", "最多只能添加6条提醒", QSystemTrayIcon.Warning, 10000)
            return
        
        new_reminder = {
            'content': '',
            'interval_minutes': 60,
            'enabled': True
        }
        self.reminders.append(new_reminder)
        self.save_reminders()
        self.refresh_reminders_list()
        self.start_reminder_timer(len(self.reminders) - 1)
    
    def add_note(self):
        new_note = {
            'content': '',
            'created_time': time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.notes.append(new_note)
        self.save_notes()
        
        log_time = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{log_time}] 记录: 新增随手记录"
        self.notes_logs.append(log_entry)
        self.update_notes_logs_display()
        
        self.refresh_notes_list(None)
    
    def refresh_notes_list(self, filter_date=None):
        if hasattr(self, 'stats_all_btn'):
            self.update_stats_buttons()
        
        for i in reversed(range(self.notes_container_layout.count())):
            widget = self.notes_container_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        for i, note in enumerate(self.notes):
            note_date = note.get('created_time', '').split(' ')[0]
            
            if filter_date is not None and note_date != filter_date:
                continue
            
            note_widget = QWidget()
            note_layout = QVBoxLayout()
            note_layout.setSpacing(2)  # 减小垂直布局间距
            note_layout.setContentsMargins(0, 0, 0, 0)  # 减小边距
            
            header_layout = QHBoxLayout()
            header_layout.setSpacing(4)  # 减小水平布局间距
            header_layout.setContentsMargins(0, 0, 0, 0)  # 减小边距
            
            time_label = QLabel(note.get('created_time', ''))
            time_label.setStyleSheet("color: #999; font-size: 11px;")  # 减小字体大小
            header_layout.addWidget(time_label)
            header_layout.addStretch()
            
            view_btn = QPushButton("View")
            view_btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    border: none;
                    border-radius: 2px;
                    padding: 2px 6px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #1976D2;
                }
            """)
            view_btn.clicked.connect(lambda checked, idx=i: self.view_note(idx))
            header_layout.addWidget(view_btn)
            
            delete_btn = QPushButton("Delete")
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f44336;
                    color: white;
                    border: none;
                    border-radius: 2px;
                    padding: 2px 6px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #d32f2f;
                }
            """)
            delete_btn.clicked.connect(lambda checked, idx=i: self.delete_note(idx))
            header_layout.addWidget(delete_btn)
            
            note_layout.addLayout(header_layout)
            
            content_edit = QTextEdit()
            content_edit.setPlainText(note.get('content', ''))
            content_edit.setMaximumHeight(40)  # 减小最大高度
            content_edit.setStyleSheet("""
                QTextEdit {
                    border: 1px solid #e0e0e0;
                    border-radius: 2px;
                    padding: 2px;
                    font-size: 12px;
                }
            """)
            content_edit.textChanged.connect(lambda idx=i, edit=content_edit: self.update_note(idx, edit.toPlainText()))
            note_layout.addWidget(content_edit)
            
            note_widget.setLayout(note_layout)
            self.notes_container_layout.addWidget(note_widget)
    
    def update_stats_buttons(self):
        today = time.strftime("%Y-%m-%d")
        yesterday = time.strftime("%Y-%m-%d", time.localtime(time.time() - 86400))
        day_before_yesterday = time.strftime("%Y-%m-%d", time.localtime(time.time() - 172800))
        
        all_count = len(self.notes)
        today_count = 0
        yesterday_count = 0
        day_before_yesterday_count = 0
        
        for note in self.notes:
            note_date = note.get('created_time', '').split(' ')[0]
            if note_date == today:
                today_count += 1
            elif note_date == yesterday:
                yesterday_count += 1
            elif note_date == day_before_yesterday:
                day_before_yesterday_count += 1
        
        self.stats_all_btn.setText(f"全部 ({all_count})")
        self.stats_day_before_yesterday_btn.setText(f"前天 ({day_before_yesterday_count})")
        self.stats_yesterday_btn.setText(f"昨天 ({yesterday_count})")
        self.stats_today_btn.setText(f"今天 ({today_count})")
    
    def filter_notes_by_date(self, index):
        today = time.strftime("%Y-%m-%d")
        yesterday = time.strftime("%Y-%m-%d", time.localtime(time.time() - 86400))
        day_before_yesterday = time.strftime("%Y-%m-%d", time.localtime(time.time() - 172800))
        
        filter_date = None
        if index == 0:
            filter_date = today
        elif index == 1:
            filter_date = yesterday
        elif index == 2:
            filter_date = day_before_yesterday
        elif index == 3:
            filter_date = None
        
        self.refresh_notes_list(filter_date)
    
    def search_notes(self):
        # 获取三个关键词
        keyword1 = self.search_keyword1.text().strip()
        keyword2 = self.search_keyword2.text().strip()
        keyword3 = self.search_keyword3.text().strip()
        
        # 保存原始记录（如果还没有保存）
        if not hasattr(self, 'original_notes'):
            self.original_notes = self.notes.copy()
        
        # 过滤出包含所有非空关键词的记录
        filtered_notes = []
        # 始终从原始记录中搜索，确保不会丢失数据
        search_source = self.original_notes if hasattr(self, 'original_notes') else self.notes
        for note in search_source:
            content = note.get('content', '')
            # 检查是否包含所有非空关键词
            match = True
            if keyword1 and keyword1 not in content:
                match = False
            if keyword2 and keyword2 not in content:
                match = False
            if keyword3 and keyword3 not in content:
                match = False
            if match:
                filtered_notes.append(note)
        
        # 更新搜索结果显示
        result_count = len(filtered_notes)
        self.search_result_label.setText(f"搜索结果: {result_count} 条")
        
        # 显示搜索结果
        if filtered_notes:
            # 使用过滤后的notes
            self.notes = filtered_notes
            self.refresh_notes_list(None)
            self.tray_icon.showMessage("搜索结果", f"找到 {result_count} 条匹配记录", QSystemTrayIcon.Information, 3000)
        else:
            self.tray_icon.showMessage("搜索结果", "没有找到匹配的记录", QSystemTrayIcon.Warning, 3000)
    
    def reset_search(self):
        # 清空关键词输入
        self.search_keyword1.clear()
        self.search_keyword2.clear()
        self.search_keyword3.clear()
        
        # 更新搜索结果显示
        self.search_result_label.setText("搜索结果: 0 条")
        
        # 恢复到搜索前的状态
        if hasattr(self, 'original_notes'):
            # 如果有原始记录，恢复它
            self.notes = self.original_notes.copy()
            # 清除original_notes，避免下次复位时使用旧数据
            delattr(self, 'original_notes')
        # 如果没有原始记录，保持当前记录不变
        
        # 刷新列表，显示所有记录
        self.refresh_notes_list(None)
        self.tray_icon.showMessage("复位", "已复位搜索结果", QSystemTrayIcon.Information, 3000)
    
    def export_search_results(self):
        # 导出当前显示的记录（搜索结果或全部记录）
        if not self.notes:
            self.tray_icon.showMessage("提示", "没有可导出的记录", QSystemTrayIcon.Warning, 3000)
            return
        
        default_filename = f"搜索结果-{time.strftime('%Y%m%d-%H%M%S')}.xlsx"
        file_path, _ = QFileDialog.getSaveFileName(
            self.settings_window,
            "导出搜索结果",
            os.path.join(self.data_dir, default_filename),
            "Excel files (*.xlsx);;All files (*.*)"
        )
        
        if file_path:
            try:
                from openpyxl import Workbook
                from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
                
                wb = Workbook()
                ws = wb.active
                ws.title = "搜索结果"
                
                header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                header_font = Font(bold=True, size=12, color="FFFFFF")
                header_alignment = Alignment(horizontal="center", vertical="center")
                
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                
                # 获取检索关键词
                keyword1 = self.search_keyword1.text().strip()
                keyword2 = self.search_keyword2.text().strip()
                keyword3 = self.search_keyword3.text().strip()
                
                # 添加检索关键词行
                ws.append(["检索关键词", f"关键词1: {keyword1}", f"关键词2: {keyword2}", f"关键词3: {keyword3}"])
                for cell in ws[1]:
                    cell.fill = PatternFill(start_color="FFCC80", end_color="FFCC80", fill_type="solid")
                    cell.font = Font(bold=True, size=11, color="000000")
                    cell.alignment = Alignment(horizontal="left", vertical="center")
                    cell.border = thin_border
                
                # 添加空行
                ws.append([])
                
                # 添加表头
                ws.append(["时间", "内容"])
                for cell in ws[3]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = header_alignment
                    cell.border = thin_border
                
                for note in self.notes:
                    row = ws.max_row + 1
                    ws.append([note.get('created_time', ''), note.get('content', '')])
                    for cell in ws[row]:
                        cell.border = thin_border
                        cell.alignment = Alignment(vertical='top', wrap_text=True)
                
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if cell.value:
                                cell_str = str(cell.value)
                                chinese_chars = sum(1 for c in cell_str if '\u4e00' <= c <= '\u9fff')
                                english_chars = len(cell_str) - chinese_chars
                                length = chinese_chars * 2 + english_chars
                                if length > max_length:
                                    max_length = length
                        except:
                            pass
                    if column_letter == 'A':
                        adjusted_width = max(20, min(max_length + 2, 25))
                    else:
                        adjusted_width = max(30, min(max_length + 2, 80))
                    ws.column_dimensions[column_letter].width = adjusted_width
                
                ws.freeze_panes = 'A4'
                ws.row_dimensions[1].height = 20
                ws.row_dimensions[3].height = 25
                
                wb.save(file_path)
                self.tray_icon.showMessage("成功", "搜索结果导出成功", QSystemTrayIcon.Information, 3000)
                
                reply = QMessageBox.question(
                    self.settings_window,
                    "打开文件",
                    "搜索结果已导出成功，是否需要打开文件？",
                    QMessageBox.Yes | QMessageBox.No
                )
                
                if reply == QMessageBox.Yes:
                    if platform.system() == 'Windows':
                        os.startfile(file_path)
                    elif platform.system() == 'Darwin':
                        subprocess.run(['open', file_path])
                    else:
                        subprocess.run(['xdg-open', file_path])
            except Exception as e:
                self.tray_icon.showMessage("错误", f"导出失败: {str(e)}", QSystemTrayIcon.Error, 3000)
    
    def update_note(self, index, content):
        if index < len(self.notes):
            old_content = self.notes[index].get('content', '')
            if old_content != content:
                self.notes[index]['content'] = content
                
                if not hasattr(self, 'note_save_timer'):
                    self.note_save_timer = QTimer()
                    self.note_save_timer.setSingleShot(True)
                    self.note_save_timer.timeout.connect(self._save_notes_delayed)
                    self.pending_note_index = index
                    self.pending_note_content = content
                
                self.pending_note_index = index
                self.pending_note_content = content
                self.note_save_timer.start(1000)
    
    def _save_notes_delayed(self):
        if hasattr(self, 'pending_note_index'):
            self.save_notes()
            
            log_time = time.strftime("%Y-%m-%d %H:%M:%S")
            content = self.pending_note_content if hasattr(self, 'pending_note_content') else ''
            log_entry = f"[{log_time}] 记录: 修改随手记录 - {content[:20]}..."
            self.notes_logs.append(log_entry)
            self.update_notes_logs_display()
    
    def view_note(self, index):
        if index < len(self.notes):
            note = self.notes[index]
            dialog = ViewNoteDetailDialog(self, note, index)
            dialog.exec_()
    
    def delete_note(self, index):
        if index < len(self.notes):
            note = self.notes[index]
            self.notes.pop(index)
            self.save_notes()
            
            log_time = time.strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{log_time}] 记录: 删除随手记录 - {note.get('content', '')[:20]}..."
            self.notes_logs.append(log_entry)
            self.update_notes_logs_display()
            
            self.refresh_notes_list(None)
    
    def show_notes_popup_window(self):
        if self.notes_popup_window is None:
            self.notes_popup_window = NotesPopupWindow(self)
            self.notes_popup_window.show()
        else:
            if self.notes_popup_window.isVisible():
                self.notes_popup_window.activateWindow()
            else:
                self.notes_popup_window.show()
    
    def show_reminders_popup_window(self):
        if self.reminders_popup_window is None:
            self.reminders_popup_window = RemindersPopupWindow(self)
            self.reminders_popup_window.show()
        else:
            if self.reminders_popup_window.isVisible():
                self.reminders_popup_window.activateWindow()
            else:
                self.reminders_popup_window.show()
    
    def show_todo_popup_window(self):
        if self.todo_popup_window is None:
            self.todo_popup_window = TodoPopupWindow(self)
            self.todo_popup_window.show()
        else:
            if self.todo_popup_window.isVisible():
                self.todo_popup_window.activateWindow()
            else:
                self.todo_popup_window.show()
    
    def export_notes(self):
        if not self.notes:
            self.tray_icon.showMessage("提示", "没有可导出的记录", QSystemTrayIcon.Warning, 3000)
            return
        
        default_filename = f"随手记录-{time.strftime('%Y%m%d-%H%M%S')}.xlsx"
        file_path, _ = QFileDialog.getSaveFileName(
            self.settings_window,
            "导出随手记录",
            os.path.join(self.data_dir, default_filename),
            "Excel files (*.xlsx);;All files (*.*)"
        )
        
        if file_path:
            try:
                from openpyxl import Workbook
                from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
                
                wb = Workbook()
                ws = wb.active
                ws.title = "随手记录"
                
                header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                header_font = Font(bold=True, size=12, color="FFFFFF")
                header_alignment = Alignment(horizontal="center", vertical="center")
                
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                
                ws.append(["时间", "内容"])
                for cell in ws[1]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = header_alignment
                    cell.border = thin_border
                
                for note in self.notes:
                    row = ws.max_row + 1
                    ws.append([note.get('created_time', ''), note.get('content', '')])
                    for cell in ws[row]:
                        cell.border = thin_border
                        cell.alignment = Alignment(vertical='top', wrap_text=True)
                
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if cell.value:
                                cell_str = str(cell.value)
                                chinese_chars = sum(1 for c in cell_str if '\u4e00' <= c <= '\u9fff')
                                english_chars = len(cell_str) - chinese_chars
                                length = chinese_chars * 2 + english_chars
                                if length > max_length:
                                    max_length = length
                        except:
                            pass
                    if column_letter == 'A':
                        adjusted_width = max(20, min(max_length + 2, 25))
                    else:
                        adjusted_width = max(30, min(max_length + 2, 80))
                    ws.column_dimensions[column_letter].width = adjusted_width
                
                ws.freeze_panes = 'A2'
                ws.row_dimensions[1].height = 25
                
                wb.save(file_path)
                self.tray_icon.showMessage("成功", "记录导出成功", QSystemTrayIcon.Information, 3000)
                
                reply = QMessageBox.question(
                    self.settings_window,
                    "打开文件",
                    "记录已导出成功，是否需要打开文件？",
                    QMessageBox.Yes | QMessageBox.No
                )
                
                if reply == QMessageBox.Yes:
                    if platform.system() == 'Windows':
                        os.startfile(file_path)
                    elif platform.system() == 'Darwin':
                        subprocess.run(['open', file_path])
                    else:
                        subprocess.run(['xdg-open', file_path])
            except Exception as e:
                self.tray_icon.showMessage("错误", f"导出失败: {str(e)}", QSystemTrayIcon.Error, 3000)
    
    def save_notes_to_file(self, file_format):
        if not self.notes:
            self.tray_icon.showMessage("提示", "没有可保存的记录", QSystemTrayIcon.Warning, 3000)
            return
        
        if file_format == "json":
            default_filename = f"随手记录-{time.strftime('%Y%m%d-%H%M%S')}.json"
            file_path, _ = QFileDialog.getSaveFileName(
                self.settings_window,
                "保存为JSON",
                os.path.join(self.data_dir, default_filename),
                "JSON文件 (*.json);;所有文件 (*.*)"
            )
            
            if file_path:
                try:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(self.notes, f, ensure_ascii=False, indent=2)
                    self.tray_icon.showMessage("成功", "记录保存为JSON成功", QSystemTrayIcon.Information, 3000)
                except Exception as e:
                    self.tray_icon.showMessage("错误", f"保存失败: {str(e)}", QSystemTrayIcon.Error, 3000)
        elif file_format == "excel":
            default_filename = f"随手记录-{time.strftime('%Y%m%d-%H%M%S')}.xlsx"
            file_path, _ = QFileDialog.getSaveFileName(
                self.settings_window,
                "保存为Excel",
                os.path.join(self.data_dir, default_filename),
                "Excel files (*.xlsx);;All files (*.*)"
            )
            
            if file_path:
                try:
                    from openpyxl import Workbook
                    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
                    
                    wb = Workbook()
                    ws = wb.active
                    ws.title = "随手记录"
                    
                    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                    header_font = Font(bold=True, size=12, color="FFFFFF")
                    header_alignment = Alignment(horizontal="center", vertical="center")
                    
                    thin_border = Border(
                        left=Side(style='thin'),
                        right=Side(style='thin'),
                        top=Side(style='thin'),
                        bottom=Side(style='thin')
                    )
                    
                    ws.append(["时间", "内容"])
                    for cell in ws[1]:
                        cell.fill = header_fill
                        cell.font = header_font
                        cell.alignment = header_alignment
                        cell.border = thin_border
                    
                    for note in self.notes:
                        row = ws.max_row + 1
                        ws.append([note.get('created_time', ''), note.get('content', '')])
                        for cell in ws[row]:
                            cell.border = thin_border
                            cell.alignment = Alignment(vertical='top', wrap_text=True)
                    
                    for column in ws.columns:
                        max_length = 0
                        column_letter = column[0].column_letter
                        for cell in column:
                            try:
                                if cell.value:
                                    cell_str = str(cell.value)
                                    chinese_chars = sum(1 for c in cell_str if '\u4e00' <= c <= '\u9fff')
                                    english_chars = len(cell_str) - chinese_chars
                                    length = chinese_chars * 2 + english_chars
                                    if length > max_length:
                                        max_length = length
                            except:
                                pass
                        if column_letter == 'A':
                            adjusted_width = max(20, min(max_length + 2, 25))
                        else:
                            adjusted_width = max(30, min(max_length + 2, 80))
                        ws.column_dimensions[column_letter].width = adjusted_width
                    
                    ws.freeze_panes = 'A2'
                    ws.row_dimensions[1].height = 25
                    
                    wb.save(file_path)
                    self.tray_icon.showMessage("成功", "记录保存为Excel成功", QSystemTrayIcon.Information, 3000)
                except Exception as e:
                    self.tray_icon.showMessage("错误", f"保存失败: {str(e)}", QSystemTrayIcon.Error, 3000)
    
    def import_notes(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self.settings_window,
            "导入随手记录",
            self.data_dir,
            "Excel files (*.xlsx);;All files (*.*)"
        )
        
        if file_path:
            try:
                from openpyxl import load_workbook
                
                wb = load_workbook(file_path)
                ws = wb.active
                
                imported_notes = []
                success_count = 0
                fail_count = 0
                
                for row in ws.iter_rows(min_row=2, values_only=True):
                    if row and len(row) >= 2 and row[0] and row[1]:
                        note = {
                            'created_time': str(row[0]),
                            'content': str(row[1])
                        }
                        
                        # 检查是否与现有记录重复（通过content判断）
                        is_duplicate = False
                        for existing_note in self.notes:
                            if existing_note.get('content') == note['content']:
                                is_duplicate = True
                                fail_count += 1
                                break
                        
                        if not is_duplicate:
                            imported_notes.append(note)
                            success_count += 1
                
                if imported_notes:
                    self.notes.extend(imported_notes)
                    self.save_notes()
                    self.refresh_notes_list(None)
                    self.update_stats_buttons()
                    # 显示详细的导入统计
                    self.tray_icon.showMessage("导入完成", f"成功导入: {success_count} 条\n重复记录: {fail_count} 条", QSystemTrayIcon.Information, 3000)
                else:
                    if fail_count > 0:
                        self.tray_icon.showMessage("导入完成", f"所有记录都是重复的，未导入任何新记录", QSystemTrayIcon.Warning, 3000)
                    else:
                        self.tray_icon.showMessage("提示", "文件中没有找到有效的记录", QSystemTrayIcon.Warning, 3000)
                    
            except Exception as e:
                self.tray_icon.showMessage("错误", f"导入失败: {str(e)}", QSystemTrayIcon.Critical, 3000)
    
    def export_health_records(self):
        if not self.countdown_events and not self.habits:
            self.tray_icon.showMessage("提示", "没有可导出的健康记录", QSystemTrayIcon.Warning, 3000)
            return
        
        default_filename = f"健康记录-{time.strftime('%Y%m%d-%H%M%S')}.xlsx"
        file_path, _ = QFileDialog.getSaveFileName(
            self.settings_window,
            "导出健康记录",
            os.path.join(self.data_dir, default_filename),
            "Excel files (*.xlsx);;All files (*.*)"
        )
        
        if file_path:
            try:
                from openpyxl import Workbook
                from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
                
                wb = Workbook()
                ws = wb.active
                ws.title = "健康记录"
                
                header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                header_font = Font(bold=True, size=12, color="FFFFFF")
                header_alignment = Alignment(horizontal="center", vertical="center")
                
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                
                if self.countdown_events:
                    row = ws.max_row + 1
                    ws.append(["倒数日和纪念日提醒"])
                    ws.merge_cells(f'A{row}:C{row}')
                    for cell in ws[row]:
                        cell.fill = PatternFill(start_color="2E7D32", end_color="2E7D32", fill_type="solid")
                        cell.font = Font(bold=True, size=14, color="FFFFFF")
                        cell.alignment = Alignment(horizontal="center", vertical="center")
                    
                    ws.append([])
                    
                    today = QDate.currentDate()
                    row = ws.max_row + 1
                    ws.append(["当前日期", today.toString('yyyy-MM-dd')])
                    ws.merge_cells(f'B{row}:C{row}')
                    for cell in ws[row]:
                        cell.border = thin_border
                        cell.alignment = Alignment(vertical='center')
                    
                    ws.append([])
                    
                    row = ws.max_row + 1
                    ws.append(["事件名称", "设定日期", "距离目标"])
                    for cell in ws[row]:
                        cell.fill = header_fill
                        cell.font = header_font
                        cell.alignment = header_alignment
                        cell.border = thin_border
                    
                    for event in self.countdown_events:
                        event_name = event.get('name', '')
                        event_date = event.get('date', '')
                        target_date = QDate.fromString(event_date, "yyyy-MM-dd")
                        days = today.daysTo(target_date)
                        
                        if days > 0:
                            days_str = f"还有 {days} 天"
                        elif days == 0:
                            days_str = "就是今天！"
                        else:
                            days_str = f"已过去 {-days} 天"
                        
                        row = ws.max_row + 1
                        ws.append([event_name, event_date, days_str])
                        for cell in ws[row]:
                            cell.border = thin_border
                            cell.alignment = Alignment(vertical='center')
                    
                    ws.append([])
                
                if self.habits:
                    row = ws.max_row + 1
                    ws.append(["微习惯养成"])
                    ws.merge_cells(f'A{row}:C{row}')
                    for cell in ws[row]:
                        cell.fill = PatternFill(start_color="FF9800", end_color="FF9800", fill_type="solid")
                        cell.font = Font(bold=True, size=14, color="FFFFFF")
                        cell.alignment = Alignment(horizontal="center", vertical="center")
                    
                    ws.append([])
                    
                    for habit in self.habits:
                        habit_name = habit.get('name', '')
                        target_days = habit.get('target_days', 0)
                        completed_days = habit.get('completed_days', 0)
                        start_date = habit.get('start_date', '')
                        
                        row = ws.max_row + 1
                        ws.append([f"习惯名称: {habit_name}"])
                        ws.merge_cells(f'A{row}:C{row}')
                        for cell in ws[row]:
                            cell.fill = PatternFill(start_color="FFF3E0", end_color="FFF3E0", fill_type="solid")
                            cell.font = Font(bold=True, size=11)
                            cell.alignment = Alignment(horizontal="center", vertical="center")
                            cell.border = thin_border
                        
                        row = ws.max_row + 1
                        ws.append(["目标天数", f"{target_days}天"])
                        ws.merge_cells(f'B{row}:C{row}')
                        for cell in ws[row]:
                            cell.border = thin_border
                            cell.alignment = Alignment(vertical='center')
                        
                        row = ws.max_row + 1
                        ws.append(["已坚持天数", f"{completed_days}天"])
                        ws.merge_cells(f'B{row}:C{row}')
                        for cell in ws[row]:
                            cell.border = thin_border
                            cell.alignment = Alignment(vertical='center')
                        
                        row = ws.max_row + 1
                        ws.append(["开始日期", start_date])
                        ws.merge_cells(f'B{row}:C{row}')
                        for cell in ws[row]:
                            cell.border = thin_border
                            cell.alignment = Alignment(vertical='center')
                        
                        ws.append([])
                        
                        check_in_dates = habit.get('check_in_dates', [])
                        if check_in_dates or True:
                            row = ws.max_row + 1
                            ws.append(["打卡日历"])
                            ws.merge_cells(f'A{row}:C{row}')
                            for cell in ws[row]:
                                cell.fill = PatternFill(start_color="E3F2FD", end_color="E3F2FD", fill_type="solid")
                                cell.font = Font(bold=True, size=10)
                                cell.alignment = Alignment(horizontal="center", vertical="center")
                                cell.border = thin_border
                            
                            row = ws.max_row + 1
                            ws.append(["一", "二", "三", "四", "五", "六", "日"])
                            for cell in ws[row]:
                                cell.fill = header_fill
                                cell.font = Font(bold=True, size=10, color="FFFFFF")
                                cell.alignment = Alignment(horizontal="center", vertical="center")
                                cell.border = thin_border
                            
                            row = ws.max_row + 1
                            ws.append(["图例: ✓=已打卡  ○=未打卡"])
                            ws.merge_cells(f'A{row}:G{row}')
                            for cell in ws[row]:
                                cell.alignment = Alignment(horizontal="center", vertical="center")
                                cell.border = thin_border
                            
                            ws.append([])
                            
                            start_date_obj = QDate.fromString(start_date, "yyyy-MM-dd")
                            end_date = QDate.currentDate()
                            
                            current_month = None
                            week_row = []
                            
                            date = start_date_obj
                            while date <= end_date:
                                month = date.month()
                                year = date.year()
                                
                                if current_month != month:
                                    if week_row:
                                        row = ws.max_row + 1
                                        ws.append([""] + week_row)
                                        for cell in ws[row]:
                                            cell.border = thin_border
                                            cell.alignment = Alignment(horizontal="center", vertical="center")
                                        week_row = []
                                    row = ws.max_row + 1
                                    ws.append([f"{year}年{month}月:"])
                                    ws.merge_cells(f'A{row}:G{row}')
                                    for cell in ws[row]:
                                        cell.fill = PatternFill(start_color="BBDEFB", end_color="BBDEFB", fill_type="solid")
                                        cell.font = Font(bold=True, size=10)
                                        cell.alignment = Alignment(horizontal="center", vertical="center")
                                        cell.border = thin_border
                                    current_month = month
                                    
                                    day_of_week = date.dayOfWeek()
                                    week_row = [""] * (day_of_week - 1)
                                
                                date_str = date.toString("yyyy-MM-dd")
                                day_str = str(date.day()).rjust(2)
                                
                                if date_str in check_in_dates:
                                    week_row.append(f"✓{day_str}")
                                else:
                                    week_row.append(f"○{day_str}")
                                
                                if date.dayOfWeek() == 7:
                                    row = ws.max_row + 1
                                    ws.append([""] + week_row)
                                    for cell in ws[row]:
                                        cell.border = thin_border
                                        cell.alignment = Alignment(horizontal="center", vertical="center")
                                    week_row = []
                                
                                date = date.addDays(1)
                            
                            if week_row:
                                row = ws.max_row + 1
                                ws.append([""] + week_row)
                                for cell in ws[row]:
                                    cell.border = thin_border
                                    cell.alignment = Alignment(horizontal="center", vertical="center")
                            
                            total_days = start_date_obj.daysTo(end_date) + 1
                            checked_days = len(check_in_dates)
                            unchecked_days = total_days - checked_days
                            row = ws.max_row + 1
                            ws.append([f"统计: 总共{total_days}天, 已打卡{checked_days}天, 未打卡{unchecked_days}天"])
                            ws.merge_cells(f'A{row}:G{row}')
                            for cell in ws[row]:
                                cell.fill = PatternFill(start_color="C8E6C9", end_color="C8E6C9", fill_type="solid")
                                cell.font = Font(bold=True, size=10)
                                cell.alignment = Alignment(horizontal="center", vertical="center")
                                cell.border = thin_border
                        
                        ws.append([])
                        ws.append([])
                
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if cell.value:
                                cell_str = str(cell.value)
                                chinese_chars = sum(1 for c in cell_str if '\u4e00' <= c <= '\u9fff')
                                english_chars = len(cell_str) - chinese_chars
                                length = chinese_chars * 2 + english_chars
                                if length > max_length:
                                    max_length = length
                        except:
                            pass
                    if column_letter in ['A']:
                        adjusted_width = max(20, min(max_length + 2, 30))
                    elif column_letter in ['B']:
                        adjusted_width = max(15, min(max_length + 2, 20))
                    elif column_letter in ['C']:
                        adjusted_width = max(15, min(max_length + 2, 20))
                    else:
                        adjusted_width = max(10, min(max_length + 2, 15))
                    ws.column_dimensions[column_letter].width = adjusted_width
                
                ws.freeze_panes = 'A2'
                ws.row_dimensions[1].height = 30
                
                wb.save(file_path)
                self.tray_icon.showMessage("成功", "健康记录导出成功", QSystemTrayIcon.Information, 3000)
                
                reply = QMessageBox.question(
                    self.settings_window,
                    "打开文件",
                    "健康记录已导出成功，是否需要打开文件？",
                    QMessageBox.Yes | QMessageBox.No
                )
                
                if reply == QMessageBox.Yes:
                    if platform.system() == 'Windows':
                        os.startfile(file_path)
                    elif platform.system() == 'Darwin':
                        subprocess.run(['open', file_path])
                    else:
                        subprocess.run(['xdg-open', file_path])
            except Exception as e:
                self.tray_icon.showMessage("错误", f"导出失败: {str(e)}", QSystemTrayIcon.Error, 3000)
    
    def update_reminder_content(self, index, content):
        if index < len(self.reminders):
            self.reminders[index]['content'] = content
            
            if not hasattr(self, 'reminder_save_timer'):
                self.reminder_save_timer = QTimer()
                self.reminder_save_timer.setSingleShot(True)
                self.reminder_save_timer.timeout.connect(self._save_reminders_delayed)
            
            self.reminder_save_timer.start(1000)
    
    def _save_reminders_delayed(self):
        self.save_reminders()
    
    def update_reminder_time(self, index, minutes):
        if index < len(self.reminders):
            self.reminders[index]['interval_minutes'] = minutes
            self.save_reminders()
            self.stop_reminder_timer(index)
            if self.reminders[index]['enabled']:
                self.start_reminder_timer(index)
    
    def toggle_reminder_enabled(self, index, state):
        if index < len(self.reminders):
            self.reminders[index]['enabled'] = bool(state)
            self.save_reminders()
            if state:
                self.start_reminder_timer(index)
            else:
                self.stop_reminder_timer(index)
    
    def delete_reminder(self, index):
        if index < len(self.reminders):
            reminder = self.reminders[index]
            self.stop_reminder_timer(index)
            self.reminders.pop(index)
            self.reminder_timers.pop(index)
            self.save_reminders()
            self.refresh_reminders_list()
            
            log_time = time.strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{log_time}] 删除提醒: {reminder['content']}"
            self.reminder_logs.append(log_entry)
            self.update_reminder_logs_display()
    
    def create_todo_tab(self):
        from PyQt5.QtCore import QDate
        
        todo_tab = QWidget()
        layout = QVBoxLayout()
        
        self.calendar_widget = QGroupBox("日历")
        calendar_layout = QVBoxLayout()
        
        nav_layout = QHBoxLayout()
        
        prev_week_btn = QPushButton("◀")
        prev_week_btn.setFixedSize(28, 28)
        prev_week_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        prev_week_btn.clicked.connect(self.prev_week)
        nav_layout.addWidget(prev_week_btn)
        
        self.week_layout = QHBoxLayout()
        
        today = QDate.currentDate()
        self.current_week_start = today.addDays(-(today.dayOfWeek() - 1))
        
        week_days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        
        for i in range(7):
            current_date = self.current_week_start.addDays(i)
            self.week_dates.append(current_date)
            
            btn = QPushButton()
            month_name = current_date.toString("M月")
            btn.setText(f"{week_days[i]}\n{month_name}{current_date.day()}日")
            btn.setCheckable(True)
            btn.setMinimumHeight(42)
            
            if current_date == today:
                btn.setChecked(True)
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #4CAF50;
                        color: white;
                        border: none;
                        border-radius: 2px;
                        font-size: 13px;
                        font-weight: bold;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #45a049;
                    }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #f0f0f0;
                        color: #333;
                        border: none;
                        border-radius: 2px;
                        font-size: 13px;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #e0e0e0;
                    }
                    QPushButton:checked {
                        background-color: #2196F3;
                        color: white;
                    }
                """)
            
            btn.clicked.connect(lambda checked, idx=i: self.select_week_date(idx))
            self.week_layout.addWidget(btn)
            self.week_buttons.append(btn)
        
        nav_layout.addLayout(self.week_layout)
        
        next_week_btn = QPushButton("▶")
        next_week_btn.setFixedSize(28, 28)
        next_week_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 2px;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        next_week_btn.clicked.connect(self.next_week)
        nav_layout.addWidget(next_week_btn)
        
        calendar_layout.addLayout(nav_layout)
        
        self.calendar_widget.setLayout(calendar_layout)
        layout.addWidget(self.calendar_widget)
        
        group_todo = QGroupBox("待办清单")
        todo_layout = QVBoxLayout()
        
        self.todo_checkboxes = []
        self.todo_lineedits = []
        
        for i in range(10):
            item_layout = QHBoxLayout()
            item_layout.setContentsMargins(3, 3, 3, 3)
            item_layout.setSpacing(5)
            
            checkbox = QCheckBox()
            checkbox.setStyleSheet("""
                QCheckBox {
                    color: #333;
                    font-size: 13px;
                    spacing: 12px;
                }
                QCheckBox::indicator {
                    width: 16px;
                    height: 16px;
                    border-radius: 2px;
                    border: 1px solid #4CAF50;
                    background-color: white;
                }
                QCheckBox::indicator:checked {
                    background-color: #4CAF50;
                    border-color: #4CAF50;
                }
                QCheckBox::indicator:hover {
                    border: 1px solid #45a049;
                }
            """)
            checkbox.stateChanged.connect(lambda state, idx=i: self.update_todo_item(idx))
            item_layout.addWidget(checkbox)
            self.todo_checkboxes.append(checkbox)
            
            lineedit = QLineEdit()
            lineedit.setPlaceholderText(f"待办事项 {i+1}")
            lineedit.setStyleSheet("color: #333; font-size: 13px; padding: 6px;")
            lineedit.textChanged.connect(lambda text, idx=i: self.update_todo_item(idx))
            item_layout.addWidget(lineedit)
            self.todo_lineedits.append(lineedit)
            
            # 添加删除按钮
            delete_btn = QPushButton("Delete")
            delete_btn.setFixedSize(60, 28)
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f44336;
                    color: white;
                    border: none;
                    border-radius: 2px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #d32f2f;
                }
                QPushButton:pressed {
                    background-color: #c62828;
                }
            """)
            delete_btn.clicked.connect(lambda checked, idx=i: self.delete_todo_item(idx))
            item_layout.addWidget(delete_btn)
            
            todo_layout.addLayout(item_layout)
        
        group_todo.setLayout(todo_layout)
        layout.addWidget(group_todo)
        
        buttons_layout = QHBoxLayout()
        
        export_btn = QPushButton("Export Records")
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 2px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        export_btn.clicked.connect(self.export_todo_to_txt)
        buttons_layout.addWidget(export_btn)
        
        import_btn = QPushButton("Import Records")
        import_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 2px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #E65100;
            }
        """)
        import_btn.clicked.connect(self.import_todo_from_excel)
        buttons_layout.addWidget(import_btn)
        
        popup_btn = QPushButton("Popup Display")
        popup_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 2px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        popup_btn.clicked.connect(self.show_todo_popup_window)
        buttons_layout.addWidget(popup_btn)
        
        layout.addLayout(buttons_layout)
        
        layout.addStretch()
        todo_tab.setLayout(layout)
        self.tab_widget.addTab(todo_tab, "待办清单")
        
        self.load_todo_for_date(0)
        
    def create_health_tab(self):
        health_tab = QWidget()
        layout = QVBoxLayout()
        

        
        group_countdown = QGroupBox("倒数日和纪念日提醒")
        countdown_layout = QVBoxLayout()
        
        countdown_input_layout = QHBoxLayout()
        
        countdown_name_label = QLabel("事件名称:")
        countdown_name_label.setStyleSheet("font-size: 13px; color: #333;")
        countdown_input_layout.addWidget(countdown_name_label)
        
        self.countdown_name_edit = QLineEdit()
        self.countdown_name_edit.setPlaceholderText("例如：生日、考试")
        self.countdown_name_edit.setStyleSheet("font-size: 13px; padding: 6px;")
        self.countdown_name_edit.setFixedWidth(150)
        countdown_input_layout.addWidget(self.countdown_name_edit)
        
        countdown_date_label = QLabel("设定日期:")
        countdown_date_label.setStyleSheet("font-size: 13px; color: #333;")
        countdown_input_layout.addWidget(countdown_date_label)
        
        self.countdown_date_edit = QDateEdit()
        self.countdown_date_edit.setCalendarPopup(True)
        self.countdown_date_edit.setDisplayFormat("yyyy-MM-dd")
        self.countdown_date_edit.setDate(QDate.currentDate())
        self.countdown_date_edit.setStyleSheet("font-size: 13px; padding: 6px;")
        countdown_input_layout.addWidget(self.countdown_date_edit)
        
        add_countdown_btn = QPushButton("Add")
        add_countdown_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 2px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        add_countdown_btn.clicked.connect(self.add_countdown_event)
        countdown_input_layout.addWidget(add_countdown_btn)
        
        countdown_input_layout.addStretch()
        countdown_layout.addLayout(countdown_input_layout)
        
        self.countdown_list_layout = QVBoxLayout()
        self.countdown_list_layout.setSpacing(2)
        countdown_layout.addLayout(self.countdown_list_layout)
        
        self.countdown_timer = QTimer()
        self.countdown_timer.timeout.connect(self.update_countdown_display)
        self.countdown_timer.start(30000)
        
        group_countdown.setLayout(countdown_layout)
        layout.addWidget(group_countdown)
        
        group_habits = QGroupBox("微习惯养成")
        habits_layout = QVBoxLayout()
        
        habit_input_layout = QHBoxLayout()
        
        habit_name_label = QLabel("习惯名称:")
        habit_name_label.setStyleSheet("font-size: 13px; color: #333;")
        habit_input_layout.addWidget(habit_name_label)
        
        self.habit_name_edit = QLineEdit()
        self.habit_name_edit.setPlaceholderText("例如：每天喝水、运动")
        self.habit_name_edit.setStyleSheet("font-size: 13px; padding: 6px;")
        self.habit_name_edit.setFixedWidth(150)
        habit_input_layout.addWidget(self.habit_name_edit)
        
        habit_target_label = QLabel("目标天数:")
        habit_target_label.setStyleSheet("font-size: 13px; color: #333;")
        habit_input_layout.addWidget(habit_target_label)
        
        self.habit_target_spinbox = QSpinBox()
        self.habit_target_spinbox.setRange(1, 365)
        self.habit_target_spinbox.setValue(21)
        self.habit_target_spinbox.setSuffix("天")
        self.habit_target_spinbox.setStyleSheet("font-size: 13px; padding: 6px;")
        habit_input_layout.addWidget(self.habit_target_spinbox)
        
        habit_date_label = QLabel("开始日期:")
        habit_date_label.setStyleSheet("font-size: 13px; color: #333;")
        habit_input_layout.addWidget(habit_date_label)
        
        self.habit_date_edit = QDateEdit()
        self.habit_date_edit.setCalendarPopup(True)
        self.habit_date_edit.setDisplayFormat("yyyy-MM-dd")
        # 设置默认值为当日日期
        default_date = QDate.currentDate()
        self.habit_date_edit.setDate(default_date)
        self.habit_date_edit.setStyleSheet("font-size: 13px; padding: 6px;")
        habit_input_layout.addWidget(self.habit_date_edit)
        
        add_habit_btn = QPushButton("Add")
        add_habit_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 2px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        add_habit_btn.clicked.connect(self.add_habit)
        habit_input_layout.addWidget(add_habit_btn)
        
        habit_input_layout.addStretch()
        habits_layout.addLayout(habit_input_layout)
        
        self.habit_list_layout = QVBoxLayout()
        self.habit_list_layout.setSpacing(2)
        habits_layout.addLayout(self.habit_list_layout)
        
        group_habits.setLayout(habits_layout)
        layout.addWidget(group_habits)
        
        export_health_layout = QHBoxLayout()
        export_health_layout.addStretch()
        
        export_health_btn = QPushButton("Export Health Records")
        export_health_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 2px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
            QPushButton:pressed {
                background-color: #6A1B9A;
            }
        """)
        export_health_btn.clicked.connect(self.export_health_records)
        export_health_layout.addWidget(export_health_btn)
        
        layout.addLayout(export_health_layout)
        layout.addStretch()
        health_tab.setLayout(layout)
        self.tab_widget.addTab(health_tab, "健康提醒")
        
    def select_week_date(self, index):
        for i, btn in enumerate(self.week_buttons):
            if i == index:
                btn.setChecked(True)
            else:
                btn.setChecked(False)
        
        self.load_todo_for_date(index)
        
    def prev_week(self):
        self.current_week_start = self.current_week_start.addDays(-7)
        self.update_week_display()
        
    def next_week(self):
        self.current_week_start = self.current_week_start.addDays(7)
        self.update_week_display()
        
    def update_week_display(self):
        from PyQt5.QtCore import QDate
        
        self.week_dates = []
        
        for btn in self.week_buttons:
            btn.deleteLater()
        self.week_buttons = []
        
        week_days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        today = QDate.currentDate()
        
        for i in range(7):
            current_date = self.current_week_start.addDays(i)
            self.week_dates.append(current_date)
            
            btn = QPushButton()
            month_name = current_date.toString("M月")
            btn.setText(f"{week_days[i]}\n{month_name}{current_date.day()}日")
            btn.setCheckable(True)
            btn.setMinimumHeight(42)
            
            if current_date == today:
                btn.setChecked(True)
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #4CAF50;
                        color: white;
                        border: none;
                        border-radius: 2px;
                        font-size: 13px;
                        font-weight: bold;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #45a049;
                    }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #f0f0f0;
                        color: #333;
                        border: none;
                        border-radius: 2px;
                        font-size: 13px;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #e0e0e0;
                    }
                    QPushButton:checked {
                        background-color: #2196F3;
                        color: white;
                    }
                """)
            
            btn.clicked.connect(lambda checked, idx=i: self.select_week_date(idx))
            self.week_layout.insertWidget(i + 1, btn)
            self.week_buttons.append(btn)
        
    def load_todo_for_date(self, index):
        date_str = self.week_dates[index].toString("yyyy-MM-dd")
        self.load_todo_from_database(date_str)
        
        pending_items = self.get_all_pending_items(date_str)
        
        for i in range(10):
            self.todo_lineedits[i].blockSignals(True)
            self.todo_checkboxes[i].blockSignals(True)
            
            if pending_items and i < len(pending_items):
                pending_item = pending_items[i]
                if pending_item and not pending_item.get('completed', False) and pending_item.get('text', ''):
                    self.todo_lineedits[i].setText(pending_item['text'])
                    self.todo_lineedits[i].setStyleSheet("color: #333; font-size: 16px; padding: 8px; background-color: #FFF3E0; border: 2px solid #FF9800; border-radius: 3px;")
                else:
                    self.todo_lineedits[i].setText(self.todo_items[i].get('text', ''))
                    self.todo_lineedits[i].setStyleSheet("color: #333; font-size: 16px; padding: 8px;")
            else:
                self.todo_lineedits[i].setText(self.todo_items[i].get('text', ''))
                self.todo_lineedits[i].setStyleSheet("color: #333; font-size: 16px; padding: 8px;")
            
            self.todo_checkboxes[i].setChecked(self.todo_items[i].get('completed', False))
            
            self.todo_lineedits[i].blockSignals(False)
            self.todo_checkboxes[i].blockSignals(False)
        
    def update_todo_item(self, index):
        self.todo_items[index] = {
            'text': self.todo_lineedits[index].text(),
            'completed': self.todo_checkboxes[index].isChecked()
        }
        
        if self.todo_checkboxes[index].isChecked():
            self.todo_lineedits[index].setStyleSheet("""
                QLineEdit {
                    color: #333;
                    font-size: 16px;
                    padding: 8px;
                    background-color: #E3F2FD;
                    border-radius: 2px;
                }
            """)
        else:
            self.todo_lineedits[index].setStyleSheet("color: #333; font-size: 16px; padding: 8px;")
        
        if not hasattr(self, 'todo_save_timer'):
            self.todo_save_timer = QTimer()
            self.todo_save_timer.setSingleShot(True)
            self.todo_save_timer.timeout.connect(self._save_todo_delayed)
        
        self.todo_save_timer.start(1000)
    
    def _save_todo_delayed(self):
        selected_index = 0
        for i, btn in enumerate(self.week_buttons):
            if btn.isChecked():
                selected_index = i
                break
        
        date_str = self.week_dates[selected_index].toString("yyyy-MM-dd")
        self.save_todo_to_database(date_str)
    
    def delete_todo_item(self, index):
        # 清空待办事项
        self.todo_checkboxes[index].setChecked(False)
        self.todo_lineedits[index].clear()
        self.todo_lineedits[index].setStyleSheet("color: #333; font-size: 16px; padding: 8px;")
        self.todo_items[index] = {
            'text': '',
            'completed': False
        }
        
        # 保存到数据库
        if not hasattr(self, 'todo_save_timer'):
            self.todo_save_timer = QTimer()
            self.todo_save_timer.setSingleShot(True)
            self.todo_save_timer.timeout.connect(self._save_todo_delayed)
        
        self.todo_save_timer.start(1000)
    

        
    def export_todo_to_txt(self):
        import json
        from PyQt5.QtCore import QDate
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        
        date_str = time.strftime("%Y%m%d")
        default_filename = f"待办清单-{time.strftime('%Y%m%d-%H%M%S')}.xlsx"
        
        filename, _ = QFileDialog.getSaveFileName(
            self.settings_window,
            "导出待办清单",
            os.path.join(self.data_dir, default_filename),
            "Excel files (*.xlsx);;All files (*.*)"
        )
        
        if filename:
            try:
                wb = Workbook()
                ws = wb.active
                ws.title = "待办清单"
                
                header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                header_font = Font(bold=True, size=12, color="FFFFFF")
                header_alignment = Alignment(horizontal="center", vertical="center")
                
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                
                ws.append(["日期", "序号", "待办事项", "状态"])
                for cell in ws[1]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = header_alignment
                    cell.border = thin_border
                
                self.db_cursor.execute('SELECT date, items FROM todo_items ORDER BY date ASC')
                all_records = self.db_cursor.fetchall()
                
                if not all_records:
                    row = ws.max_row + 1
                    ws.append(["暂无待办记录"])
                    ws.merge_cells(f'A{row}:D{row}')
                    for cell in ws[row]:
                        cell.alignment = Alignment(horizontal="center", vertical="center")
                        cell.border = thin_border
                else:
                    pending_items = {}
                    
                    for date, items_json in all_records:
                        items = json.loads(items_json)
                        
                        if not items:
                            row = ws.max_row + 1
                            ws.append([date, "", "无待办事项", ""])
                            for cell in ws[row]:
                                cell.border = thin_border
                                cell.alignment = Alignment(vertical='top')
                        else:
                            has_items = False
                            for i, item in enumerate(items):
                                if isinstance(item, dict):
                                    text = item.get('text', '').strip()
                                    completed = item.get('completed', False)
                                    
                                    if text:
                                        has_items = True
                                        status = "已完成" if completed else "未完成"
                                        row = ws.max_row + 1
                                        ws.append([date, i+1, text, status])
                                        for cell in ws[row]:
                                            cell.border = thin_border
                                            cell.alignment = Alignment(vertical='top', wrap_text=True)
                                        
                                        if not completed:
                                            if text not in pending_items:
                                                pending_items[text] = date
                            
                            if not has_items:
                                row = ws.max_row + 1
                                ws.append([date, "", "无待办事项", ""])
                                for cell in ws[row]:
                                    cell.border = thin_border
                                    cell.alignment = Alignment(vertical='top')
                    
                    if pending_items:
                        row = ws.max_row + 1
                        ws.append([])
                        row = ws.max_row + 1
                        ws.append(["跨日期未完成事项汇总"])
                        ws.merge_cells(f'A{row}:D{row}')
                        for cell in ws[row]:
                            cell.fill = PatternFill(start_color="FFC107", end_color="FFC107", fill_type="solid")
                            cell.font = Font(bold=True, size=11)
                            cell.alignment = Alignment(horizontal="center", vertical="center")
                        
                        row = ws.max_row + 1
                        ws.append(["创建日期", "待办事项", "状态"])
                        for cell in ws[row]:
                            cell.fill = header_fill
                            cell.font = header_font
                            cell.alignment = header_alignment
                            cell.border = thin_border
                        
                        for text, original_date in pending_items.items():
                            row = ws.max_row + 1
                            ws.append([original_date, text, "未完成"])
                            for cell in ws[row]:
                                cell.border = thin_border
                                cell.alignment = Alignment(vertical='top', wrap_text=True)
                
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if cell.value:
                                cell_str = str(cell.value)
                                chinese_chars = sum(1 for c in cell_str if '\u4e00' <= c <= '\u9fff')
                                english_chars = len(cell_str) - chinese_chars
                                length = chinese_chars * 2 + english_chars
                                if length > max_length:
                                    max_length = length
                        except:
                            pass
                    if column_letter == 'A':
                        adjusted_width = max(15, min(max_length + 2, 20))
                    elif column_letter == 'B':
                        adjusted_width = max(8, min(max_length + 2, 12))
                    elif column_letter == 'C':
                        adjusted_width = max(30, min(max_length + 2, 80))
                    else:
                        adjusted_width = max(12, min(max_length + 2, 15))
                    ws.column_dimensions[column_letter].width = adjusted_width
                
                ws.freeze_panes = 'A2'
                ws.row_dimensions[1].height = 25
                
                wb.save(filename)
                self.tray_icon.showMessage("导出成功", f"待办清单已导出到 {filename}", QSystemTrayIcon.Information, 10000)
                
                reply = QMessageBox.question(
                    self.settings_window,
                    "导出成功",
                    f"文件已保存到:\n{filename}\n\n是否立即打开文件?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No
                )
                
                if reply == QMessageBox.Yes:
                    self.open_file_in_editor(filename)
            except Exception as e:
                print(f"导出失败: {e}")
                self.tray_icon.showMessage("导出失败", f"无法导出待办清单: {e}", QSystemTrayIcon.Warning, 10000)
    
    def import_todo_from_excel(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self.settings_window,
            "导入待办清单",
            self.data_dir,
            "Excel files (*.xlsx);;All files (*.*)"
        )
        
        if file_path:
            try:
                from openpyxl import load_workbook
                import json
                
                wb = load_workbook(file_path)
                ws = wb.active
                
                success_count = 0
                fail_count = 0
                
                # 从第二行开始读取数据（跳过标题行）
                for row in ws.iter_rows(min_row=2, values_only=True):
                    if row and len(row) >= 4 and row[0] and row[2]:
                        date_str = str(row[0])
                        todo_text = str(row[2])
                        completed = str(row[3]).strip() in ['已完成', '完成', '是', 'True', 'true']
                        
                        # 检查是否与现有记录重复
                        self.db_cursor.execute('SELECT items FROM todo_items WHERE date = ?', (date_str,))
                        existing_result = self.db_cursor.fetchone()
                        
                        if existing_result:
                            existing_items = json.loads(existing_result[0])
                            # 检查是否有相同内容的待办事项
                            is_duplicate = False
                            for item in existing_items:
                                if item.get('text') == todo_text:
                                    is_duplicate = True
                                    fail_count += 1
                                    break
                            
                            if not is_duplicate:
                                # 添加新的待办事项
                                existing_items.append({"text": todo_text, "completed": completed})
                                # 保存回数据库
                                items_json = json.dumps(existing_items)
                                self.db_cursor.execute('INSERT OR REPLACE INTO todo_items (date, items) VALUES (?, ?)', (date_str, items_json))
                                self.db_connection.commit()
                                success_count += 1
                        else:
                            # 日期不存在，创建新记录
                            new_items = [{"text": todo_text, "completed": completed}]
                            items_json = json.dumps(new_items)
                            self.db_cursor.execute('INSERT OR REPLACE INTO todo_items (date, items) VALUES (?, ?)', (date_str, items_json))
                            self.db_connection.commit()
                            success_count += 1
                
                # 重新加载当前日期的待办事项
                self.load_todo_for_date(0)
                
                # 显示导入统计
                if success_count > 0 or fail_count > 0:
                    self.tray_icon.showMessage("导入完成", f"成功导入: {success_count} 条\n重复记录: {fail_count} 条", QSystemTrayIcon.Information, 3000)
                else:
                    self.tray_icon.showMessage("提示", "文件中没有找到有效的待办记录", QSystemTrayIcon.Warning, 3000)
                    
            except Exception as e:
                self.tray_icon.showMessage("错误", f"导入失败: {str(e)}", QSystemTrayIcon.Critical, 3000)
        
    def init_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        
        icon = self.create_tray_icon()
        self.tray_icon.setIcon(icon)
        
        tray_menu = QMenu()
        
        quick_launch_action = QAction("快速启动", self)
        quick_launch_action.triggered.connect(lambda: self.show_tab(0))
        tray_menu.addAction(quick_launch_action)
        
        notes_action = QAction("随手记录", self)
        notes_action.triggered.connect(lambda: self.show_tab(1))
        tray_menu.addAction(notes_action)
        
        reminders_action = QAction("定时提醒", self)
        reminders_action.triggered.connect(lambda: self.show_tab(2))
        tray_menu.addAction(reminders_action)
        
        todo_action = QAction("待办清单", self)
        todo_action.triggered.connect(lambda: self.show_tab(3))
        tray_menu.addAction(todo_action)
        
        windows_action = QAction("电脑控制", self)
        windows_action.triggered.connect(lambda: self.show_tab(4))
        tray_menu.addAction(windows_action)
        
        health_action = QAction("健康提醒", self)
        health_action.triggered.connect(lambda: self.show_tab(5))
        tray_menu.addAction(health_action)
        
        ai_companion_action = QAction("AI陪伴", self)
        ai_companion_action.triggered.connect(lambda: self.show_tab(6))
        tray_menu.addAction(ai_companion_action)
        
        settings_tab_action = QAction("Tai Chi Settings", self)
        settings_tab_action.triggered.connect(lambda: self.show_tab(7))
        tray_menu.addAction(settings_tab_action)
        
        tray_menu.addSeparator()
        
        show_action = QAction("显示", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        hide_action = QAction("隐藏", self)
        hide_action.triggered.connect(self.hide)
        tray_menu.addAction(hide_action)
        
        tray_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        tray_menu.addAction(exit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
        
        self.tray_icon.activated.connect(self.tray_icon_activated)
        
    def create_tray_icon(self):
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        scaled_pixmap = self.taiji_pixmap.scaled(56, 56, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        painter.drawPixmap(4, 4, scaled_pixmap)
        
        painter.end()
        
        return QIcon(pixmap)
        
    def tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            if not self.settings_window.isVisible():
                self.settings_window.show()
            self.tab_widget.setCurrentIndex(0)
    
    def show_tab(self, index):
        if not self.settings_window.isVisible():
            self.settings_window.show()
        self.tab_widget.setCurrentIndex(index)
                
    def init_todo_database(self):
        db_path = os.path.join(self.data_dir, "todo_data.db")
        self.db_conn = sqlite3.connect(db_path, check_same_thread=False)
        self.db_conn.execute('PRAGMA journal_mode=WAL')
        self.db_conn.execute('PRAGMA synchronous=NORMAL')
        self.db_conn.execute('PRAGMA cache_size=10000')
        self.db_conn.execute('PRAGMA temp_store=MEMORY')
        self.db_cursor = self.db_conn.cursor()
        
        self.db_cursor.execute('''
            CREATE TABLE IF NOT EXISTS todo_items (
                date TEXT PRIMARY KEY,
                items TEXT
            )
        ''')
        
        self.db_cursor.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT,
                interval_minutes INTEGER,
                enabled INTEGER
            )
        ''')
        
        self.db_cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings_backup (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                backup_time TEXT,
                settings_data TEXT
            )
        ''')
        
        self.db_conn.commit()
        
    def save_todo_to_database(self, date_str):
        import json
        items_json = json.dumps(self.todo_items)
        
        self.db_cursor.execute('''
            INSERT OR REPLACE INTO todo_items (date, items) VALUES (?, ?)
        ''', (date_str, items_json))
        self.db_conn.commit()
        
    def load_todo_from_database(self, date_str):
        import json
        self.db_cursor.execute('SELECT items FROM todo_items WHERE date = ?', (date_str,))
        result = self.db_cursor.fetchone()
        
        if result:
            self.todo_items = json.loads(result[0])
        else:
            self.todo_items = [{"text": "", "completed": False}] * 10
            
    def get_all_pending_items(self, current_date_str):
        import json
        from PyQt5.QtCore import QDate
        
        date_obj = QDate.fromString(current_date_str, "yyyy-MM-dd")
        
        self.db_cursor.execute('SELECT date, items FROM todo_items WHERE date < ? ORDER BY date DESC', (current_date_str,))
        all_previous_records = self.db_cursor.fetchall()
        
        pending_items = []
        seen_texts = set()
        
        for date, items_json in all_previous_records:
            items = json.loads(items_json)
            for item in items:
                if isinstance(item, dict):
                    text = item.get('text', '').strip()
                    completed = item.get('completed', False)
                    
                    if text and not completed and text not in seen_texts:
                        pending_items.append({
                            'text': text,
                            'completed': completed,
                            'original_date': date
                        })
                        seen_texts.add(text)
        
        return pending_items
    
    def get_previous_day_items(self, date_str):
        import json
        from PyQt5.QtCore import QDate
        
        date_obj = QDate.fromString(date_str, "yyyy-MM-dd")
        prev_date = date_obj.addDays(-1)
        prev_date_str = prev_date.toString("yyyy-MM-dd")
        
        self.db_cursor.execute('SELECT items FROM todo_items WHERE date = ?', (prev_date_str,))
        result = self.db_cursor.fetchone()
        
        if result:
            return json.loads(result[0])
        return None
        
    def init_animation(self):
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.animate_taiji)
        
        # 降低默认FPS，提高性能
        self.current_fps = min(30, self.performance_params['base_fps'])
        fps_interval = int(1000 / self.current_fps)
        self.animation_timer.start(fps_interval)
        
        self.performance_timer = QTimer()
        self.performance_timer.timeout.connect(self.check_performance)
        # 延长性能检查间隔，从20秒改为30秒
        self.performance_timer.start(30000)
        
        self.system_info_timer = QTimer()
        self.system_info_timer.timeout.connect(self.update_system_info)
        # 延长系统信息更新间隔，从5秒改为10秒
        self.system_info_timer.start(10000)
        
        self.last_cpu_percent = None
        self.cached_scaled_pixmap = None
        self.cached_taiji_size = 0
        self.last_runtime_str = None
        self.last_cpu_str = None
        self.last_memory_str = None
        self.last_disk_str = None
        self.last_network_str = None
        self.pixmap_cache = {}
        self.pixmap_cache_order = []
        self.max_cache_size = 180
        self.last_rotation_angle = -1
        self.frame_skip_counter = 0
        self.max_frame_skip = 1
        
    def animate_taiji(self):
        if self.is_sleeping:
            return
            
        dt = 1.0 / self.current_fps
        
        # 计算新的旋转角度
        new_angle = self.rotation_angle + self.animation_params['rotation_speed'] * 360 * dt
        if new_angle >= 360:
            new_angle -= 360
        
        # 只在角度变化超过阈值时更新，减少重绘次数
        angle_diff = abs(new_angle - self.last_rotation_angle)
        
        if angle_diff > 1.5:  # 稍微增大阈值，进一步减少重绘
            self.rotation_angle = new_angle
            self.update_taiji_display()
            self.last_rotation_angle = new_angle
        else:
            self.rotation_angle = new_angle
        
    def update_system_info(self):
        # 更新运行时间
        runtime = time.time() - self.start_time
        hours = int(runtime // 3600)
        minutes = int((runtime % 3600) // 60)
        seconds = int(runtime % 60)
        runtime_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        if runtime_str != self.last_runtime_str:
            self.runtime_label.setText(f"Tai Chi Runtime: {runtime_str}")
            self.last_runtime_str = runtime_str
        
        # 只在UI可见时更新系统信息，减少CPU占用
        if self.settings_window and self.settings_window.isVisible():
            try:
                # 减少CPU使用率计算的频率
                cpu_percent = psutil.cpu_percent(interval=None)
                if self.last_cpu_percent is None:
                    self.last_cpu_percent = cpu_percent
                else:
                    # 只在变化超过1%时更新
                    if abs(cpu_percent - self.last_cpu_percent) >= 1.0:
                        self.last_cpu_percent = cpu_percent
                        cpu_str = f"{self.last_cpu_percent:.1f}%"
                        if cpu_str != self.last_cpu_str:
                            self.cpu_label.setText(f"CPU使用率: {cpu_str}")
                            self.last_cpu_str = cpu_str
            except:
                pass
            
            try:
                # 减少内存使用计算的频率
                memory = psutil.virtual_memory()
                memory_used = memory.used / (1024 ** 3)
                memory_total = memory.total / (1024 ** 3)
                memory_str = f"{memory_used:.2f}GB / {memory_total:.2f}GB"
                if memory_str != self.last_memory_str:
                    self.memory_label.setText(f"内存使用: {memory_str}")
                    self.last_memory_str = memory_str
            except:
                pass
            
            try:
                # 减少磁盘使用计算的频率（磁盘IO相对较慢）
                disk = psutil.disk_usage('/')
                disk_used = disk.used / (1024 ** 3)
                disk_total = disk.total / (1024 ** 3)
                disk_percent = disk.percent
                disk_str = f"{disk_used:.2f}GB / {disk_total:.2f}GB ({disk_percent:.1f}%)"
                if disk_str != self.last_disk_str:
                    self.disk_label.setText(f"磁盘使用: {disk_str}")
                    self.last_disk_str = disk_str
            except:
                pass
        
        # 只在UI可见时更新网络信息，减少CPU占用
        if self.settings_window and self.settings_window.isVisible():
            try:
                current_time = time.time()
                net_io = psutil.net_io_counters()
                
                if self.network_stats is None:
                    self.network_stats = net_io
                    self.last_network_time = current_time
                    self.hourly_network_stats = net_io
                    self.hourly_start_time = current_time
                    self.download_speed_label.setText("下载速度: 计算中...")
                    self.upload_speed_label.setText("上传速度: 计算中...")
                    self.hourly_download_label.setText("1小时下载流量: 计算中...")
                    self.hourly_upload_label.setText("1小时上传流量: 计算中...")
                else:
                    time_diff = current_time - self.last_network_time
                    # 延长网络速度更新间隔，从每次调用改为至少1秒一次
                    if time_diff >= 1.0:
                        bytes_received_diff = net_io.bytes_recv - self.network_stats.bytes_recv
                        bytes_sent_diff = net_io.bytes_sent - self.network_stats.bytes_sent
                        download_speed = bytes_received_diff / time_diff / 1024
                        upload_speed = bytes_sent_diff / time_diff / 1024
                        
                        if download_speed >= 1024:
                            download_str = f"下载速度: {download_speed/1024:.2f} MB/s"
                        else:
                            download_str = f"下载速度: {download_speed:.2f} KB/s"
                        
                        if upload_speed >= 1024:
                            upload_str = f"上传速度: {upload_speed/1024:.2f} MB/s"
                        else:
                            upload_str = f"上传速度: {upload_speed:.2f} KB/s"
                        
                        network_str = f"{download_str}|{upload_str}"
                        if network_str != self.last_network_str:
                            self.download_speed_label.setText(download_str)
                            self.upload_speed_label.setText(upload_str)
                            self.last_network_str = network_str
                        
                        self.network_stats = net_io
                        self.last_network_time = current_time
                    
                    # 减少小时流量更新频率，只在时间差大于10秒时更新
                    hourly_time_diff = current_time - self.hourly_start_time
                    if hourly_time_diff >= 3600:
                        hourly_bytes_received = net_io.bytes_recv - self.hourly_network_stats.bytes_recv
                        hourly_bytes_sent = net_io.bytes_sent - self.hourly_network_stats.bytes_sent
                        hourly_mb_received = hourly_bytes_received / (1024 ** 2)
                        hourly_mb_sent = hourly_bytes_sent / (1024 ** 2)
                        self.hourly_download_label.setText(f"1小时下载流量: {hourly_mb_received:.2f} MB")
                        self.hourly_upload_label.setText(f"1小时上传流量: {hourly_mb_sent:.2f} MB")
                        self.hourly_network_stats = net_io
                        self.hourly_start_time = current_time
                    elif self.hourly_network_stats is not None and (current_time - self.last_network_time) >= 10.0:
                        hourly_bytes_received = net_io.bytes_recv - self.hourly_network_stats.bytes_recv
                        hourly_bytes_sent = net_io.bytes_sent - self.hourly_network_stats.bytes_sent
                        hourly_mb_received = hourly_bytes_received / (1024 ** 2)
                        hourly_mb_sent = hourly_bytes_sent / (1024 ** 2)
                        self.hourly_download_label.setText(f"1小时下载流量: {hourly_mb_received:.2f} MB")
                        self.hourly_upload_label.setText(f"1小时上传流量: {hourly_mb_sent:.2f} MB")
            except:
                pass
            
            # 开机时间只需要获取一次，不需要每次都更新
            if not hasattr(self, 'boot_time_fetched') or not self.boot_time_fetched:
                try:
                    result = subprocess.run('wmic os get LastBootUpTime', capture_output=True, text=True, shell=True)
                    boot_time_raw = result.stdout.strip().split('\n')[-1].strip()
                    if boot_time_raw and boot_time_raw != 'LastBootUpTime':
                        boot_time_str = boot_time_raw[:4] + '-' + boot_time_raw[4:6] + '-' + boot_time_raw[6:8] + ' ' + boot_time_raw[8:10] + ':' + boot_time_raw[10:12]
                        self.boot_time_label.setText(f"本次开机时间: {boot_time_str}")
                    else:
                        self.boot_time_label.setText("本次开机时间: 获取失败")
                    self.boot_time_fetched = True
                except Exception as e:
                    self.boot_time_label.setText("本次开机时间: 获取失败")
                    self.boot_time_fetched = True
            
            # 减少每日流量更新频率
            if (current_time - self.last_network_time) >= 10.0:
                try:
                    if self.network_stats is not None and self.hourly_network_stats is not None:
                        net_io = psutil.net_io_counters()
                        daily_bytes_received = net_io.bytes_recv - self.hourly_network_stats.bytes_recv
                        daily_bytes_sent = net_io.bytes_sent - self.hourly_network_stats.bytes_sent
                        daily_mb_total = (daily_bytes_received + daily_bytes_sent) / (1024 ** 2)
                        
                        if daily_mb_total >= 1024:
                            daily_traffic_str = f"今日已使用总流量: {daily_mb_total/1024:.2f} GB"
                        else:
                            daily_traffic_str = f"今日已使用总流量: {daily_mb_total:.2f} MB"
                        
                        self.daily_traffic_label.setText(daily_traffic_str)
                    else:
                        self.daily_traffic_label.setText("今日已使用总流量: 计算中...")
                except:
                    self.daily_traffic_label.setText("今日已使用总流量: 计算中...")
        

    
    def update_taiji_display(self):
        # 只在需要更新时才执行绘制操作
        if not self.isVisible():
            return
        
        if self.cached_scaled_pixmap is None or self.cached_taiji_size != self.taiji_size:
            # 减少缩放操作的频率，只在大小变化时执行
            self.cached_scaled_pixmap = self.taiji_pixmap.scaled(
                int(self.taiji_size - 50), int(self.taiji_size - 50), 
                Qt.KeepAspectRatio, Qt.SmoothTransformation  # 使用SmoothTransformation提高渲染质量
            )
            self.cached_taiji_size = self.taiji_size
        
        cache_key = f"{int(self.rotation_angle)}_{self.taiji_size}"
        if cache_key in self.pixmap_cache and not self.click_effect_active:
            # 缓存命中，直接使用缓存的pixmap
            self.pixmap_cache_order.remove(cache_key)
            self.pixmap_cache_order.append(cache_key)
            self.taiji_label.setPixmap(self.pixmap_cache[cache_key])
            return
        
        # 缓存管理
        if len(self.pixmap_cache) >= self.max_cache_size:
            oldest_key = self.pixmap_cache_order.pop(0)
            if oldest_key in self.pixmap_cache:
                del self.pixmap_cache[oldest_key]
        
        # 减少QPixmap的创建频率
        pixmap = QPixmap(self.taiji_size, self.taiji_size)
        pixmap.fill(Qt.transparent)
        
        # 优化绘制操作
        painter = QPainter(pixmap)
        # 始终启用抗锯齿，提高渲染质量
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        
        center_x = self.taiji_size / 2
        center_y = self.taiji_size / 2
        
        painter.save()
        painter.translate(center_x, center_y)
        painter.rotate(self.rotation_angle)
        painter.drawPixmap(int(-self.cached_scaled_pixmap.width() / 2), int(-self.cached_scaled_pixmap.height() / 2), self.cached_scaled_pixmap)
        painter.restore()
        
        if self.click_effect_active:
            self.draw_click_effect(painter, center_x, center_y)
        
        painter.end()
        
        if not self.click_effect_active:
            self.pixmap_cache[cache_key] = pixmap
            self.pixmap_cache_order.append(cache_key)
        
        # 减少setPixmap的调用频率
        self.taiji_label.setPixmap(pixmap)
        # 样式设置只需要执行一次，不需要每次都设置
        if not hasattr(self, 'label_style_set'):
            self.taiji_label.setStyleSheet("background-color: transparent;")
            self.label_style_set = True
        
    def draw_click_effect(self, painter, center_x, center_y):
        if self.current_effect == 'gold':
            self.draw_gold_effect(painter, center_x, center_y)
        elif self.current_effect == 'colorful':
            self.draw_colorful_effect(painter, center_x, center_y)
        elif self.current_effect == 'star':
            self.draw_star_effect(painter, center_x, center_y)
        elif self.current_effect == 'particle':
            self.draw_particle_effect(painter, center_x, center_y)
        elif self.current_effect == 'fire':
            self.draw_fire_effect(painter, center_x, center_y)
        elif self.current_effect == 'frost':
            self.draw_frost_effect(painter, center_x, center_y)
        elif self.current_effect == 'lightning':
            self.draw_lightning_effect(painter, center_x, center_y)
        elif self.current_effect == 'heart':
            self.draw_heart_effect(painter, center_x, center_y)
            
    def draw_gold_effect(self, painter, center_x, center_y):
        gold_color = QColor(255, 215, 0, 180)
        
        painter.setPen(QPen(gold_color, 2))
        painter.setBrush(Qt.NoBrush)
        
        effect_radius = 80 + (1.0 - self.click_effect_progress) * 40
        painter.drawEllipse(int(center_x - effect_radius), int(center_y - effect_radius), 
                         int(effect_radius * 2), int(effect_radius * 2))
        
        inner_radius = 50 + (1.0 - self.click_effect_progress) * 20
        painter.drawEllipse(int(center_x - inner_radius), int(center_y - inner_radius), 
                         int(inner_radius * 2), int(inner_radius * 2))
        
        spark_count = 6
        for i in range(spark_count):
            angle = (360 / spark_count) * i + self.click_effect_progress * 360
            spark_length = 15 + self.click_effect_progress * 25
            
            start_x = center_x + math.cos(math.radians(angle)) * 40
            start_y = center_y + math.sin(math.radians(angle)) * 40
            end_x = center_x + math.cos(math.radians(angle)) * (40 + spark_length)
            end_y = center_y + math.sin(math.radians(angle)) * (40 + spark_length)
            
            painter.drawLine(int(start_x), int(start_y), int(end_x), int(end_y))
            
    def draw_colorful_effect(self, painter, center_x, center_y):
        colors = [
            QColor(255, 0, 0, 180),
            QColor(0, 255, 0, 180),
            QColor(0, 0, 255, 180),
            QColor(255, 255, 0, 180),
            QColor(255, 0, 255, 180),
            QColor(0, 255, 255, 180)
        ]
        
        painter.setBrush(Qt.NoBrush)
        
        for i, color in enumerate(colors):
            painter.setPen(QPen(color, 2))
            effect_radius = 60 + (i * 10) + (1.0 - self.click_effect_progress) * 30
            painter.drawEllipse(int(center_x - effect_radius), int(center_y - effect_radius), 
                             int(effect_radius * 2), int(effect_radius * 2))
        
        # Draw colorful sparkles
        sparkle_count = 12
        for i in range(sparkle_count):
            color = colors[i % len(colors)]
            painter.setPen(QPen(color, 2))
            angle = (360 / sparkle_count) * i + self.click_effect_progress * 360
            sparkle_length = 20 + self.click_effect_progress * 30
            
            start_x = center_x + math.cos(math.radians(angle)) * 50
            start_y = center_y + math.sin(math.radians(angle)) * 50
            end_x = center_x + math.cos(math.radians(angle)) * (50 + sparkle_length)
            end_y = center_y + math.sin(math.radians(angle)) * (50 + sparkle_length)
            
            painter.drawLine(int(start_x), int(start_y), int(end_x), int(end_y))
            
    def draw_star_effect(self, painter, center_x, center_y):
        white_color = QColor(255, 255, 255, 200)
        yellow_color = QColor(255, 255, 0, 200)
        
        painter.setPen(Qt.NoPen)
        
        # Draw stars
        star_count = 8
        for i in range(star_count):
            angle = (360 / star_count) * i + self.click_effect_progress * 360
            star_size = 5 + self.click_effect_progress * 10
            star_distance = 60 + (1.0 - self.click_effect_progress) * 40
            
            star_x = center_x + math.cos(math.radians(angle)) * star_distance
            star_y = center_y + math.sin(math.radians(angle)) * star_distance
            
            # Draw star
            painter.setBrush(QBrush(white_color))
            star_polygon = QPolygonF()
            for j in range(5):
                inner_radius = star_size * 0.5
                outer_radius = star_size
                angle_j = j * 72
                star_polygon << QPoint(int(star_x + math.cos(math.radians(angle_j)) * outer_radius), 
                                    int(star_y + math.sin(math.radians(angle_j)) * outer_radius))
                star_polygon << QPoint(int(star_x + math.cos(math.radians(angle_j + 36)) * inner_radius), 
                                    int(star_y + math.sin(math.radians(angle_j + 36)) * inner_radius))
            painter.drawPolygon(star_polygon)
        
        # Draw glow circle
        painter.setPen(QPen(yellow_color, 2))
        painter.setBrush(Qt.NoBrush)
        glow_radius = 80 + (1.0 - self.click_effect_progress) * 40
        painter.drawEllipse(int(center_x - glow_radius), int(center_y - glow_radius), 
                         int(glow_radius * 2), int(glow_radius * 2))
        
    def draw_particle_effect(self, painter, center_x, center_y):
        colors = [
            QColor(255, 255, 255, 200),
            QColor(255, 165, 0, 200),
            QColor(135, 206, 250, 200),
            QColor(255, 192, 203, 200)
        ]
        
        painter.setPen(Qt.NoPen)
        
        # Draw particles
        particle_count = 20
        for i in range(particle_count):
            color = colors[i % len(colors)]
            painter.setBrush(QBrush(color))
            
            angle = (360 / particle_count) * i + self.click_effect_progress * 360
            particle_distance = (self.click_effect_progress * 100) + 20
            particle_size = 3 + (1.0 - self.click_effect_progress) * 4
            
            particle_x = center_x + math.cos(math.radians(angle)) * particle_distance
            particle_y = center_y + math.sin(math.radians(angle)) * particle_distance
            
            painter.drawEllipse(int(particle_x - particle_size), int(particle_y - particle_size), 
                             int(particle_size * 2), int(particle_size * 2))
        
        # Draw explosion center
        painter.setBrush(QBrush(QColor(255, 255, 255, 200)))
        center_size = 10 + (1.0 - self.click_effect_progress) * 20
        painter.drawEllipse(int(center_x - center_size), int(center_y - center_size), 
                         int(center_size * 2), int(center_size * 2))
    
    def draw_fire_effect(self, painter, center_x, center_y):
        painter.setPen(Qt.NoPen)
        
        flame_colors = [
            QColor(255, 0, 0, 200),
            QColor(255, 165, 0, 200),
            QColor(255, 255, 0, 200)
        ]
        
        flame_count = 12
        for i in range(flame_count):
            color = flame_colors[i % len(flame_colors)]
            painter.setBrush(QBrush(color))
            
            angle = (360 / flame_count) * i + self.click_effect_progress * 360
            flame_distance = 30 + self.click_effect_progress * 80
            flame_size = 5 + self.click_effect_progress * 15
            
            flame_x = center_x + math.cos(math.radians(angle)) * flame_distance
            flame_y = center_y + math.sin(math.radians(angle)) * flame_distance
            
            painter.drawEllipse(int(flame_x - flame_size), int(flame_y - flame_size), 
                             int(flame_size * 2), int(flame_size * 2))
        
        center_flame = QColor(255, 100, 0, 180)
        painter.setBrush(QBrush(center_flame))
        center_size = 15 + (1.0 - self.click_effect_progress) * 25
        painter.drawEllipse(int(center_x - center_size), int(center_y - center_size), 
                         int(center_size * 2), int(center_size * 2))
    
    def draw_frost_effect(self, painter, center_x, center_y):
        frost_color = QColor(135, 206, 250, 180)
        ice_color = QColor(255, 255, 255, 200)
        
        painter.setPen(QPen(frost_color, 2))
        painter.setBrush(Qt.NoBrush)
        
        for i in range(4):
            radius = 40 + (i * 15) + (1.0 - self.click_effect_progress) * 20
            painter.drawEllipse(int(center_x - radius), int(center_y - radius), 
                             int(radius * 2), int(radius * 2))
        
        painter.setPen(Qt.NoPen)
        
        crystal_count = 8
        for i in range(crystal_count):
            angle = (360 / crystal_count) * i + self.click_effect_progress * 360
            crystal_distance = 50 + self.click_effect_progress * 60
            crystal_size = 4 + self.click_effect_progress * 8
            
            crystal_x = center_x + math.cos(math.radians(angle)) * crystal_distance
            crystal_y = center_y + math.sin(math.radians(angle)) * crystal_distance
            
            painter.setBrush(QBrush(ice_color))
            painter.drawEllipse(int(crystal_x - crystal_size), int(crystal_y - crystal_size), 
                             int(crystal_size * 2), int(crystal_size * 2))
    
    def draw_lightning_effect(self, painter, center_x, center_y):
        lightning_color = QColor(255, 255, 0, 220)
        glow_color = QColor(255, 255, 255, 150)
        
        painter.setPen(QPen(lightning_color, 3))
        
        bolt_count = 8
        for i in range(bolt_count):
            angle = (360 / bolt_count) * i + self.click_effect_progress * 360
            bolt_length = 30 + self.click_effect_progress * 70
            
            start_x = center_x + math.cos(math.radians(angle)) * 20
            start_y = center_y + math.sin(math.radians(angle)) * 20
            
            current_x = start_x
            current_y = start_y
            
            segments = 5
            for j in range(segments):
                offset = (j + 1) * (bolt_length / segments)
                jitter = random.uniform(-10, 10)
                
                end_x = center_x + math.cos(math.radians(angle)) * (20 + offset) + jitter
                end_y = center_y + math.sin(math.radians(angle)) * (20 + offset) + jitter
                
                painter.drawLine(int(current_x), int(current_y), int(end_x), int(end_y))
                current_x = end_x
                current_y = end_y
        
        painter.setPen(QPen(glow_color, 1))
        glow_radius = 60 + (1.0 - self.click_effect_progress) * 30
        painter.drawEllipse(int(center_x - glow_radius), int(center_y - glow_radius), 
                         int(glow_radius * 2), int(glow_radius * 2))
    
    def draw_heart_effect(self, painter, center_x, center_y):
        heart_color = QColor(255, 105, 180, 200)
        pink_color = QColor(255, 182, 193, 180)
        
        painter.setPen(Qt.NoPen)
        
        heart_count = 8
        for i in range(heart_count):
            angle = (360 / heart_count) * i + self.click_effect_progress * 360
            heart_distance = 40 + self.click_effect_progress * 70
            heart_size = 8 + self.click_effect_progress * 12
            
            heart_x = center_x + math.cos(math.radians(angle)) * heart_distance
            heart_y = center_y + math.sin(math.radians(angle)) * heart_distance
            
            painter.setBrush(QBrush(heart_color))
            
            heart_polygon = QPolygonF()
            scale = heart_size / 10
            
            heart_polygon << QPoint(int(heart_x), int(heart_y - 10 * scale))
            heart_polygon << QPoint(int(heart_x + 10 * scale), int(heart_y - 5 * scale))
            heart_polygon << QPoint(int(heart_x + 10 * scale), int(heart_y + 5 * scale))
            heart_polygon << QPoint(int(heart_x), int(heart_y + 10 * scale))
            heart_polygon << QPoint(int(heart_x - 10 * scale), int(heart_y + 5 * scale))
            heart_polygon << QPoint(int(heart_x - 10 * scale), int(heart_y - 5 * scale))
            
            painter.drawPolygon(heart_polygon)
        
        painter.setPen(QPen(pink_color, 2))
        painter.setBrush(Qt.NoBrush)
        glow_radius = 70 + (1.0 - self.click_effect_progress) * 35
        painter.drawEllipse(int(center_x - glow_radius), int(center_y - glow_radius), 
                         int(glow_radius * 2), int(glow_radius * 2))
        
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            if hasattr(self, 'effects_enabled') and self.effects_enabled:
                self.trigger_click_effect()
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        elif event.button() == Qt.RightButton:
            self.show_context_menu(event.globalPos())
            event.accept()
            
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and self.drag_position:
            self.move(event.globalPos() - self.drag_position)
            event.accept()
            
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = None
            event.accept()
            
    def mouseDoubleClickEvent(self, event):
        self.toggle_control_panel()
        event.accept()
        
    def enterEvent(self, event):
        if hasattr(self, 'panel_hover_effect') and self.panel_hover_effect:
            if not self.settings_window.isVisible():
                self.panel_hover_timer.start(self.panel_hover_delay)
        event.accept()
    
    def show_panel_on_hover(self):
        if not self.settings_window.isVisible():
            self.settings_window.show()
    
    def leaveEvent(self, event):
        self.panel_hover_timer.stop()
        event.accept()
        
    def trigger_click_effect(self):
        self.click_effect_active = True
        self.click_effect_progress = 0.0
        
        effect_types = list(self.effect_types.values())
        self.current_effect = random.choice(effect_types)
        
        self.click_effect_timer.start(30)
        
    def hide_click_effect(self):
        self.click_effect_progress += 0.02
        
        if self.click_effect_progress >= 1.0:
            self.click_effect_active = False
            self.click_effect_timer.stop()
        else:
            self.click_effect_timer.start(30)
            
        self.update_taiji_display()
        
    def show_context_menu(self, pos):
        menu = QMenu()

        quick_launch_action = QAction("快速启动", self)
        quick_launch_action.triggered.connect(lambda: self.show_tab(0))
        menu.addAction(quick_launch_action)
        
        notes_action = QAction("随手记录", self)
        notes_action.triggered.connect(lambda: self.show_tab(1))
        menu.addAction(notes_action)
        
        reminders_action = QAction("定时提醒", self)
        reminders_action.triggered.connect(lambda: self.show_tab(2))
        menu.addAction(reminders_action)
        
        todo_action = QAction("待办清单", self)
        todo_action.triggered.connect(lambda: self.show_tab(3))
        menu.addAction(todo_action)
        
        windows_action = QAction("电脑控制", self)
        windows_action.triggered.connect(lambda: self.show_tab(4))
        menu.addAction(windows_action)
        
        health_action = QAction("健康提醒", self)
        health_action.triggered.connect(lambda: self.show_tab(5))
        menu.addAction(health_action)
        
        ai_companion_action = QAction("AI陪伴", self)
        ai_companion_action.triggered.connect(lambda: self.show_tab(6))
        menu.addAction(ai_companion_action)
        
        settings_tab_action = QAction("Tai Chi Settings", self)
        settings_tab_action.triggered.connect(lambda: self.show_tab(7))
        menu.addAction(settings_tab_action)
        
        menu.addSeparator()
        
        show_action = QAction("显示", self)
        show_action.triggered.connect(self.show)
        menu.addAction(show_action)
        
        hide_action = QAction("隐藏", self)
        hide_action.triggered.connect(self.hide)
        menu.addAction(hide_action)
        
        menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        menu.addAction(exit_action)
        
        menu.exec_(pos)
        
    def change_opacity(self, value):
        self.opacity = value / 100.0
        self.setWindowOpacity(self.opacity)
        self.opacity_value_label.setText(f"{value}%")
        
        if not hasattr(self, 'settings_save_timer'):
            self.settings_save_timer = QTimer()
            self.settings_save_timer.setSingleShot(True)
            self.settings_save_timer.timeout.connect(self._save_settings_delayed)
        
        self.settings_save_timer.start(500)
    
    def change_control_panel_opacity(self, value):
        opacity = value / 100.0
        if hasattr(self, 'settings_window'):
            self.settings_window.setWindowOpacity(opacity)
        self.control_panel_opacity_value_label.setText(f"{value}%")
        
        if not hasattr(self, 'settings_save_timer'):
            self.settings_save_timer = QTimer()
            self.settings_save_timer.setSingleShot(True)
            self.settings_save_timer.timeout.connect(self._save_settings_delayed)
        
        self.settings_save_timer.start(500)
    

    
    def change_autosave_frequency(self, index):
        self.autosave_params['frequency'] = index
        # 保存设置
        if not hasattr(self, 'settings_save_timer'):
            self.settings_save_timer = QTimer()
            self.settings_save_timer.setSingleShot(True)
            self.settings_save_timer.timeout.connect(self._save_settings_delayed)
        
        self.settings_save_timer.start(500)
    
    def change_autosave_time(self, time):
        self.autosave_params['time'] = time.toString("HH:mm")
        # 保存设置
        if not hasattr(self, 'settings_save_timer'):
            self.settings_save_timer = QTimer()
            self.settings_save_timer.setSingleShot(True)
            self.settings_save_timer.timeout.connect(self._save_settings_delayed)
        
        self.settings_save_timer.start(500)
    
    def change_notes_autosave_freq(self, index):
        if not hasattr(self, 'notes_autosave_params'):
            self.notes_autosave_params = {'frequency': 0, 'time': '23:00'}
        self.notes_autosave_params['frequency'] = index
        self.update_notes_autosave_timer()
        # 保存设置
        if not hasattr(self, 'settings_save_timer'):
            self.settings_save_timer = QTimer()
            self.settings_save_timer.setSingleShot(True)
            self.settings_save_timer.timeout.connect(self._save_settings_delayed)
        
        self.settings_save_timer.start(500)
    
    def change_notes_autosave_time(self, time):
        if not hasattr(self, 'notes_autosave_params'):
            self.notes_autosave_params = {'frequency': 0, 'time': '23:00'}
        self.notes_autosave_params['time'] = time.toString("HH:mm")
        self.update_notes_autosave_timer()
        # 保存设置
        if not hasattr(self, 'settings_save_timer'):
            self.settings_save_timer = QTimer()
            self.settings_save_timer.setSingleShot(True)
            self.settings_save_timer.timeout.connect(self._save_settings_delayed)
        
        self.settings_save_timer.start(500)
    
    def update_notes_autosave_timer(self):
        if not hasattr(self, 'notes_autosave_params'):
            return
        
        if not hasattr(self, 'notes_autosave_timer'):
            self.notes_autosave_timer = QTimer()
            self.notes_autosave_timer.timeout.connect(self.perform_notes_autosave)
        
        self.notes_autosave_timer.stop()
        
        frequency = self.notes_autosave_params.get('frequency', 0)
        if frequency == 0:
            return
        
        time_str = self.notes_autosave_params.get('time', '23:00')
        hour, minute = map(int, time_str.split(':'))
        
        current_time = time.localtime()
        current_hour = current_time.tm_hour
        current_minute = current_time.tm_min
        
        target_seconds = hour * 3600 + minute * 60
        current_seconds = current_hour * 3600 + current_minute * 60
        
        if current_seconds >= target_seconds:
            if frequency == 1:
                target_seconds += 24 * 3600
            elif frequency == 2:
                target_seconds += 7 * 24 * 3600
            elif frequency == 3:
                target_seconds += 30 * 24 * 3600
        
        delay = target_seconds - current_seconds
        self.notes_autosave_timer.start(delay * 1000)
    
    def perform_notes_autosave(self):
        if not self.notes:
            return
        
        try:
            current_date = time.strftime('%Y%m%d')
            
            if self.notes_autosave_format_json.isChecked():
                json_filename = f"随手记录-{current_date}.json"
                json_path = os.path.join(self.data_dir, json_filename)
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(self.notes, f, ensure_ascii=False, indent=2)
            
            if self.notes_autosave_format_excel.isChecked():
                excel_filename = f"随手记录-{current_date}.xlsx"
                excel_path = os.path.join(self.data_dir, excel_filename)
                
                from openpyxl import Workbook
                from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
                
                wb = Workbook()
                ws = wb.active
                ws.title = "随手记录"
                
                header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                header_font = Font(bold=True, size=12, color="FFFFFF")
                header_alignment = Alignment(horizontal="center", vertical="center")
                
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                
                ws.append(["时间", "内容"])
                for cell in ws[1]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = header_alignment
                    cell.border = thin_border
                
                for note in self.notes:
                    row = ws.max_row + 1
                    ws.append([note.get('created_time', ''), note.get('content', '')])
                    for cell in ws[row]:
                        cell.border = thin_border
                        cell.alignment = Alignment(vertical='top', wrap_text=True)
                
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if cell.value:
                                cell_str = str(cell.value)
                                chinese_chars = sum(1 for c in cell_str if '\u4e00' <= c <= '\u9fff')
                                english_chars = len(cell_str) - chinese_chars
                                length = chinese_chars * 2 + english_chars
                                if length > max_length:
                                    max_length = length
                        except:
                            pass
                    if column_letter == 'A':
                        adjusted_width = max(20, min(max_length + 2, 25))
                    else:
                        adjusted_width = max(30, min(max_length + 2, 80))
                    ws.column_dimensions[column_letter].width = adjusted_width
                
                ws.freeze_panes = 'A2'
                ws.row_dimensions[1].height = 25
                
                wb.save(excel_path)
            
            self.tray_icon.showMessage("成功", "随手记录自动保存成功", QSystemTrayIcon.Information, 3000)
            
            self.update_notes_autosave_timer()
        except Exception as e:
            self.tray_icon.showMessage("错误", f"自动保存失败: {str(e)}", QSystemTrayIcon.Error, 3000)
    
    def check_autosave(self):
        """检查是否需要执行定期保存"""
        if self.autosave_params['frequency'] == 0:
            return  # 不自动保存
        
        now = QDateTime.currentDateTime()
        current_time = now.time().toString("HH:mm")
        
        # 检查是否到达设定的保存时间
        if current_time != self.autosave_params['time']:
            return
        
        # 检查是否需要在当前时间保存
        should_save = False
        
        if self.autosave_params['frequency'] == 1:  # 每日
            should_save = True
        elif self.autosave_params['frequency'] == 2:  # 每周
            # 每周一保存
            if now.date().dayOfWeek() == 1:
                should_save = True
        elif self.autosave_params['frequency'] == 3:  # 每月
            # 每月1号保存
            if now.date().day() == 1:
                should_save = True
        
        if should_save:
            self.autosave_notes()
    
    def autosave_notes(self):
        """执行定期保存操作"""
        try:
            self.save_notes()
            print("定期保存记录成功")
            # 可以添加一个通知，告知用户保存成功
        except Exception as e:
            print(f"定期保存记录失败: {e}")
    
    def _save_settings_delayed(self):
        self.save_settings_to_config()
        
    def change_window_size(self, value):
        self.taiji_size = value
        cm_value = value / self.screen_dpi * 2.54
        self.size_value_label.setText(f"{cm_value:.1f}cm")
        
        screen = QApplication.desktop().screenGeometry()
        window_size = self.taiji_size + self.reminder_radius * 2 + 100
        
        offset_cm = 150
        self.setGeometry(screen.width() - window_size - offset_cm, screen.height() - window_size - offset_cm, window_size, window_size)
        
        taiji_offset = self.reminder_radius + 50
        self.taiji_label.setGeometry(taiji_offset, taiji_offset, self.taiji_size, self.taiji_size)
        
        for i, label in enumerate(self.reminder_labels):
            angle = (2 * math.pi * i) / self.reminder_label_count
            center_x = taiji_offset + self.taiji_size / 2
            center_y = taiji_offset + self.taiji_size / 2
            x = center_x + self.reminder_radius * math.cos(angle) - 60
            y = center_y + self.reminder_radius * math.sin(angle) - 25
            label.setGeometry(int(x), int(y), 84, 35)
        
        self.update_taiji_display()
        
        if not hasattr(self, 'settings_save_timer'):
            self.settings_save_timer = QTimer()
            self.settings_save_timer.setSingleShot(True)
            self.settings_save_timer.timeout.connect(self._save_settings_delayed)
        
        self.settings_save_timer.start(500)
        
    def toggle_control_panel(self):
        if self.settings_window.isVisible():
            self.settings_window.hide()
        else:
            self.settings_window.show()
            
    def toggle_effects(self, state):
        self.effects_enabled = bool(state)
        self.save_settings_to_config()
    
    def toggle_autostart(self, state):
        self.autostart_enabled = bool(state)
        if self.autostart_enabled:
            self.enable_autostart()
        else:
            self.disable_autostart()
        self.save_settings_to_config()
    
    def toggle_panel_hover_effect(self, state):
        self.panel_hover_effect = bool(state)
        if self.panel_hover_effect:
            # 确保控制面板显示出来，无论当前状态如何
            if hasattr(self, 'settings_window'):
                # 确保窗口显示
                if not self.settings_window.isVisible():
                    self.settings_window.show()
                # 确保窗口不是最小化状态
                self.settings_window.showNormal()
                # 确保窗口获得焦点并显示在最前面
                self.settings_window.activateWindow()
                self.settings_window.raise_()
        self.save_settings_to_config()
    
    def change_panel_hover_delay(self, value):
        self.panel_hover_delay = value
        self.delay_value_label.setText(f"{value/1000:.1f}秒")
        
        if not hasattr(self, 'settings_save_timer'):
            self.settings_save_timer = QTimer()
            self.settings_save_timer.setSingleShot(True)
            self.settings_save_timer.timeout.connect(self._save_settings_delayed)
        
        self.settings_save_timer.start(500)
    
    def enable_autostart(self):
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
            exe_path = sys.executable
            winreg.SetValueEx(key, "TaijiDesktopPet", 0, winreg.REG_SZ, f'"{exe_path}" "{os.path.abspath(__file__)}"')
            winreg.CloseKey(key)
            self.tray_icon.showMessage("开机自启动", "已启用开机自启动", QSystemTrayIcon.Information, 3000)
        except Exception as e:
            self.log_error("启用开机自启动失败", e)
            self.tray_icon.showMessage("错误", f"启用开机自启动失败: {e}", QSystemTrayIcon.Warning, 5000)
    
    def disable_autostart(self):
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(key, "TaijiDesktopPet")
            winreg.CloseKey(key)
            self.tray_icon.showMessage("开机自启动", "已禁用开机自启动", QSystemTrayIcon.Information, 3000)
        except FileNotFoundError:
            pass
        except Exception as e:
            self.log_error("禁用开机自启动失败", e)
            self.tray_icon.showMessage("错误", f"禁用开机自启动失败: {e}", QSystemTrayIcon.Warning, 5000)
    
    def change_effect_type(self, effect_name):
        self.current_effect = self.EFFECT_TYPES[effect_name]
        self.save_settings_to_config()
        
    def check_performance(self):
        cpu_percent = psutil.cpu_percent(interval=None)
        
        if cpu_percent > self.performance_params['cpu_threshold']:
            if self.current_fps != self.performance_params['energy_save_fps']:
                self.current_fps = self.performance_params['energy_save_fps']
                self.animation_timer.setInterval(int(1000 / self.current_fps))
        else:
            if self.current_fps != self.performance_params['base_fps']:
                self.current_fps = self.performance_params['base_fps']
                self.animation_timer.setInterval(int(1000 / self.current_fps))
                
    def change_rotation_speed(self, value):
        self.animation_params['rotation_speed'] = value / 100.0
        self.rotation_value_label.setText(f"{self.animation_params['rotation_speed']:.0f}圈/秒")
        
        if not hasattr(self, 'settings_save_timer'):
            self.settings_save_timer = QTimer()
            self.settings_save_timer.setSingleShot(True)
            self.settings_save_timer.timeout.connect(self._save_settings_delayed)
        
        self.settings_save_timer.start(500)
        
    def launch_application(self, command):
        import subprocess
        import os
        try:
            if os.path.exists(command):
                os.startfile(command)
            else:
                subprocess.Popen(command, shell=True)
        except Exception as e:
            print(f"启动应用程序失败: {e}")
    
    def clean_recycle_bin(self):
        import subprocess
        try:
            subprocess.run(['powershell', '-Command', 'Clear-RecycleBin', '-Force'], 
                          check=True, capture_output=True)
            self.last_clean_time = time.time()
            self.tray_icon.showMessage("清理完成", "回收站已清空", QSystemTrayIcon.Information, 10000)
        except Exception as e:
            print(f"清理回收站失败: {e}")
            self.tray_icon.showMessage("清理失败", f"无法清空回收站: {e}", QSystemTrayIcon.Warning, 10000)
    
    def clean_program_memory(self):
        try:
            import gc
            gc.collect()
            
            # 清理图像缓存
            if hasattr(self, 'image_cache'):
                cache_size = len(self.image_cache)
                if cache_size > 50:  # 减少缓存大小，从90改为50
                    keys_to_remove = list(self.image_cache.keys())[:cache_size // 2]
                    for key in keys_to_remove:
                        del self.image_cache[key]
            
            # Clear Tai Chi image cache
            if hasattr(self, 'pixmap_cache'):
                cache_size = len(self.pixmap_cache)
                if cache_size > 100:  # 减少缓存大小，从180改为100
                    keys_to_remove = list(self.pixmap_cache.keys())[:cache_size // 2]
                    for key in keys_to_remove:
                        if key in self.pixmap_cache:
                            del self.pixmap_cache[key]
                    # 同时清理缓存顺序列表
                    self.pixmap_cache_order = [key for key in self.pixmap_cache_order if key not in keys_to_remove]
            
            # 清理其他可能的缓存
            if hasattr(self, 'cached_scaled_pixmap'):
                self.cached_scaled_pixmap = None
            
            self.last_memory_clean_time = time.time()
            print(f"内存清理完成: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        except Exception as e:
            print(f"清理内存失败: {e}")
    
    def toggle_auto_clean_memory(self, state):
        self.auto_clean_memory = bool(state)
        if self.auto_clean_memory:
            if self.last_memory_clean_time is None:
                self.last_memory_clean_time = time.time()
            self.memory_clean_timer.start(self.memory_clean_interval * 60 * 1000)
            print(f"自动清理内存已启用，间隔: {self.memory_clean_interval}分钟")
        else:
            self.memory_clean_timer.stop()
            print("自动清理内存已禁用")
    
    def change_memory_clean_interval(self, value):
        self.memory_clean_interval = value
        if self.auto_clean_memory:
            self.memory_clean_timer.stop()
            self.memory_clean_timer.start(self.memory_clean_interval * 60 * 1000)
            print(f"内存清理间隔已更新为: {self.memory_clean_interval}分钟")
            
    def toggle_auto_clean(self, state):
        self.recycle_params['auto_clean_enabled'] = bool(state)
        if self.recycle_params['auto_clean_enabled']:
            if self.last_clean_time is None:
                self.last_clean_time = time.time()
            self.recycle_timer.start(60000)
        else:
            self.recycle_timer.stop()
            
    def change_clean_interval(self, value):
        self.recycle_params['clean_interval'] = value
        
    def check_auto_clean(self):
        if not self.recycle_params['auto_clean_enabled']:
            return
            
        if self.last_clean_time is None:
            self.last_clean_time = time.time()
            return
            
        elapsed_hours = (time.time() - self.last_clean_time) / 3600
        
        if elapsed_hours >= self.recycle_params['clean_interval']:
            self.clean_recycle_bin()
            
    def lock_screen(self):
        import subprocess
        try:
            subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'], check=True)
        except Exception as e:
            print(f"锁定屏幕失败: {e}")
            
    def sleep_computer(self):
        try:
            # 使用 ctypes 来执行休眠命令，请求管理员权限
            # 注意：SetSuspendState 函数的参数：
            # 第一个参数：0 = 休眠，1 = 待机，2 = 关机
            # 第二个参数：1 = 强制，0 = 不强制
            # 第三个参数：0 = 禁用唤醒定时器，1 = 启用唤醒定时器
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "rundll32.exe", "powrprof.dll,SetSuspendState 0,1,0", None, 1)
        except Exception as e:
            print(f"睡眠失败: {e}")
            # 如果上述方法失败，尝试使用另一种方式
            try:
                # 直接使用 powrprof.dll 中的函数
                powrprof = ctypes.WinDLL('powrprof.dll')
                # SetSuspendState 函数定义
                powrprof.SetSuspendState.argtypes = [ctypes.c_bool, ctypes.c_bool, ctypes.c_bool]
                powrprof.SetSuspendState.restype = ctypes.c_bool
                # 调用函数：休眠，强制，禁用唤醒定时器
                result = powrprof.SetSuspendState(False, True, False)
                if not result:
                    print(f"睡眠失败: 函数调用返回 False")
            except Exception as e2:
                print(f"备用睡眠方法失败: {e2}")
    
    def open_task_manager(self):
        try:
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "taskmgr.exe", None, None, 1)
        except Exception as e:
            print(f"打开任务管理器失败: {e}")
    
    def open_calculator(self):
        try:
            subprocess.Popen('calc.exe')
        except Exception as e:
            print(f"打开计算器失败: {e}")
    
    def open_cmd(self):
        try:
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", None, None, 1)
        except Exception as e:
            print(f"打开CMD失败: {e}")
    
    def open_computer_management(self):
        try:
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "compmgmt.msc", None, None, 1)
        except Exception as e:
            print(f"打开计算机管理失败: {e}")
    
    def open_control_panel(self):
        import subprocess
        try:
            subprocess.Popen('control.exe')
        except Exception as e:
            print(f"打开控制面板失败: {e}")
    
    def open_registry_editor(self):
        try:
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "regedit.exe", None, None, 1)
        except Exception as e:
            print(f"打开注册表编辑器失败: {e}")
    
    def open_notepad(self):
        try:
            subprocess.Popen('notepad.exe')
        except Exception as e:
            print(f"打开记事本失败: {e}")
    
    def open_personalization(self):
        try:
            subprocess.Popen('control.exe /name Microsoft.Personalization')
        except Exception as e:
            print(f"打开桌面个性化失败: {e}")
    
    def restart_computer(self):
        try:
            # 添加 /f 参数强制执行，无需弹出对话框
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "shutdown.exe", "/r /t 0 /f", None, 1)
        except Exception as e:
            print(f"重启失败: {e}")
    
    def shutdown_computer(self):
        try:
            # 添加 /f 参数强制执行，无需弹出对话框
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "shutdown.exe", "/s /t 0 /f", None, 1)
        except Exception as e:
            print(f"关机失败: {e}")
    
    def turn_off_display(self):
        try:
            ctypes.windll.user32.SendMessageW(65535, 274, 61808, 2)
            if self.power_params['display_off_enabled']:
                minutes = self.power_params['display_off_minutes']
                self.display_off_timer.start(minutes * 60 * 1000)
        except Exception as e:
            print(f"关闭显示器失败: {e}")
            
    def toggle_display_off(self, state):
        self.power_params['display_off_enabled'] = bool(state)
        if self.power_params['display_off_enabled']:
            minutes = self.power_params['display_off_minutes']
            self.display_off_timer.start(minutes * 60 * 1000)
        else:
            self.display_off_timer.stop()
            
    def change_display_off_minutes(self, value):
        self.power_params['display_off_minutes'] = value
        if self.power_params['display_off_enabled']:
            self.display_off_timer.stop()
            self.display_off_timer.start(value * 60 * 1000)
            
    def toggle_sleep(self, state):
        self.power_params['sleep_enabled'] = bool(state)
        if self.power_params['sleep_enabled']:
            minutes = self.power_params['sleep_minutes']
            self.sleep_timer.start(minutes * 60 * 1000)
        else:
            self.sleep_timer.stop()
            
    def change_sleep_minutes(self, value):
        self.power_params['sleep_minutes'] = value
        if self.power_params['sleep_enabled']:
            self.sleep_timer.stop()
            self.sleep_timer.start(value * 60 * 1000)
            
    def toggle_shutdown(self, state):
        self.power_params['shutdown_enabled'] = bool(state)
        if self.power_params['shutdown_enabled']:
            minutes = self.power_params['shutdown_minutes']
            self.shutdown_timer.start(minutes * 60 * 1000)
        else:
            self.shutdown_timer.stop()
            
    def change_shutdown_minutes(self, value):
        self.power_params['shutdown_minutes'] = value
        if self.power_params['shutdown_enabled']:
            self.shutdown_timer.stop()
            self.shutdown_timer.start(value * 60 * 1000)
            
    def execute_shutdown(self):
        try:
            self.shutdown_computer()
        except Exception as e:
            print(f"执行定时关机失败: {e}")
            
    def toggle_prevent_sleep(self, state):
        import ctypes
        self.power_params['prevent_sleep'] = bool(state)
        try:
            if self.power_params['prevent_sleep']:
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 | 0x00000001)
                self.prevent_sleep_timer.start(30000)
            else:
                self.prevent_sleep_timer.stop()
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
        except Exception as e:
            print(f"设置阻止休眠失败: {e}")
            
    def maintain_prevent_sleep(self):
        try:
            if self.power_params['prevent_sleep']:
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 | 0x00000001)
        except Exception as e:
            print(f"维持阻止休眠失败: {e}")
            
    def toggle_topmost(self, state):
        if state == Qt.Checked:
            self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        else:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowStaysOnTopHint)
        self.show()
        
    def focusInEvent(self, event):
        if self.last_focus_lost_time:
            elapsed = time.time() - self.last_focus_lost_time
            if elapsed > self.performance_params['sleep_timeout']:
                self.wake_from_sleep()
        event.accept()
        
    def focusOutEvent(self, event):
        self.last_focus_lost_time = time.time()
        event.accept()
        
    def wake_from_sleep(self):
        self.is_sleeping = False
        self.animation_timer.start(int(1000 / self.current_fps))
        
    def enter_sleep_mode(self):
        self.is_sleeping = True
        self.animation_timer.stop()
    
    def process_file_drop(self, file_path):
        import shutil
        
        file_ext = os.path.splitext(file_path)[1].lower()
        supported_extensions = ['.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.pdf', '.txt', '.jpg', '.png', '.mp3', '.mp4', '.rar', '.zip', '.7z']
        
        if file_ext not in supported_extensions:
            self.tray_icon.showMessage("不支持", f"不支持的文件类型: {file_ext}", QSystemTrayIcon.Warning, 10000)
            return
        
        target_dir = r"D:\Taiji-data"
        
        if not os.path.exists(target_dir):
            try:
                os.makedirs(target_dir)
            except Exception as e:
                self.tray_icon.showMessage("创建目录失败", f"无法创建目录 {target_dir}: {e}", QSystemTrayIcon.Warning, 10000)
                return
        
        file_name = os.path.basename(file_path)
        name, ext = os.path.splitext(file_name)
        
        date_str = time.strftime("%Y%m%d")
        new_file_name = f"{date_str}-{name}{ext}"
        new_file_path = os.path.join(target_dir, new_file_name)
        
        if os.path.exists(new_file_path):
            counter = 1
            while os.path.exists(new_file_path):
                new_file_name = f"{date_str}-{name}_{counter}{ext}"
                new_file_path = os.path.join(target_dir, new_file_name)
                counter += 1
        
        try:
            shutil.move(file_path, new_file_path)
            self.tray_icon.showMessage("移动成功", f"已移动到: {new_file_name}", QSystemTrayIcon.Information, 10000)
        except Exception as e:
            self.tray_icon.showMessage("移动失败", f"无法移动文件: {e}", QSystemTrayIcon.Warning, 10000)
    
    def closeEvent(self, event):
        selected_index = 0
        for i, btn in enumerate(self.week_buttons):
            if btn.isChecked():
                selected_index = i
                break
        
        date_str = self.week_dates[selected_index].toString("yyyy-MM-dd")
        self.save_todo_to_database(date_str)
        
        self.tray_icon.hide()
        event.accept()
    
    def toggle_hourly_chime(self, state):
        self.health_params['hourly_enabled'] = (state == Qt.Checked)
        self.save_health_settings()
    
    def toggle_hourly_sound(self, state):
        self.health_params['hourly_sound'] = (state == Qt.Checked)
        self.save_health_settings()
    
    def toggle_hourly_clock(self, state):
        self.health_params['hourly_clock_enabled'] = (state == Qt.Checked)
        if self.health_params['hourly_clock_enabled']:
            if self.hourly_clock_window is None:
                self.hourly_clock_window = HourlyClockWindow(self, self.health_params.get('hourly_clock_color', '#2196F3'))
                # 设置时钟位置在显示器右上角附近
                screen = QApplication.desktop().screenGeometry()
                clock_width = 200
                clock_height = 100
                offset_cm = 50  # 偏移量，使时钟更靠近右上角
                self.hourly_clock_window.setGeometry(screen.width() - clock_width - offset_cm, 
                                                     offset_cm, 
                                                     clock_width, clock_height)
                self.hourly_clock_window.show()
        else:
            if self.hourly_clock_window is not None:
                self.hourly_clock_window.close()
                self.hourly_clock_window = None
        self.save_health_settings()
    
    def choose_hourly_clock_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            color_hex = color.name()
            self.health_params['hourly_clock_color'] = color_hex
            self.hourly_clock_color_btn.setStyleSheet(f"background-color: {color_hex}; border: 1px solid #999;")
            if self.hourly_clock_window is not None:
                self.hourly_clock_window.set_text_color(color_hex)
            self.save_health_settings()
    
    def change_hourly_clock_size(self, value):
        self.health_params['hourly_clock_size'] = value
        if self.hourly_clock_window is not None:
            self.hourly_clock_window.set_font_size(value)
        self.save_health_settings()
    
    def toggle_eyenurse(self, state):
        self.health_params['eyenurse_enabled'] = bool(state)
        if self.health_params['eyenurse_enabled']:
            self.eyenurse_timer.start(self.health_params['eyenurse_interval'] * 60 * 1000)
        else:
            self.eyenurse_timer.stop()
        self.save_health_settings()
    
    def change_eyenurse_interval(self, value):
        self.health_params['eyenurse_interval'] = value
        if self.health_params['eyenurse_enabled']:
            self.eyenurse_timer.stop()
            self.eyenurse_timer.start(value * 60 * 1000)
        self.save_health_settings()
    
    def change_eyenurse_break_duration(self, value):
        self.health_params['eyenurse_break_minutes'] = value
        self.save_health_settings()
    
    def trigger_eyenurse_break(self):
        self.eyenurse_timer.stop()
        if self.health_params['eyenurse_enabled']:
            image_path = os.path.join(self.data_dir, "xiuxi.jpg")
            if os.path.exists(image_path):
                if self.eyenurse_window is not None:
                    self.eyenurse_window.close()
                self.eyenurse_window = EyeNurseWindow(image_path, self.health_params['eyenurse_break_minutes'], self, self.on_eyenurse_break_end)
                self.eyenurse_window.start_countdown()
    
    def on_eyenurse_break_end(self):
        if self.health_params['eyenurse_enabled']:
            self.eyenurse_timer.start(self.health_params['eyenurse_interval'] * 60 * 1000)
    
    def check_hourly_chime(self):
        if not self.health_params['hourly_enabled']:
            return
        
        current_time = time.localtime()
        current_hour = current_time.tm_hour
        current_minute = current_time.tm_min
        current_second = current_time.tm_sec
        
        if current_minute == 0 and current_second == 0:
            if self.last_hourly_chime != current_hour:
                self.last_hourly_chime = current_hour
                self.trigger_hourly_chime(current_hour)
    
    def trigger_hourly_chime(self, hour):
        if self.health_params['hourly_sound']:
            self.play_hourly_sound()
        
        time_str = f"{hour:02d}:00"
        if hasattr(self, 'hourly_time_label'):
            self.hourly_time_label.setText(f"当前时间: {time_str}")
        self.show_hourly_chime_display(time_str)
    
    def play_hourly_sound(self):
        try:
            import winsound
            winsound.Beep(800, 200)
        except Exception as e:
            print(f"播放提示音失败: {e}")
    
    def show_hourly_chime_display(self, time_str):
        if hasattr(self, 'hourly_chime_labels'):
            for label in self.hourly_chime_labels:
                label.deleteLater()
        
        self.hourly_chime_labels = []
        
        screen = QApplication.desktop().screenGeometry()
        offset_cm = 302
        
        num_labels = 4
        angle_step = 360 / num_labels
        radius = 150
        
        for i in range(num_labels):
            angle = angle_step * i - 90
            angle_rad = math.radians(angle)
            
            x = screen.width() - offset_cm + radius * math.cos(angle_rad) - 50
            y = screen.height() - offset_cm + radius * math.sin(angle_rad) - 20
            
            label = QLabel(self)
            label.setText(time_str)
            label.setStyleSheet("""
                QLabel {
                    font-size: 24px;
                    font-weight: bold;
                    color: #FF9800;
                    background-color: rgba(255, 255, 255, 0.9);
                    border: 1px solid #FF9800;
                    border-radius: 7px;
                    padding: 5px 20px;
                }
            """)
            label.setAlignment(Qt.AlignCenter)
            label.setGeometry(int(x), int(y), 70, 28)
            label.show()
            
            self.hourly_chime_labels.append(label)
        
        QTimer.singleShot(10000, self.hide_hourly_chime_display)
    
    def hide_hourly_chime_display(self):
        if hasattr(self, 'hourly_chime_labels'):
            for label in self.hourly_chime_labels:
                label.deleteLater()
            self.hourly_chime_labels = []
    
    def save_health_settings(self):
        config = self.load_config()
        config['health_params'] = self.health_params
        self.save_config(config)
    
    def add_countdown_event(self):
        name = self.countdown_name_edit.text().strip()
        date = self.countdown_date_edit.date().toString("yyyy-MM-dd")
        
        if not name:
            return
        
        event = {
            'name': name,
            'date': date
        }
        
        self.countdown_events.append(event)
        self.create_countdown_widget(event)
        self.save_countdown_events()
        
        self.countdown_name_edit.clear()
    
    def create_countdown_widget(self, event):
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(0, 2, 0, 2)
        
        name_label = QLabel(event['name'])
        name_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #333;")
        name_label.setFixedWidth(150)
        layout.addWidget(name_label)
        
        date_label = QLabel(f"设定日期: {event['date']}")
        date_label.setStyleSheet("font-size: 13px; color: #666;")
        layout.addWidget(date_label)
        
        remaining_label = QLabel()
        remaining_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #4CAF50;")
        layout.addWidget(remaining_label)
        
        delete_btn = QPushButton("Delete")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 3px 8px;
                border-radius: 2px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QPushButton:pressed {
                background-color: #c62828;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_countdown_event(event, widget))
        layout.addWidget(delete_btn)
        
        layout.addStretch()
        widget.setLayout(layout)
        
        self.countdown_list_layout.addWidget(widget)
        self.countdown_widgets.append({'widget': widget, 'event': event, 'remaining_label': remaining_label})
        
        self.update_countdown_display()
    
    def delete_countdown_event(self, event, widget):
        if event in self.countdown_events:
            self.countdown_events.remove(event)
        
        for item in self.countdown_widgets:
            if item['widget'] == widget:
                self.countdown_widgets.remove(item)
                break
        
        widget.deleteLater()
        self.save_countdown_events()
    
    def update_countdown_display(self):
        today = QDate.currentDate()
        
        for item in self.countdown_widgets:
            event = item['event']
            remaining_label = item['remaining_label']
            
            target_date = QDate.fromString(event['date'], "yyyy-MM-dd")
            days = today.daysTo(target_date)
            
            if days > 0:
                remaining_label.setText(f"倒数日: 还有 {days} 天")
                remaining_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #4CAF50;")
            elif days == 0:
                remaining_label.setText("就是今天！")
                remaining_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #FF9800;")
            else:
                remaining_label.setText(f"纪念日: 已过去 {-days} 天")
                remaining_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #2196F3;")
    
    def save_countdown_events(self):
        config = self.load_config()
        config['countdown_events'] = self.countdown_events
        self.save_config(config)
    
    def add_habit(self):
        name = self.habit_name_edit.text().strip()
        target_days = self.habit_target_spinbox.value()
        
        if not name:
            return
        
        habit = {
            'name': name,
            'target_days': target_days,
            'completed_days': 0,
            'start_date': self.habit_date_edit.date().toString("yyyy-MM-dd"),
            'last_check_date': None,
            'check_in_dates': []
        }
        
        self.habits.append(habit)
        self.create_habit_widget(habit)
        self.save_habits()
        
        self.habit_name_edit.clear()
    
    def create_habit_widget(self, habit):
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(0, 2, 0, 2)
        
        name_label = QLabel(habit['name'])
        name_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #333;")
        name_label.setFixedWidth(150)
        layout.addWidget(name_label)
        
        progress_label = QLabel()
        progress_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #4CAF50;")
        layout.addWidget(progress_label)
        
        # 添加开始日期标签
        start_date_label = QLabel(f"开始: {habit['start_date']}")
        start_date_label.setStyleSheet("font-size: 11px; color: #999;")
        start_date_label.setFixedWidth(100)
        layout.addWidget(start_date_label)
        
        check_in_btn = QPushButton("Check In")
        check_in_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 3px 8px;
                border-radius: 2px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        check_in_btn.clicked.connect(lambda: self.check_in_habit(habit, widget, check_in_btn))
        layout.addWidget(check_in_btn)
        
        delete_btn = QPushButton("Delete")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 3px 8px;
                border-radius: 2px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QPushButton:pressed {
                background-color: #c62828;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_habit(habit, widget))
        layout.addWidget(delete_btn)
        
        layout.addStretch()
        widget.setLayout(layout)
        
        self.habit_list_layout.addWidget(widget)
        self.habit_widgets.append({'widget': widget, 'habit': habit, 'progress_label': progress_label, 'check_in_btn': check_in_btn})
        
        self.update_habit_display()
    
    def delete_habit(self, habit, widget):
        if habit in self.habits:
            self.habits.remove(habit)
        
        for item in self.habit_widgets:
            if item['widget'] == widget:
                self.habit_widgets.remove(item)
                break
        
        widget.deleteLater()
        self.save_habits()
    
    def update_habit_display(self):
        for item in self.habit_widgets:
            habit = item['habit']
            progress_label = item['progress_label']
            check_in_btn = item['check_in_btn']
            
            progress = (habit['completed_days'] / habit['target_days']) * 100
            progress_label.setText(f"{habit['completed_days']}/{habit['target_days']}天 ({progress:.0f}%)")
            
            today = QDate.currentDate().toString("yyyy-MM-dd")
            if habit['last_check_date'] == today:
                check_in_btn.setEnabled(False)
                check_in_btn.setText("已打卡")
                check_in_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #9E9E9E;
                        color: white;
                        border: none;
                        padding: 3px 8px;
                        border-radius: 2px;
                        font-size: 12px;
                    }
                """)
            else:
                check_in_btn.setEnabled(True)
                check_in_btn.setText("打卡")
                check_in_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #2196F3;
                        color: white;
                        border: none;
                        padding: 3px 8px;
                        border-radius: 2px;
                        font-size: 12px;
                    }
                    QPushButton:hover {
                        background-color: #1976D2;
                    }
                    QPushButton:pressed {
                        background-color: #0D47A1;
                    }
                """)
    
    def check_in_habit(self, habit, widget, check_in_btn):
        today = QDate.currentDate().toString("yyyy-MM-dd")
        
        if habit['last_check_date'] == today:
            return
        
        habit['completed_days'] += 1
        habit['last_check_date'] = today
        
        if 'check_in_dates' not in habit:
            habit['check_in_dates'] = []
        habit['check_in_dates'].append(today)
        
        self.update_habit_display()
        self.save_habits()
        
        if habit['completed_days'] >= habit['target_days']:
            QMessageBox.information(self, "恭喜", f"恭喜！您已成功养成习惯：{habit['name']}！")
    
    def save_habits(self):
        config = self.load_config()
        config['habits'] = self.habits
        self.save_config(config)
    
    def start_pomodoro(self):
        if self.pomodoro_state == 'idle':
            self.pomodoro_state = 'work'
            self.pomodoro_total = self.pomodoro_params['work_minutes'] * 60
            self.pomodoro_remaining = self.pomodoro_total
            self.pomodoro_start_time = time.time()
            self.pomodoro_timer.start(1000)
            self.update_pomodoro_display()
            self.pomodoro_start_btn.setEnabled(False)
            self.pomodoro_pause_btn.setEnabled(True)
        elif self.pomodoro_state == 'paused':
            self.pomodoro_state = 'work' if self.pomodoro_state == 'paused_work' else 'break'
            self.pomodoro_timer.start(1000)
            self.pomodoro_start_btn.setEnabled(False)
            self.pomodoro_pause_btn.setEnabled(True)
    
    def pause_pomodoro(self):
        if self.pomodoro_state in ['work', 'break', 'long_break']:
            self.pomodoro_state = f'paused_{self.pomodoro_state}'
            self.pomodoro_timer.stop()
            self.pomodoro_start_btn.setEnabled(True)
            self.pomodoro_pause_btn.setEnabled(False)
            self.pomodoro_status_label.setText("已暂停")
    
    def reset_pomodoro(self):
        self.pomodoro_timer.stop()
        self.pomodoro_state = 'idle'
        self.pomodoro_remaining = 0
        self.pomodoro_total = 0
        self.pomodoro_completed_sessions = 0
        self.pomodoro_start_time = None
        self.update_pomodoro_display()
        self.pomodoro_start_btn.setEnabled(True)
        self.pomodoro_pause_btn.setEnabled(False)
        self.pomodoro_status_label.setText("准备开始")
        self.pomodoro_sessions_label.setText("0")
    
    def update_pomodoro_timer(self):
        if self.pomodoro_remaining > 0:
            self.pomodoro_remaining -= 1
            self.update_pomodoro_display()
        else:
            self.pomodoro_timer.stop()
            self.pomodoro_complete()
    
    def update_pomodoro_display(self):
        minutes = self.pomodoro_remaining // 60
        seconds = self.pomodoro_remaining % 60
        self.pomodoro_timer_label.setText(f"{minutes:02d}:{seconds:02d}")
        
        if self.pomodoro_state == 'work':
            self.pomodoro_timer_label.setStyleSheet("""
                QLabel {
                    font-size: 28px;
                    font-weight: bold;
                    color: #4CAF50;
                    background-color: #f9f9f9;
                    border: 1px solid #4CAF50;
                    border-radius: 2px;
                    padding: 8px 20px;
                    min-width: 70px;
                    max-width: 100px;
                }
            """)
            self.pomodoro_status_label.setText("专注中")
        elif self.pomodoro_state in ['break', 'long_break']:
            self.pomodoro_timer_label.setStyleSheet("""
                QLabel {
                    font-size: 28px;
                    font-weight: bold;
                    color: #2196F3;
                    background-color: #f9f9f9;
                    border: 1px solid #2196F3;
                    border-radius: 2px;
                    padding: 8px 20px;
                    min-width: 70px;
                    max-width: 100px;
                }
            """)
            self.pomodoro_status_label.setText("休息中" if self.pomodoro_state == 'break' else "长休息")
        elif self.pomodoro_state == 'paused_work':
            self.pomodoro_timer_label.setStyleSheet("""
                QLabel {
                    font-size: 28px;
                    font-weight: bold;
                    color: #FF9800;
                    background-color: #f9f9f9;
                    border: 1px solid #FF9800;
                    border-radius: 2px;
                    padding: 8px 20px;
                    min-width: 70px;
                    max-width: 100px;
                }
            """)
            self.pomodoro_status_label.setText("已暂停")
        elif self.pomodoro_state in ['paused_break', 'paused_long_break']:
            self.pomodoro_timer_label.setStyleSheet("""
                QLabel {
                    font-size: 28px;
                    font-weight: bold;
                    color: #FF9800;
                    background-color: #f9f9f9;
                    border: 1px solid #FF9800;
                    border-radius: 2px;
                    padding: 8px 20px;
                    min-width: 70px;
                    max-width: 100px;
                }
            """)
            self.pomodoro_status_label.setText("已暂停")
    
    def pomodoro_complete(self):
        if self.pomodoro_state == 'work':
            self.pomodoro_completed_sessions += 1
            self.pomodoro_sessions_label.setText(str(self.pomodoro_completed_sessions))
            
            log_time = time.strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{log_time}] 番茄钟: 完成第{self.pomodoro_completed_sessions}个番茄"
            self.reminder_logs.append(log_entry)
            self.update_reminder_logs_display()
            
            if self.pomodoro_completed_sessions % self.pomodoro_params['sessions_before_long_break'] == 0:
                self.pomodoro_state = 'long_break'
                self.pomodoro_total = self.pomodoro_params['long_break_minutes'] * 60
                self.tray_icon.showMessage("番茄钟", f"恭喜完成{self.pomodoro_params['sessions_before_long_break']}个番茄！享受长休息吧！", QSystemTrayIcon.Information, 10000)
                self.show_pomodoro_message(f"恭喜完成{self.pomodoro_params['sessions_before_long_break']}个番茄！享受长休息吧！")
            else:
                self.pomodoro_state = 'break'
                self.pomodoro_total = self.pomodoro_params['break_minutes'] * 60
                self.tray_icon.showMessage("番茄钟", "番茄完成！休息一下吧。", QSystemTrayIcon.Information, 10000)
                self.show_pomodoro_message("番茄完成！休息一下吧。")
        else:
            self.pomodoro_state = 'work'
            self.pomodoro_total = self.pomodoro_params['work_minutes'] * 60
            self.tray_icon.showMessage("番茄钟", "休息结束，开始新的番茄！", QSystemTrayIcon.Information, 10000)
            self.show_pomodoro_message("休息结束，开始新的番茄！")
        
        self.pomodoro_remaining = self.pomodoro_total
        self.pomodoro_timer.start(1000)
        self.update_pomodoro_display()
    
    def show_pomodoro_message(self, message):
        screen = QApplication.desktop().screenGeometry()
        offset_cm = 302
        
        self.pomodoro_message_label = QLabel(self)
        self.pomodoro_message_label.setText(message)
        self.pomodoro_message_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #4CAF50;
                background-color: rgba(255, 255, 255, 0.95);
                border: 1px solid #4CAF50;
                border-radius: 7px;
                padding: 15px 25px;
            }
        """)
        self.pomodoro_message_label.setAlignment(Qt.AlignCenter)
        
        label_width = 280
        label_height = 42
        x = offset_cm
        y = screen.height() - offset_cm - label_height
        
        self.pomodoro_message_label.setGeometry(x, y, label_width, label_height)
        self.pomodoro_message_label.show()
        
        QTimer.singleShot(10000, self.hide_pomodoro_message)
    
    def hide_pomodoro_message(self):
        if hasattr(self, 'pomodoro_message_label'):
            self.pomodoro_message_label.deleteLater()
    
    def change_pomodoro_work(self, value):
        self.pomodoro_params['work_minutes'] = value
        if self.pomodoro_state == 'idle':
            self.pomodoro_timer_label.setText(f"{value:02d}:00")
    
    def change_pomodoro_break(self, value):
        self.pomodoro_params['break_minutes'] = value
    
    def change_pomodoro_long_break(self, value):
        self.pomodoro_params['long_break_minutes'] = value


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    
    pet = TaijiDesktopPet()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()