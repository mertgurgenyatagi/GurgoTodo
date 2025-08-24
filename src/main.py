import sys
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QLabel, QListWidget, QCalendarWidget,
    QDialog, QTextEdit, QComboBox, QMessageBox, QTabWidget, QListWidgetItem,
    QFrame, QCheckBox
)
from PyQt6.QtCore import Qt, QDate, QSize
from PyQt6.QtGui import QIcon
import os
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QColor

from models import Task, TaskType, TaskList
from data_store import DataStore

class TaskDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Task")
        self.setModal(True)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Task title
        self.title_edit = QLineEdit()
        layout.addWidget(QLabel("Title:"))
        layout.addWidget(self.title_edit)

        # Task type
        self.task_type = QComboBox()
        self.task_type.addItems(["One-time", "Recurring"])
        layout.addWidget(QLabel("Task Type:"))
        layout.addWidget(self.task_type)

        # Due date
        self.calendar = QCalendarWidget()
        layout.addWidget(QLabel("Due Date:"))
        layout.addWidget(self.calendar)

        # Description
        self.description_edit = QTextEdit()
        layout.addWidget(QLabel("Description:"))
        layout.addWidget(self.description_edit)

        # Buttons
        button_layout = QHBoxLayout()
        self.ok_button = QPushButton("OK")
        self.cancel_button = QPushButton("Cancel")
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def get_task_data(self) -> Task:
        title = self.title_edit.text()
        description = self.description_edit.toPlainText()
        due_date = self.calendar.selectedDate().toPyDate()
        task_type = TaskType.RECURRING if self.task_type.currentText() == "Recurring" else TaskType.ONE_TIME

        return Task(
            title=title,
            description=description,
            due_date=datetime.combine(due_date, datetime.min.time()),
            task_type=task_type
        )

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GurgoTodo")
        self.setMinimumSize(800, 600)
        
        # Set up application icon
        icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'icons', 'check.png')
        self.app_icon = QIcon(icon_path)
        self.setWindowIcon(self.app_icon)
        
        self.data_store = DataStore()
        self.current_list = None
        self.setup_ui()
        self.load_task_lists()

    def setup_ui(self):
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QHBoxLayout(main_widget)

        # Left panel (Task Lists)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self.on_list_selected)
        
        add_list_layout = QHBoxLayout()
        self.new_list_edit = QLineEdit()
        add_list_button = QPushButton("Add List")
        add_list_button.clicked.connect(self.add_task_list)
        add_list_layout.addWidget(self.new_list_edit)
        add_list_layout.addWidget(add_list_button)
        
        delete_list_button = QPushButton("Delete List")
        delete_list_button.clicked.connect(self.delete_task_list)
        delete_list_button.setStyleSheet("background-color: #ffcccc;")

        left_layout.addWidget(QLabel("Task Lists"))
        left_layout.addWidget(self.list_widget)
        left_layout.addLayout(add_list_layout)
        left_layout.addWidget(delete_list_button)

        # Right panel (Tasks)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # Tab widget for active and completed tasks
        self.tab_widget = QTabWidget()
        
        # Active tasks tab
        active_tab = QWidget()
        active_layout = QVBoxLayout(active_tab)
        
        self.task_list = QListWidget()
        self.task_list.itemClicked.connect(self.show_task_details)
        
        add_task_button = QPushButton("Add Task")
        add_task_button.clicked.connect(self.add_task)

        active_layout.addWidget(self.task_list)
        active_layout.addWidget(add_task_button)

        # History tab
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)
        self.history_list = QListWidget()
        history_layout.addWidget(self.history_list)

        self.tab_widget.addTab(active_tab, "Active Tasks")
        self.tab_widget.addTab(history_tab, "History")

        right_layout.addWidget(self.tab_widget)

        # Add panels to main layout
        layout.addWidget(left_panel, 1)
        layout.addWidget(right_panel, 2)

    def load_task_lists(self):
        self.list_widget.clear()
        for task_list in self.data_store.get_task_lists():
            self.list_widget.addItem(task_list.name)

    def add_task_list(self):
        name = self.new_list_edit.text().strip()
        if name:
            self.data_store.add_task_list(name)
            self.new_list_edit.clear()
            self.load_task_lists()

    def on_list_selected(self, item):
        self.current_list = item.text()
        self.load_tasks()

    def get_time_remaining(self, due_date):
        now = datetime.now()
        time_diff = due_date - now

        if time_diff.total_seconds() < 0:
            days_overdue = abs(time_diff.days)
            if days_overdue == 0:
                hours_overdue = abs(time_diff.seconds) // 3600
                if hours_overdue == 0:
                    minutes_overdue = abs(time_diff.seconds) // 60
                    return f"({minutes_overdue} minutes overdue   {due_date.strftime('%d/%m/%Y')})"
                return f"({hours_overdue} hours overdue   {due_date.strftime('%d/%m/%Y')})"
            return f"({days_overdue} days overdue   {due_date.strftime('%d/%m/%Y')})"
        else:
            if time_diff.days > 0:
                return f"({time_diff.days} days left   {due_date.strftime('%d/%m/%Y')})"
            else:
                hours_left = time_diff.seconds // 3600
                if hours_left > 0:
                    return f"({hours_left} hours left   {due_date.strftime('%d/%m/%Y')})"
                minutes_left = time_diff.seconds // 60
                return f"({minutes_left} minutes left   {due_date.strftime('%d/%m/%Y')})"

    def on_checkbox_clicked(self, task_title):
        if not self.current_list:
            return
        self.data_store.complete_task(self.current_list, task_title)
        self.load_tasks()

    def load_tasks(self):
        if not self.current_list:
            return

        self.task_list.clear()
        self.history_list.clear()

        # Set fixed width for task list to enable proper alignment
        self.task_list.setFixedWidth(400)

        for task_list in self.data_store.get_task_lists():
            if task_list.name == self.current_list:
                # Active tasks
                for task in task_list.tasks:
                    # Create a widget to hold the task information
                    container = QWidget()
                    layout = QHBoxLayout(container)
                    layout.setContentsMargins(5, 2, 5, 2)

                    # Checkbox on the far left
                    checkbox = QCheckBox()
                    # Set custom checkbox icon
                    icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'icons', 'check.png')
                    checkbox.setIcon(QIcon(icon_path))
                    checkbox.clicked.connect(lambda checked, t=task.title: self.on_checkbox_clicked(t))
                    layout.addWidget(checkbox)

                    # Task title on the left
                    title_label = QLabel(task.title)
                    layout.addWidget(title_label)

                    # Add stretching space between title and date
                    layout.addStretch()

                    # Time remaining and date on the right
                    time_text = self.get_time_remaining(task.due_date)
                    time_label = QLabel(time_text)
                    if task.due_date < datetime.now():
                        time_label.setStyleSheet("color: red;")
                    layout.addWidget(time_label)

                    # Create list item and set the widget
                    item = QListWidgetItem()
                    item.setSizeHint(container.sizeHint())
                    self.task_list.addItem(item)
                    self.task_list.setItemWidget(item, container)

                # Completed tasks
                for task in task_list.completed_tasks:
                    self.history_list.addItem(
                        f"{task.title} (Completed: {task.completed_date.strftime('%d/%m/%Y')})"
                    )

    def add_task(self):
        if not self.current_list:
            QMessageBox.warning(self, "Warning", "Please select a task list first")
            return

        dialog = TaskDialog(self)
        if dialog.exec():
            task = dialog.get_task_data()
            self.data_store.add_task(self.current_list, task)
            self.load_tasks()

    # Removed complete_task method as it's replaced by checkbox functionality

    def show_task_details(self, item):
        task_title = item.text().split(" (Due")[0]
        for task_list in self.data_store.get_task_lists():
            if task_list.name == self.current_list:
                for task in task_list.tasks:
                    if task.title == task_title:
                        QMessageBox.information(
                            self,
                            "Task Details",
                            f"Title: {task.title}\n\n"
                            f"Description: {task.description}\n\n"
                            f"Due Date: {task.due_date.strftime('%Y-%m-%d')}\n"
                            f"Type: {task.task_type.value}"
                        )
                        break

    def delete_task_list(self):
        current_item = self.list_widget.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a task list to delete")
            return

        list_name = current_item.text()
        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete the list '{list_name}' and all its tasks?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.data_store.delete_task_list(list_name)
            if self.current_list == list_name:
                self.current_list = None
                self.task_list.clear()
                self.history_list.clear()
            self.load_task_lists()

def main():
    print("Starting application...")
    app = QApplication(sys.argv)
    
    # Set application icon
    icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'icons', 'check.png')
    app.setWindowIcon(QIcon(icon_path))
    
    print("Created QApplication")
    window = MainWindow()
    print("Created MainWindow")
    window.show()
    print("Showing window")
    sys.exit(app.exec())

if __name__ == "__main__":
    print("Script is running directly")
    main()
