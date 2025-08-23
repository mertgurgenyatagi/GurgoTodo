from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
import json
from enum import Enum

class TaskType(Enum):
    ONE_TIME = "one_time"
    RECURRING = "recurring"

@dataclass
class Task:
    title: str
    description: str
    due_date: datetime
    task_type: TaskType
    completed: bool = False
    completed_date: Optional[datetime] = None
    recurrence_pattern: Optional[str] = None  # For recurring tasks

    def to_dict(self):
        return {
            'title': self.title,
            'description': self.description,
            'due_date': self.due_date.isoformat(),
            'task_type': self.task_type.value,
            'completed': self.completed,
            'completed_date': self.completed_date.isoformat() if self.completed_date else None,
            'recurrence_pattern': self.recurrence_pattern
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data['title'],
            description=data['description'],
            due_date=datetime.fromisoformat(data['due_date']),
            task_type=TaskType(data['task_type']),
            completed=data['completed'],
            completed_date=datetime.fromisoformat(data['completed_date']) if data['completed_date'] else None,
            recurrence_pattern=data['recurrence_pattern']
        )

@dataclass
class TaskList:
    name: str
    tasks: List[Task]
    completed_tasks: List[Task]

    def to_dict(self):
        return {
            'name': self.name,
            'tasks': [task.to_dict() for task in self.tasks],
            'completed_tasks': [task.to_dict() for task in self.completed_tasks]
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data['name'],
            tasks=[Task.from_dict(t) for t in data['tasks']],
            completed_tasks=[Task.from_dict(t) for t in data['completed_tasks']]
        )
