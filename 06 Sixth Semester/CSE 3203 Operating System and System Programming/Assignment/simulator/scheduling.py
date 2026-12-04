"""Module 1: CPU Scheduling - FCFS and Priority (non-preemptive) (PyQt5)."""
import sys

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox,
)
from PyQt5.QtGui import QPainter, QColor, QPen
from PyQt5.QtCore import Qt, QRectF

PALETTE = ["#f5a623", "#7ed321", "#4a90e2", "#bd10e0", "#e94b6a",
           "#50e3c2", "#b8a000", "#9b9b9b"]


# ---------------- Algorithm (no GUI code) ----------------
def schedule(processes, mode):
    """processes: list of [pid, at, bt, priority]. mode: 'FCFS' or 'Priority'.
    Lower priority number = higher priority.
    Returns (result_rows, gantt, avg_wt, avg_tat).
    result row = [pid, at, bt, pr, st, ct, tat, wt]; gantt = [(label, start, end)]"""
    pending = sorted(processes, key=lambda x: x[1])
    key = (lambda p: p[1]) if mode == "FCFS" else (lambda p: (p[3], p[1]))
    time, result, gantt = 0, [], []
    total_wt = total_tat = 0

    while pending:
        available = [p for p in pending if p[1] <= time]
        if not available:                                  # CPU idle
            nxt = min(p[1] for p in pending)
            gantt.append(("Idle", time, nxt))
            time = nxt
            continue
        pid, at, bt, pr = min(available, key=key)
        st, ct = time, time + bt
        tat, wt = ct - at, ct - at - bt
        result.append([pid, at, bt, pr, st, ct, tat, wt])
        gantt.append((pid, st, ct))
        total_wt += wt
        total_tat += tat
        time = ct
        pending.remove([pid, at, bt, pr])
    n = len(processes)
    return result, gantt, total_wt / n, total_tat / n


# ---------------- Visualization ----------------
class GanttChart(QWidget):
    def __init__(self):
        super().__init__()
        self.gantt = []
        self.setMinimumHeight(80)

    def set_gantt(self, gantt):
        self.gantt = gantt
        self.update()

    def paintEvent(self, _):
        if not self.gantt:
            return
        p = QPainter(self)
        total = self.gantt[-1][2] - self.gantt[0][1]
        width, y, h = self.width() - 30, 12, 40
        x = 15.0
        colors = {}
        p.drawText(2, y + 25, "")
        for label, start, end in self.gantt:
            bw = width * (end - start) / total
            if label == "Idle":
                color = QColor("#d0d0d0")
            else:
                color = colors.setdefault(label, QColor(PALETTE[len(colors) % len(PALETTE)]))
            p.setPen(QPen(Qt.black, 1))
            p.setBrush(color)
            p.drawRect(QRectF(x, y, bw, h))
            p.drawText(QRectF(x, y, bw, h), Qt.AlignCenter, label)
            p.drawText(QRectF(x - 20, y + h + 3, 40, 16), Qt.AlignCenter, str(start))
            x += bw
        p.drawText(QRectF(x - 20, y + h + 3, 40, 16), Qt.AlignCenter, str(self.gantt[-1][2]))


class SchedPanel(QGroupBox):
    HEADS = ["PID", "AT", "BT", "Priority", "Start", "Completion", "Turnaround", "Waiting"]

    def __init__(self, title, mode):
        super().__init__(title)
        self.mode = mode
        self.gantt = GanttChart()
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.HEADS))
        self.table.setHorizontalHeaderLabels(self.HEADS)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.avg = QLabel()
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("Gantt Chart"))
        lay.addWidget(self.gantt)
        lay.addWidget(self.table)
        lay.addWidget(self.avg)

    def show_result(self, processes):
        result, gantt, awt, atat = schedule(processes, self.mode)
        self.gantt.set_gantt(gantt)
        self.table.setRowCount(len(result))
        self.table.setFixedHeight(34 + 30 * len(result))
        for r, row in enumerate(result):
            for c, v in enumerate(row):
                item = QTableWidgetItem(str(v))
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(r, c, item)
        self.avg.setText(f"Average Waiting Time: {awt:.2f}   |   "
                         f"Average Turnaround Time: {atat:.2f}")


class SchedulingWidget(QWidget):
    DEFAULT = [["P1", 0, 5, 2], ["P2", 1, 3, 1], ["P3", 2, 8, 4], ["P4", 3, 6, 3]]

    def __init__(self):
        super().__init__()
        self.setWindowTitle("CPU Scheduling - FCFS & Priority")
        self.inp = QTableWidget(0, 4)
        self.inp.setHorizontalHeaderLabels(["Process ID", "Arrival Time", "Burst Time", "Priority"])
        self.inp.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.inp.setFixedHeight(170)
        for row in self.DEFAULT:
            self.add_row(row)
        add = QPushButton("Add process")
        add.clicked.connect(lambda: self.add_row())
        rem = QPushButton("Remove last")
        rem.clicked.connect(lambda: self.inp.removeRow(self.inp.rowCount() - 1))
        run = QPushButton("Run")
        run.clicked.connect(self.run)
        self.msg = QLabel("Lower priority number = higher priority.")

        btns = QHBoxLayout()
        for b in (add, rem, run):
            btns.addWidget(b)
        btns.addStretch(1)
        self.fcfs = SchedPanel("FCFS", "FCFS")
        self.prio = SchedPanel("Priority Scheduling (Non-Preemptive)", "Priority")
        lay = QVBoxLayout(self)
        lay.addWidget(self.inp)
        lay.addLayout(btns)
        lay.addWidget(self.msg)
        lay.addWidget(self.fcfs)
        lay.addWidget(self.prio)
        self.resize(950, 900)
        self.run()

    def add_row(self, values=None):
        r = self.inp.rowCount()
        self.inp.insertRow(r)
        values = values or [f"P{r + 1}", 0, 1, 1]
        for c, v in enumerate(values):
            self.inp.setItem(r, c, QTableWidgetItem(str(v)))

    def run(self):
        try:
            procs = []
            for r in range(self.inp.rowCount()):
                t = [self.inp.item(r, c).text().strip() for c in range(4)]
                procs.append([t[0], int(t[1]), int(t[2]), int(t[3])])
            if not procs or any(p[2] <= 0 or p[1] < 0 or not p[0] for p in procs):
                raise ValueError
            if len({p[0] for p in procs}) != len(procs):
                self.msg.setText("Process IDs must be unique.")
                return
        except (ValueError, AttributeError):
            self.msg.setText("Invalid input: AT >= 0, BT > 0, all fields integers.")
            return
        self.msg.setText("Lower priority number = higher priority.")
        self.fcfs.show_result(procs)
        self.prio.show_result(procs)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = SchedulingWidget()
    w.show()
    sys.exit(app.exec_())
