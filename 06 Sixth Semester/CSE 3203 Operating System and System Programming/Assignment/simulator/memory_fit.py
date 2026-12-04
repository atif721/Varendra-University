"""Module 2: Memory Management - First Fit and Worst Fit (PyQt5)."""
import sys

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox,
)
from PyQt5.QtGui import QPainter, QColor, QPen
from PyQt5.QtCore import Qt, QRectF


# ---------------- Algorithms (no GUI code) ----------------
class MemoryBlock:
    def __init__(self, size):
        self.size = size
        self.free = True
        self.process = None
        self.used = 0            # size of the process stored in this block


def _assign(block, size, name):
    block.free = False
    block.process = name
    block.used = size


def first_fit(memory, size, name):
    """Allocate the first free block big enough. Returns block index or None."""
    for i, block in enumerate(memory):
        if block.free and block.size >= size:
            _assign(block, size, name)
            return i
    return None


def worst_fit(memory, size, name):
    """Allocate the largest leftover (biggest suitable block). Returns index or None."""
    worst, max_fragment = None, -1
    for i, block in enumerate(memory):
        if block.free and block.size >= size:
            fragment = block.size - size
            if fragment > max_fragment:
                max_fragment = fragment
                worst = i
    if worst is None:
        return None
    _assign(memory[worst], size, name)
    return worst


def run_allocation(algo, block_sizes, proc_sizes):
    """Return (memory, allocations). allocation = (name, size, block_index|None)."""
    memory = [MemoryBlock(s) for s in block_sizes]
    allocations = []
    for i, size in enumerate(proc_sizes):
        name = f"P{i + 1}"
        allocations.append((name, size, algo(memory, size, name)))
    return memory, allocations


def fragmentation_report(memory, allocations):
    internal = sum(b.size - b.used for b in memory if not b.free)
    free_total = sum(b.size for b in memory if b.free)
    waiting = [a[0] for a in allocations if a[2] is None]
    external = free_total if waiting else 0   # free memory wasted while a process waits
    return internal, free_total, external, waiting


# ---------------- Visualization ----------------
class MemoryBar(QWidget):
    def __init__(self):
        super().__init__()
        self.memory = []
        self.setMinimumHeight(100)

    def set_memory(self, memory):
        self.memory = memory
        self.update()

    def paintEvent(self, _):
        if not self.memory:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        total = sum(b.size for b in self.memory)
        width, x, y, h = self.width() - 20, 10.0, 22.0, 36.0
        for i, b in enumerate(self.memory):
            bw = width * b.size / total
            p.setPen(QPen(Qt.black, 1))
            p.setBrush(QColor("#e4e4e4"))                    # free / internal frag.
            p.drawRect(QRectF(x, y, bw, h))
            if not b.free:
                p.setBrush(QColor("#f5a623"))                # used part
                p.drawRect(QRectF(x, y, bw * b.used / b.size, h))
            p.setPen(Qt.black)
            p.drawText(QRectF(x - 10, 2, bw + 20, 18), Qt.AlignCenter, f"B{i + 1} ({b.size})")
            label = "FREE" if b.free else f"{b.process} ({b.used})"
            p.drawText(QRectF(x, y + h + 3, bw, 18), Qt.AlignCenter, label)
            x += bw


class FitPanel(QGroupBox):
    HEADERS = ["Process", "Size (KB)", "Block", "Status", "Internal Frag. (KB)"]

    def __init__(self, title, algo):
        super().__init__(title)
        self.algo = algo
        self.bar = MemoryBar()
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.HEADERS))
        self.table.setHorizontalHeaderLabels(self.HEADERS)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.summary = QLabel()
        self.summary.setWordWrap(True)
        lay = QVBoxLayout(self)
        lay.addWidget(self.bar)
        lay.addWidget(QLabel("Block label = B<no> (size in KB) | Orange = used part | Grey = free / unused part"))
        lay.addWidget(self.table)
        lay.addWidget(self.summary)

    def show_result(self, block_sizes, proc_sizes):
        memory, allocs = run_allocation(self.algo, block_sizes, proc_sizes)
        self.bar.set_memory(memory)
        self.table.setRowCount(len(allocs))
        self.table.setFixedHeight(34 + 30 * len(allocs))
        for r, (name, size, idx) in enumerate(allocs):
            if idx is None:
                row = [name, size, "-", "NOT ALLOCATED", "-"]
            else:
                row = [name, size, f"B{idx + 1}", "Allocated",
                       memory[idx].size - size]
            for c, v in enumerate(row):
                item = QTableWidgetItem(str(v))
                item.setTextAlignment(Qt.AlignCenter)
                if idx is None:
                    item.setBackground(QColor("#f8c8c8"))
                self.table.setItem(r, c, item)
        internal, free_total, external, waiting = fragmentation_report(memory, allocs)
        self.summary.setText(
            f"Internal fragmentation: {internal} KB   |   "
            f"Free memory left: {free_total} KB   |   "
            f"External fragmentation: {external} KB   |   "
            f"Waiting: {', '.join(waiting) if waiting else 'none'}")


class MemoryWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Memory Management - First Fit & Worst Fit")
        self.blocks_in = QLineEdit("100 500 200 300 600")
        self.procs_in = QLineEdit("212 417 112 426")
        run = QPushButton("Run")
        run.clicked.connect(self.run)
        self.msg = QLabel()

        top = QHBoxLayout()
        top.addWidget(QLabel("Block sizes (KB):"))
        top.addWidget(self.blocks_in, 1)
        top.addWidget(QLabel("Process sizes (KB):"))
        top.addWidget(self.procs_in, 1)
        top.addWidget(run)

        self.ff = FitPanel("First Fit", first_fit)
        self.wf = FitPanel("Worst Fit", worst_fit)
        lay = QVBoxLayout(self)
        lay.addLayout(top)
        lay.addWidget(self.msg)
        lay.addWidget(self.ff)
        lay.addWidget(self.wf)
        self.resize(950, 800)
        self.run()

    def run(self):
        try:
            blocks = [int(x) for x in self.blocks_in.text().replace(",", " ").split()]
            procs = [int(x) for x in self.procs_in.text().replace(",", " ").split()]
            if not blocks or not procs or min(blocks + procs) <= 0:
                raise ValueError
        except ValueError:
            self.msg.setText("Enter positive integers separated by spaces.")
            return
        self.msg.setText("")
        self.ff.show_result(blocks, procs)
        self.wf.show_result(blocks, procs)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MemoryWidget()
    w.show()
    sys.exit(app.exec_())
