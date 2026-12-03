"""Module 6: File Management - Linked and Indexed Allocation (PyQt5)."""
import math
import random
import sys

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QSpinBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox,
)
from PyQt5.QtGui import QPainter, QColor, QPen, QFont
from PyQt5.QtCore import Qt, QRectF

PALETTE = ["#f5a623", "#7ed321", "#4a90e2", "#bd10e0", "#e94b6a",
           "#50e3c2", "#b8a000", "#9b9b9b", "#8b572a", "#417505"]


# ---------------- Algorithms (no GUI code) ----------------
def linked_allocation(disk_size, files, seed=42):
    """Each block stores a pointer to the next block of the file.
    Blocks are scattered anywhere on disk (seeded random = fragmented disk)."""
    rng = random.Random(seed)
    disk = [None] * disk_size
    table = []
    for name, size in files:
        free = [i for i in range(disk_size) if disk[i] is None]
        if len(free) < size:
            table.append({"file": name, "size": size, "ok": False})
            continue
        blocks = rng.sample(free, size)
        for k, b in enumerate(blocks):
            nxt = blocks[k + 1] if k + 1 < size else None
            disk[b] = {"file": name, "next": nxt}
        chain = " -> ".join(map(str, blocks)) + " -> NULL"
        table.append({"file": name, "size": size, "ok": True,
                      "start": blocks[0], "end": blocks[-1], "detail": chain})
    return disk, table


def indexed_allocation(disk_size, files, seed=42):
    """One index block per file holds pointers to all of its data blocks."""
    rng = random.Random(seed)
    disk = [None] * disk_size
    table = []
    for name, size in files:
        free = [i for i in range(disk_size) if disk[i] is None]
        if len(free) < size + 1:                      # +1 for the index block
            table.append({"file": name, "size": size, "ok": False})
            continue
        picked = rng.sample(free, size + 1)
        index_block, data = picked[0], picked[1:]
        disk[index_block] = {"file": name, "index": True, "ptrs": data}
        for b in data:
            disk[b] = {"file": name}
        table.append({"file": name, "size": size, "ok": True,
                      "index": index_block,
                      "detail": f"Index {index_block} -> [{', '.join(map(str, data))}]"})
    return disk, table


# ---------------- Visualization ----------------
class DiskWidget(QWidget):
    COLS, CELL_H = 8, 48

    def __init__(self):
        super().__init__()
        self.disk, self.colors = [], {}

    def set_disk(self, disk, file_names):
        self.disk = disk
        self.colors = {n: QColor(PALETTE[i % len(PALETTE)])
                       for i, n in enumerate(file_names)}
        rows = math.ceil(len(disk) / self.COLS)
        self.setMinimumHeight(rows * self.CELL_H + 6)
        self.update()

    def paintEvent(self, _):
        if not self.disk:
            return
        p = QPainter(self)
        cw = (self.width() - 4) / self.COLS
        for i, blk in enumerate(self.disk):
            x = 2 + (i % self.COLS) * cw
            y = 2 + (i // self.COLS) * self.CELL_H
            rect = QRectF(x, y, cw, self.CELL_H)
            p.setPen(QPen(Qt.black, 1))
            p.setBrush(QColor("white") if blk is None else self.colors[blk["file"]])
            p.drawRect(rect)
            p.setFont(QFont("Sans", 7))
            p.drawText(rect.adjusted(3, 2, 0, 0), Qt.AlignTop | Qt.AlignLeft, str(i))
            if blk is None:
                continue
            p.setFont(QFont("Sans", 8, QFont.Bold))
            if blk.get("index"):
                text = f"{blk['file']}\nINDEX"
            elif "next" in blk:
                text = f"{blk['file']}\n-> {'NULL' if blk['next'] is None else blk['next']}"
            else:
                text = blk["file"]
            p.drawText(rect, Qt.AlignCenter, text)


class AllocPanel(QGroupBox):
    def __init__(self, title, mode):
        super().__init__(title)
        self.mode = mode
        heads = ["File", "Size", "Start", "End", "Block chain"] if mode == "linked" \
            else ["File", "Size", "Index block", "Index -> data blocks"]
        self.table = QTableWidget()
        self.table.setColumnCount(len(heads))
        self.table.setHorizontalHeaderLabels(heads)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(len(heads) - 1, QHeaderView.Stretch)
        self.table.setWordWrap(True)
        self.table.setFixedHeight(200)
        self.disk = DiskWidget()
        self.summary = QLabel()
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("File Allocation Table"))
        lay.addWidget(self.table)
        lay.addWidget(QLabel("Disk blocks (white = free)"))
        lay.addWidget(self.disk)
        lay.addWidget(self.summary)

    def show_result(self, disk_size, files, seed):
        fn = linked_allocation if self.mode == "linked" else indexed_allocation
        disk, table = fn(disk_size, files, seed)
        self.disk.set_disk(disk, [f[0] for f in files])
        self.table.setRowCount(len(table))
        for r, t in enumerate(table):
            if not t["ok"]:
                row = [t["file"], t["size"], "FAILED: not enough free blocks"] + [""] * (self.table.columnCount() - 3)
            elif self.mode == "linked":
                row = [t["file"], t["size"], t["start"], t["end"], t["detail"]]
            else:
                row = [t["file"], t["size"], t["index"], t["detail"]]
            for c, v in enumerate(row):
                item = QTableWidgetItem(str(v))
                if not t["ok"]:
                    item.setBackground(QColor("#f8c8c8"))
                self.table.setItem(r, c, item)
        self.table.resizeRowsToContents()
        used = sum(b is not None for b in disk)
        self.summary.setText(f"Used: {used}/{disk_size} blocks   |   Free: {disk_size - used}")


class FileMgmtWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("File Management - Linked & Indexed Allocation")
        self.size_in = QSpinBox()
        self.size_in.setRange(8, 128)
        self.size_in.setValue(32)
        self.files_in = QLineEdit("A:5, B:4, C:6, D:3")
        self.seed_in = QSpinBox()
        self.seed_in.setRange(0, 9999)
        self.seed_in.setValue(42)
        run = QPushButton("Allocate")
        run.clicked.connect(self.run)
        self.msg = QLabel()

        top = QHBoxLayout()
        top.addWidget(QLabel("Disk blocks:"))
        top.addWidget(self.size_in)
        top.addWidget(QLabel("Files (name:blocks):"))
        top.addWidget(self.files_in, 1)
        top.addWidget(QLabel("Seed:"))
        top.addWidget(self.seed_in)
        top.addWidget(run)

        self.linked = AllocPanel("Linked Allocation", "linked")
        self.indexed = AllocPanel("Indexed Allocation", "indexed")
        panels = QHBoxLayout()
        panels.addWidget(self.linked)
        panels.addWidget(self.indexed)
        lay = QVBoxLayout(self)
        lay.addLayout(top)
        lay.addWidget(self.msg)
        lay.addLayout(panels)
        self.resize(1250, 640)
        self.run()

    def run(self):
        try:
            files = []
            for part in self.files_in.text().split(","):
                name, size = part.split(":")
                files.append((name.strip(), int(size)))
            if not files or any(s <= 0 or not n for n, s in files):
                raise ValueError
        except ValueError:
            self.msg.setText("Format: A:5, B:4, C:6  (name:number of blocks)")
            return
        self.msg.setText("")
        n, seed = self.size_in.value(), self.seed_in.value()
        self.linked.show_result(n, files, seed)
        self.indexed.show_result(n, files, seed)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = FileMgmtWidget()
    w.show()
    sys.exit(app.exec_())
