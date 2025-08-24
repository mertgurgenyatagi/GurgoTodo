import json
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from models import TaskList, Task

class DataStore:
    def __init__(self, file_path: str = "todo_data.json"):
        self.file_path = Path(file_path)
        self.task_lists: List[TaskList] = []
        self.load_data()

    def load_data(self):
        if self.file_path.exists():
            with open(self.file_path, 'r') as f:
                data = json.load(f)
                self.task_lists = [TaskList.from_dict(tl) for tl in data['task_lists']]
        else:
            # Create default lists if no data exists
            self.task_lists = [
                TaskList(name="Personal", tasks=[], completed_tasks=[]),
                TaskList(name="Work", tasks=[], completed_tasks=[])
            ]
            self.save_data()

    def save_data(self):
        data = {
            'task_lists': [tl.to_dict() for tl in self.task_lists]
        }
        with open(self.file_path, 'w') as f:
            json.dump(data, f, indent=2)

    def get_task_lists(self) -> List[TaskList]:
        return self.task_lists

    def add_task_list(self, name: str) -> TaskList:
        task_list = TaskList(name=name, tasks=[], completed_tasks=[])
        self.task_lists.append(task_list)
        self.save_data()
        return task_list

    def rename_task_list(self, old_name: str, new_name: str):
        for task_list in self.task_lists:
            if task_list.name == old_name:
                task_list.name = new_name
                self.save_data()
                break

    def delete_task_list(self, name: str):
        self.task_lists = [tl for tl in self.task_lists if tl.name != name]
        self.save_data()

    def add_task(self, list_name: str, task: Task):
        for task_list in self.task_lists:
            if task_list.name == list_name:
                task_list.tasks.append(task)
                self.save_data()
                break

    def complete_task(self, list_name: str, task_title: str):
        for task_list in self.task_lists:
            if task_list.name == list_name:
                for task in task_list.tasks:
                    if task.title == task_title:
                        task.completed = True
                        task.completed_date = datetime.now()
                        task_list.completed_tasks.append(task)
                        task_list.tasks.remove(task)
                        self.save_data()
                        break

    def delete_task(self, list_name: str, task_title: str):
        for task_list in self.task_lists:
            if task_list.name == list_name:
                task_list.tasks = [t for t in task_list.tasks if t.title != task_title]
                self.save_data()
                break
