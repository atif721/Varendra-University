"""Module 5: Deadlock Handling - Banker's Algorithm (PyQt5)."""
import sys

from PyQt5.QtWidgets import (
    QSizePolicy,
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox,
)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt


# ---------------- Algorithm (no GUI code) ----------------
def bankers(alloc, maximum, avail):
    """Returns (need, safe_seq, steps, stuck).
    steps = [(process, work_before, work_after)]; stuck = processes that can never finish."""
    n, r = len(alloc), len(avail)
    need = [[maximum[i][j] - alloc[i][j] for j in range(r)] for i in range(n)]
    work = avail.copy()
    finished = [False] * n
    safe_seq, steps = [], []

    while len(safe_seq) < n:
        found = False
        for i in range(n):
            if finished[i]:
                continue
            if all(need[i][j] <= work[j] for j in range(r)):
                before = work.copy()
                for j in range(r):
                    work[j] += alloc[i][j]
                steps.append((i, before, work.copy()))
                safe_seq.append(i)
                finished[i] = True
                found = True
        if not found:
            break
    stuck = [i for i in range(n) if not finished[i]]
    return need, safe_seq, steps, stuck


# ---------------- GUI ----------------
def make_table(rows, cols, row_labels=None, col_labels=None):
    t = QTableWidget(rows, cols)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    if col_labels:
        t.setHorizontalHeaderLabels(col_labels)
    if row_labels:
        t.setVerticalHeaderLabels(row_labels)
    t.setFixedHeight(34 + 30 * rows)
    return t


