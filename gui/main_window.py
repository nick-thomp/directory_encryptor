from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, \
    QComboBox, QFileDialog, QPushButton, QLabel, QCheckBox, QLineEdit, QMessageBox
from runners.runner import run_program
import argparse

# Main GUI window
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("AES Dir Encryptor")
        self.setGeometry(200,200,600,400)

        self.init_ui()

    def init_ui(self):
        central_widet = QWidget()
        vertical_layout = QVBoxLayout()

        # Encrypt/Decrypt dropdown
        self.ed_dropdown = QComboBox()
        self.ed_dropdown.addItems(['Encrypt', 'Decrypt', 'New Key'])

        # Get folder to encrypt
        self.folder_label = QLabel("No folder selected", self)
        self.folder_button = QPushButton("Select Folder", self)
        self.folder_button.clicked.connect(self.select_folder)

        # Get key file
        self.key_file_label = QLabel("No Keyfile", self)
        self.key_file_button = QPushButton("Select Keyfile", self)
        self.key_file_button.clicked.connect(self.select_key_file)

        # Parameters as checkboxes
        self.is_password = QCheckBox("Password")
        self.is_password.stateChanged.connect(self.toggle_password)
        self.set_password = QLineEdit(placeholderText="Input Password")
        self.set_password.setVisible(False)
        self.quiet = QCheckBox("Quiet")
        self.resume = QCheckBox("Resume")
        self.dry_run = QCheckBox("Dry-Run")
        self.threads = QCheckBox("Threads")
        self.threads.stateChanged.connect(self.toggle_threads)
        self.set_threads = QLineEdit(placeholderText="Input Threads", inputMask="000")
        self.set_threads.setVisible(False)
        self.fast_delete = QCheckBox("Fast Delete")

        # Start button
        self.start_button = QPushButton("Start", self)
        self.start_button.clicked.connect(self.start_process)

        # Layout
        vertical_layout.addWidget(self.ed_dropdown)
        vertical_layout.addWidget(self.folder_button)
        vertical_layout.addWidget(self.folder_label)
        vertical_layout.addWidget(self.key_file_button)
        vertical_layout.addWidget(self.key_file_label)
        vertical_layout.addWidget(self.is_password)
        vertical_layout.addWidget(self.set_password)
        vertical_layout.addWidget(self.quiet)
        vertical_layout.addWidget(self.resume)
        vertical_layout.addWidget(self.dry_run)
        vertical_layout.addWidget(self.threads)
        vertical_layout.addWidget(self.set_threads)
        vertical_layout.addWidget(self.fast_delete)
        vertical_layout.addWidget(self.start_button)

        central_widet.setLayout(vertical_layout)
        self.setCentralWidget(central_widet)

    def select_folder(self):
        try:
            folder_path = QFileDialog.getExistingDirectory(
                self,
                "Select Folder",
                "", # Start directory (empty = OS Default)
                QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
            )
            if folder_path:
                self.folder_label.setText(folder_path)
            else:
                self.folder_label.setText("No folder selected")
        except Exception as e:
            self.folder_label.setText(f"Error: {e}")

    def select_key_file(self):
        try:
            options = QFileDialog.Options()
            file_name, _ =QFileDialog.getOpenFileName(
                self,
                "Select File",
                "", 
                "Key Files (*.key *.aes *.enc)", 
                options=options
            )
            if file_name:
                self.key_file_label.setText(file_name)
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error Opening File",
                f"An error occurred while selecting the key file:\n {e}"
            )

    def start_process(self):        
        values = {
            "encrypt": True if self.ed_dropdown.currentText() == "Encrypt" else False,
            "decrypt": True if self.ed_dropdown.currentText() == "Decrypt" else False,
            "new_key": True if self.ed_dropdown.currentText() == "New Key" else False,
            "keyfile": self.key_file_label.text() if self.key_file_label != 'No Keyfile' else None,
            "folder": self.folder_label.text(),
            "password": self.set_password.text() if self.is_password.isChecked() else None,
            "quiet": self.quiet.isChecked(),
            "resume": self.resume.isChecked(),
            "dry_run": self.dry_run.isChecked(),
            "threads": int(self.set_threads.text()) if self.threads.isChecked() else None,
            "fast_delete": self.fast_delete.isChecked(),
        }

        args = argparse.Namespace(**values)

        run_program(args)
        
    def toggle_password(self):
        self.set_password.setVisible(self.is_password.isChecked())

    def toggle_threads(self):
        self.set_threads.setVisible(self.threads.isChecked())
