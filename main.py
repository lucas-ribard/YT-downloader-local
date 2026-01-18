import sys
import os
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLineEdit,
    QPushButton, QTextEdit, QComboBox, QLabel,
    QFileDialog, QHBoxLayout, QProgressBar, QMessageBox
)
from PySide6.QtCore import Signal, QObject
from downloader import download, is_playlist

class Signals(QObject):
    log = Signal(str)
    progress = Signal(int)

class DownloaderApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("YT to MP3 / MP4 Downloader")
        self.setMinimumWidth(650)

        self.signals = Signals()
        self.signals.log.connect(self.log)
        self.signals.progress.connect(self.update_progress)

        layout = QVBoxLayout()

        # URL
        layout.addWidget(QLabel("YouTube URL:"))
        self.url_input = QLineEdit()
        layout.addWidget(self.url_input)

        # Format
        layout.addWidget(QLabel("Format:"))
        self.format_box = QComboBox()
        self.format_box.addItems(["mp3", "mp4"])
        layout.addWidget(self.format_box)

        # Download path
        layout.addWidget(QLabel("Download location:"))
        path_layout = QHBoxLayout()

        default_path = os.path.join(os.path.expanduser("~"), "Downloads")
        self.path_input = QLineEdit(default_path)

        browse_btn = QPushButton("Browse…")
        browse_btn.clicked.connect(self.browse_folder)

        path_layout.addWidget(self.path_input)
        path_layout.addWidget(browse_btn)
        layout.addLayout(path_layout)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        # Download button
        self.download_btn = QPushButton("Download")
        self.download_btn.clicked.connect(self.start_download)
        layout.addWidget(self.download_btn)

        # Log output
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        layout.addWidget(self.log_box)

        self.setLayout(layout)

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Download Folder",
            self.path_input.text()
        )
        if folder:
            self.path_input.setText(folder)

    def log(self, text):
        self.log_box.append(text)

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def start_download(self):
        url = self.url_input.text().strip()
        format_type = self.format_box.currentText()
        output_dir = self.path_input.text().strip()

        if not url:
            self.log("❌ Please enter a URL")
            return

        self.progress_bar.setValue(0)

        playlist_mode = "auto"

        if is_playlist(url):
            msg = QMessageBox(self)
            msg.setWindowTitle("Playlist detected")
            msg.setText("This URL contains a playlist.")
            msg.setInformativeText("What do you want to download?")
            playlist_btn = msg.addButton("Entire playlist", QMessageBox.AcceptRole)
            single_btn = msg.addButton("Current video only", QMessageBox.DestructiveRole)
            cancel_btn = msg.addButton("Cancel", QMessageBox.RejectRole)
            msg.exec()

            if msg.clickedButton() == cancel_btn:
                self.log("❌ Download cancelled")
                return
            elif msg.clickedButton() == single_btn:
                playlist_mode = "single"
            else:
                playlist_mode = "playlist"

        self.log(f"▶ Download started ({playlist_mode})")
        download(
            url,
            format_type,
            output_dir,
            playlist_mode,
            self.signals.log.emit,
            self.signals.progress.emit
        )

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DownloaderApp()
    window.show()
    sys.exit(app.exec())