class DeadlockWidget(QWidget):
    SAFE = dict(alloc=[[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]],
                maxm=[[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]],
                avail=[3, 3, 2])
    UNSAFE = dict(alloc=SAFE["alloc"], maxm=SAFE["maxm"], avail=[0, 0, 0])

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Deadlock Handling - Banker's Algorithm")
        self.n_in = QSpinBox(); self.n_in.setRange(1, 10); self.n_in.setValue(5)
        self.r_in = QSpinBox(); self.r_in.setRange(1, 6); self.r_in.setValue(3)
        self.n_in.valueChanged.connect(self.resize_tables)
        self.r_in.valueChanged.connect(self.resize_tables)
        run = QPushButton("Run Banker's Algorithm")
        run.clicked.connect(self.run)
        ex1 = QPushButton("Load safe example")
        ex1.clicked.connect(lambda: self.load(self.SAFE))
        ex2 = QPushButton("Load unsafe example")
        ex2.clicked.connect(lambda: self.load(self.UNSAFE))

        top = QHBoxLayout()
        top.addWidget(QLabel("Processes:")); top.addWidget(self.n_in)
        top.addWidget(QLabel("Resource types:")); top.addWidget(self.r_in)
        top.addWidget(ex1); top.addWidget(ex2); top.addWidget(run)
        top.addStretch(1)

        self.alloc_t = make_table(0, 0)
        self.max_t = make_table(0, 0)
        self.avail_t = make_table(1, 0, ["Available"])
        inputs = QHBoxLayout()
        for title, t in (("Allocation", self.alloc_t), ("Max", self.max_t)):
            box = QGroupBox(title)
            QVBoxLayout(box).addWidget(t)
            box.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
            inputs.addWidget(box)

        self.out_box = QGroupBox("Resource Allocation Table (Allocation / Max / Need)")
        self.out_lay = QVBoxLayout(self.out_box)
        self.out_box.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        self.table = QTableWidget()
        self.out_lay.addWidget(self.table)
        self.verdict = QLabel()
        self.verdict.setStyleSheet("font-size: 15px; font-weight: bold;")
        self.verdict.setWordWrap(True)
        self.trace = QLabel()
        self.trace.setWordWrap(True)

        lay = QVBoxLayout(self)
        lay.addLayout(top)
        lay.addLayout(inputs)
        lay.addWidget(self.avail_t)
        lay.addWidget(self.out_box)
        lay.addWidget(self.verdict)
        lay.addWidget(self.trace)
        lay.addStretch(1)
        self.resize(950, 700)
        self.resize_tables()
        self.load(self.SAFE)
        self.run()

    def resize_tables(self):
        n, r = self.n_in.value(), self.r_in.value()
        cols = [f"R{j}" for j in range(r)]
        rows = [f"P{i}" for i in range(n)]
        for t, rl in ((self.alloc_t, rows), (self.max_t, rows), (self.avail_t, ["Available"])):
            t.setRowCount(len(rl))
            t.setColumnCount(r)
            t.setHorizontalHeaderLabels(cols)
            t.setVerticalHeaderLabels(rl)
            t.setFixedHeight(34 + 30 * len(rl))
            for i in range(len(rl)):
                for j in range(r):
                    if t.item(i, j) is None:
                        t.setItem(i, j, QTableWidgetItem("0"))

    def load(self, data):
        self.n_in.blockSignals(True); self.r_in.blockSignals(True)
        self.n_in.setValue(len(data["alloc"])); self.r_in.setValue(len(data["avail"]))
        self.n_in.blockSignals(False); self.r_in.blockSignals(False)
        self.resize_tables()
        for t, m in ((self.alloc_t, data["alloc"]), (self.max_t, data["maxm"]),
                     (self.avail_t, [data["avail"]])):
            for i, row in enumerate(m):
                for j, v in enumerate(row):
                    t.setItem(i, j, QTableWidgetItem(str(v)))
        self.run()

    @staticmethod
    def read(t):
        return [[int(t.item(i, j).text()) for j in range(t.columnCount())]
                for i in range(t.rowCount())]

    def run(self):
        try:
            alloc, maxm = self.read(self.alloc_t), self.read(self.max_t)
            avail = self.read(self.avail_t)[0]
            if any(v < 0 for row in alloc + maxm + [avail] for v in row):
                raise ValueError
        except (ValueError, AttributeError):
            self.verdict.setText("Invalid input: use non-negative integers.")
            return
        if any(a > m for ra, rm in zip(alloc, maxm) for a, m in zip(ra, rm)):
            self.verdict.setText("Invalid input: Allocation cannot exceed Max.")
            return

        need, seq, steps, stuck = bankers(alloc, maxm, avail)
        n, r = len(alloc), len(avail)
        heads = [f"Alloc R{j}" for j in range(r)] + [f"Max R{j}" for j in range(r)] \
            + [f"Need R{j}" for j in range(r)]
        self.table.clear()
        self.table.setRowCount(n)
        self.table.setColumnCount(3 * r)
        self.table.setHorizontalHeaderLabels(heads)
        self.table.setVerticalHeaderLabels([f"P{i}" for i in range(n)])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setFixedHeight(34 + 30 * n)
        for i in range(n):
            for j, v in enumerate(alloc[i] + maxm[i] + need[i]):
                item = QTableWidgetItem(str(v))
                item.setTextAlignment(Qt.AlignCenter)
                if i in stuck:
                    item.setBackground(QColor("#f8c8c8"))
                self.table.setItem(i, j, item)

        if not stuck:
            self.verdict.setStyleSheet("font-size: 15px; font-weight: bold; color: #1a7f1a;")
            self.verdict.setText("SAFE state. Safe sequence: " + " -> ".join(f"P{i}" for i in seq))
        else:
            self.verdict.setStyleSheet("font-size: 15px; font-weight: bold; color: #c00000;")
            self.verdict.setText("UNSAFE state: deadlock possible. Processes that cannot finish: "
                                 + ", ".join(f"P{i}" for i in stuck))
        lines = [f"P{i}: Work {b} -> {a}" for i, b, a in steps]
        self.trace.setText("Execution trace (Work = available resources):   "
                           + "   |   ".join(lines) if lines else
                           "No process can proceed with the current Available resources.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = DeadlockWidget()
    w.show()
    sys.exit(app.exec_())
