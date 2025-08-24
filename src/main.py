import sys
import os
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QLabel, QListWidget, QCalendarWidget,
    QDialog, QTextEdit, QComboBox, QMessageBox, QTabWidget, QListWidgetItem,
    QFrame, QCheckBox, QMenu, QSpinBox
)
from PyQt6.QtCore import Qt, QDate, QSize, QPoint
from PyQt6.QtGui import QIcon, QAction, QColor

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

        # Task type with recurrence options
        type_container = QWidget()
        type_layout = QVBoxLayout(type_container)
        type_layout.setContentsMargins(0, 0, 0, 0)
        
        self.task_type = QComboBox()
        self.task_type.addItems(["One-time", "Recurring"])
        self.task_type.currentTextChanged.connect(self.on_task_type_changed)
        type_layout.addWidget(QLabel("Task Type:"))
        type_layout.addWidget(self.task_type)

        # Recurrence options (initially hidden)
        self.recurrence_container = QWidget()
        recurrence_layout = QHBoxLayout(self.recurrence_container)
        recurrence_layout.setContentsMargins(0, 0, 0, 0)
        
        # Repeat every X ...
        self.recurrence_value = QSpinBox()
        self.recurrence_value.setMinimum(1)
        self.recurrence_value.setValue(1)
        self.recurrence_value.setMaximum(365)
        recurrence_layout.addWidget(QLabel("Repeat every"))
        recurrence_layout.addWidget(self.recurrence_value)
        
        self.recurrence_unit = QComboBox()
        self.recurrence_unit.addItems(["Days", "Weeks", "Months"])
        recurrence_layout.addWidget(self.recurrence_unit)
        recurrence_layout.addStretch()
        
        self.recurrence_container.setVisible(False)
        type_layout.addWidget(self.recurrence_container)
        layout.addWidget(type_container)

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

    def on_task_type_changed(self, task_type):
        self.recurrence_container.setVisible(task_type == "Recurring")

    def get_task_data(self) -> Task:
        title = self.title_edit.text()
        description = self.description_edit.toPlainText()
        due_date = self.calendar.selectedDate().toPyDate()
        task_type = TaskType.RECURRING if self.task_type.currentText() == "Recurring" else TaskType.ONE_TIME

        recurrence_pattern = None
        if task_type == TaskType.RECURRING:
            value = self.recurrence_value.value()
            unit = self.recurrence_unit.currentText().lower()
            recurrence_pattern = f"{value} {unit}"

        return Task(
            title=title,
            description=description,
            due_date=datetime.combine(due_date, datetime.min.time()),
            task_type=task_type,
            recurrence_pattern=recurrence_pattern
        )

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gürgen To-Do")
        self.setMinimumSize(800, 600)
        
        # Set up application icon
        icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'icons', 'check.png')
        self.app_icon = QIcon(icon_path)
        self.setWindowIcon(self.app_icon)
        
        self.data_store = DataStore()
        self.current_list = None
        self.is_master_list = False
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
        left_layout.addWidget(QLabel("Task Lists"))
        
        # Add Master List button at the top with distinct styling
        master_list_button = QPushButton("📋 Master List")
        master_list_button.clicked.connect(lambda: self.on_list_selected(None, is_master=True))
        master_list_button.setMinimumHeight(40)
        master_list_button.setStyleSheet("""
            QPushButton {
                background-color: #4a90e2;
                color: white;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 14px;
                margin: 5px 0;
            }
            QPushButton:hover {
                background-color: #357abd;
            }
        """)
        left_layout.addWidget(master_list_button)
        
        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(lambda item: self.on_list_selected(item, is_master=False))
        
        add_list_layout = QHBoxLayout()
        self.new_list_edit = QLineEdit()
        add_list_button = QPushButton("Add List")
        add_list_button.clicked.connect(self.add_task_list)
        add_list_layout.addWidget(self.new_list_edit)
        add_list_layout.addWidget(add_list_button)
        
        delete_list_button = QPushButton("Delete List")
        delete_list_button.clicked.connect(self.delete_task_list)
        delete_list_button.setStyleSheet("background-color: #ffcccc;")

        left_layout.addWidget(self.list_widget)
        left_layout.addLayout(add_list_layout)
        left_layout.addWidget(delete_list_button)

        # Right panel (Tasks)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)

        # Tab widget for active and completed tasks
        self.tab_widget = QTabWidget()
        
        # Active tasks tab
        active_tab = QWidget()
        active_layout = QVBoxLayout(active_tab)
        active_layout.setContentsMargins(10, 10, 10, 10)
        active_layout.setSpacing(10)
        
        # Add buttons at the top
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        
        add_task_button = QPushButton("New")
        add_task_button.clicked.connect(self.add_task)
        
        delete_task_button = QPushButton("Delete")
        delete_task_button.clicked.connect(self.delete_selected_task)
        
        button_layout.addWidget(add_task_button)
        button_layout.addWidget(delete_task_button)
        button_layout.addStretch()
        
        active_layout.addWidget(button_container)
        
        self.task_list = QListWidget()
        self.task_list.itemClicked.connect(self.show_task_details)
        self.task_list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)        # Set background color for the task list
        self.task_list.setStyleSheet("""
            QListWidget {
                background-color: white;
            }
            QListWidget::item { 
                border-bottom: 1px solid #ddd; 
                padding: 8px 5px;
                min-height: 30px;
            }
            QListWidget::item:hover { 
                background-color: #f0f0f0; 
            }
        """)

        active_layout.addWidget(self.task_list)

        # History tab
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)
        history_layout.setContentsMargins(10, 10, 10, 10)
        self.history_list = QListWidget()
        self.history_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.history_list.customContextMenuRequested.connect(self.show_history_context_menu)
        self.history_list.setStyleSheet("""
            QListWidget {
                background-color: white;
            }
            QListWidget::item { 
                border-bottom: 1px solid #ddd; 
                padding: 8px 5px;
                min-height: 30px;
            }
            QListWidget::item:hover { 
                background-color: #f0f0f0; 
            }
        """)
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

    def on_list_selected(self, item, is_master=False):
        self.current_list = "Master List" if is_master else (item.text() if item else None)
        self.is_master_list = is_master
        self.load_tasks()

    def get_time_remaining(self, due_date):
        now = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        due = due_date.replace(hour=0, minute=0, second=0, microsecond=0)
        time_diff = due - now
        
        days = time_diff.days
        if days < 0:
            return f"({abs(days)} days overdue   {due_date.strftime('%d/%m/%Y')})"
        elif days == 0:
            return f"(Today   {due_date.strftime('%d/%m/%Y')})"
        elif days == 1:
            return f"(Tomorrow   {due_date.strftime('%d/%m/%Y')})"
        else:
            return f"({days} days left   {due_date.strftime('%d/%m/%Y')})"

    def on_checkbox_clicked(self, task_title, list_name=None):
        target_list = list_name if list_name else self.current_list
        if not target_list:
            return
            
        # Find the task first
        task_list = next((tl for tl in self.data_store.get_task_lists() if tl.name == target_list), None)
        if not task_list:
            return
            
        task = next((t for t in task_list.tasks if t.title == task_title), None)
        if not task:
            return

        # If it's a recurring task, create the next occurrence
        if task.task_type == TaskType.RECURRING and task.recurrence_pattern:
            value, unit = task.recurrence_pattern.split()
            value = int(value)
            
            new_due_date = task.due_date
            if unit == "days":
                new_due_date = new_due_date.replace(day=new_due_date.day + value)
            elif unit == "weeks":
                new_due_date = new_due_date.replace(day=new_due_date.day + (value * 7))
            elif unit == "months":
                new_month = new_due_date.month + value
                new_year = new_due_date.year + (new_month - 1) // 12
                new_month = ((new_month - 1) % 12) + 1
                new_due_date = new_due_date.replace(year=new_year, month=new_month)
            
            # Create new task
            new_task = Task(
                title=task.title,
                description=task.description,
                due_date=new_due_date,
                task_type=TaskType.RECURRING,
                recurrence_pattern=task.recurrence_pattern
            )
            task_list.tasks.append(new_task)

        # Complete the current task
        self.data_store.complete_task(target_list, task_title)
        self.load_tasks()

    def load_tasks(self):
        if not self.current_list and not self.is_master_list:
            return

        self.task_list.clear()
        self.history_list.clear()

        # Set fixed width for task list to enable proper alignment
        self.task_list.setMinimumWidth(500)

        # Collect all tasks for display
        tasks_to_display = []
        for task_list in self.data_store.get_task_lists():
            if self.is_master_list or task_list.name == self.current_list:
                for task in task_list.tasks:
                    tasks_to_display.append((task, task_list.name))

        # Sort tasks by due date
        tasks_to_display.sort(key=lambda x: x[0].due_date)

        # Display tasks
        for task, list_name in tasks_to_display:
            # Create a widget to hold the task information
            container = QWidget()
            layout = QHBoxLayout(container)
            layout.setContentsMargins(5, 5, 5, 5)
            layout.setSpacing(10)

            # Checkbox on the far left
            checkbox = QCheckBox()
            checkbox.setMinimumSize(20, 20)
            checkbox.clicked.connect(lambda checked, t=task.title, ln=list_name: 
                                  self.on_checkbox_clicked(t, ln))
            layout.addWidget(checkbox)

            # Task title on the left
            title_text = f"{task.title}" if not self.is_master_list else f"{task.title} [{list_name}]"
            title_label = QLabel(title_text)
            title_label.setMinimumWidth(200)
            layout.addWidget(title_label)

            # Add stretching space between title and date
            layout.addStretch()

            # Time remaining and date on the right
            time_text = self.get_time_remaining(task.due_date)
            time_label = QLabel(time_text)
            time_label.setMinimumWidth(150)
            if task.due_date < datetime.now():
                time_label.setStyleSheet("color: red;")
            layout.addWidget(time_label)

            # Create list item and set the widget
            item = QListWidgetItem()
            item.setSizeHint(QSize(container.sizeHint().width(), 40))
            self.task_list.addItem(item)
            self.task_list.setItemWidget(item, container)

        # Display completed tasks
        completed_tasks = []
        for task_list in self.data_store.get_task_lists():
            if self.is_master_list or task_list.name == self.current_list:
                for task in task_list.completed_tasks:
                    completed_tasks.append((task, task_list.name))

        # Sort completed tasks by completion date
        completed_tasks.sort(key=lambda x: x[0].completed_date if x[0].completed_date else datetime.max)

        for task, list_name in completed_tasks:
            completion_date = task.completed_date.strftime('%d/%m/%Y') if task.completed_date else 'Unknown'
            task_text = f"{task.title}" if not self.is_master_list else f"{task.title} [{list_name}]"
            self.history_list.addItem(f"{task_text} (Completed: {completion_date})")

    def add_task(self):
        if not self.current_list and not self.is_master_list:
            QMessageBox.warning(self, "Warning", "Please select a task list first")
            return
        
        if self.is_master_list:
            QMessageBox.warning(self, "Warning", "Cannot add tasks directly to the Master List. Please select a specific list.")
            return

        dialog = TaskDialog(self)
        if dialog.exec():
            task = dialog.get_task_data()
            self.data_store.add_task(self.current_list, task)
            self.load_tasks()

    def delete_selected_task(self):
        current_item = self.task_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a task to delete")
            return

        widget = self.task_list.itemWidget(current_item)
        if not widget:
            return

        # Get the task title from the widget
        title_label = widget.layout().itemAt(1).widget()  # The label is the second widget in the layout
        task_title = title_label.text()
        
        # If we're in master list view, extract the actual title
        if self.is_master_list and "[" in task_title and "]" in task_title:
            task_title, list_name = task_title.split(" [", 1)
            list_name = list_name.rstrip("]")
        else:
            list_name = self.current_list

        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete the task '{task_title}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.data_store.delete_task(list_name, task_title)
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

    def show_history_context_menu(self, position):
        menu = QMenu()
        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(self.delete_history_item)
        menu.addAction(delete_action)
        
        # Show context menu at cursor position
        menu.exec(self.history_list.viewport().mapToGlobal(position))

    def delete_history_item(self):
        current_item = self.history_list.currentItem()
        if not current_item:
            return

        # Extract task title, handling both master list and regular view formats
        task_text = current_item.text().split(" (Completed")[0]
        if "[" in task_text and "]" in task_text and self.is_master_list:
            # Master list format: "Task Name [List Name]"
            task_title = task_text.split(" [")[0]
            list_name = task_text.split("[")[1].split("]")[0]
            target_lists = [list_name]
        else:
            # Regular view format: "Task Name"
            task_title = task_text
            target_lists = [self.current_list] if not self.is_master_list else [tl.name for tl in self.data_store.get_task_lists()]

        # Remove the task from all relevant lists
        for task_list in self.data_store.get_task_lists():
            if task_list.name in target_lists:
                task_list.completed_tasks = [t for t in task_list.completed_tasks if t.title != task_title]
        
        self.data_store.save_data()
        self.load_tasks()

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
