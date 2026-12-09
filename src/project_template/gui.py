"""PySide6 graphical user interface adapter around core application logic."""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QGridLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QWidget,
)

from project_template.core import AppConfig, AppResult, configure_logging, run

__all__ = ["AppWindow", "Worker", "main"]


class Worker(QObject):
    """Runs core.run() on a QThread and emits progress/completion signals."""

    progress = Signal(int, str)
    finished = Signal(object)  # Emits AppResult

    def __init__(self, config: AppConfig) -> None:
        super().__init__()
        self._config = config

    @Slot()
    def execute(self) -> None:
        """Invoke core workflow safely inside the worker thread."""
        try:
            result = run(
                self._config,
                on_progress=lambda step, msg: self.progress.emit(step, msg),
            )
        except Exception as exc:
            result = AppResult(ok=False, summary=f"Unexpected error: {exc}", exit_code=1)

        self.finished.emit(result)


class AppWindow(QMainWindow):
    """Main Qt window delegating execution to core.run()."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Project Template")

        self._thread: QThread | None = None
        self._worker: Worker | None = None

        central = QWidget(self)
        self.setCentralWidget(central)

        layout = QGridLayout(central)

        layout.addWidget(QLabel("Target Path:"), 0, 0, Qt.AlignmentFlag.AlignLeft)
        self.target_input = QLineEdit(str(Path.cwd()), central)
        self.target_input.setMinimumWidth(320)
        layout.addWidget(self.target_input, 0, 1)

        self.dry_run_cb = QCheckBox("Dry run", central)
        layout.addWidget(self.dry_run_cb, 1, 1, Qt.AlignmentFlag.AlignLeft)

        self.debug_cb = QCheckBox("Debug logging", central)
        layout.addWidget(self.debug_cb, 2, 1, Qt.AlignmentFlag.AlignLeft)

        self.run_btn = QPushButton("Run", central)
        self.run_btn.clicked.connect(self._on_run_clicked)
        layout.addWidget(self.run_btn, 3, 1, Qt.AlignmentFlag.AlignRight)

        self.status_label = QLabel("Ready.", central)
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label, 4, 0, 1, 2, Qt.AlignmentFlag.AlignLeft)

    def _build_config(self) -> AppConfig:
        """Read widget values into an immutable AppConfig."""
        return AppConfig(
            target=Path(self.target_input.text()).expanduser(),
            dry_run=self.dry_run_cb.isChecked(),
            debug=self.debug_cb.isChecked(),
        )

    @Slot()
    def _on_run_clicked(self) -> None:
        """Start core.run() on a QThread without blocking the event loop."""
        if self._thread is not None and self._thread.isRunning():
            return

        config = self._build_config()
        configure_logging(debug=config.debug)

        self.run_btn.setEnabled(False)
        self.status_label.setText("Running...")

        thread = QThread(self)
        worker = Worker(config)
        worker.moveToThread(thread)

        thread.started.connect(worker.execute)
        worker.progress.connect(self._on_progress)
        worker.finished.connect(self._on_finished)

        # Clean up thread and worker once finished
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(self._clear_thread_refs)

        self._thread = thread
        self._worker = worker
        thread.start()

    @Slot(int, str)
    def _on_progress(self, step: int, message: str) -> None:
        """Update status text on the main GUI thread."""
        self.status_label.setText(f"[{step}] {message}")

    @Slot(object)
    def _on_finished(self, result: AppResult) -> None:
        """Restore UI controls and display final outcome."""
        self.run_btn.setEnabled(True)
        self.status_label.setText(result.summary)

    @Slot()
    def _clear_thread_refs(self) -> None:
        """Drop references after QThread finishes."""
        self._worker = None
        self._thread = None


def main() -> int:
    """Launch the Qt application event loop."""
    app = QApplication(sys.argv)
    window = AppWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
