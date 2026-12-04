"""Mini Operating System Simulator - CSE 3203 (PyQt5)."""
import sys

from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget, QScrollArea

from scheduling import SchedulingWidget
from memory_fit import MemoryWidget
from deadlock import DeadlockWidget
from file_management import FileMgmtWidget


def scrollable(widget):
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setWidget(widget)
    return area


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini Operating System Simulator")
        tabs = QTabWidget()
        tabs.addTab(scrollable(SchedulingWidget()), "Module 1: CPU Scheduling")
        tabs.addTab(scrollable(MemoryWidget()), "Module 2: Memory Management")
        tabs.addTab(scrollable(DeadlockWidget()), "Module 5: Deadlock Handling")
        tabs.addTab(scrollable(FileMgmtWidget()), "Module 6: File Management")
        self.setCentralWidget(tabs)
        self.resize(1250, 850)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())
