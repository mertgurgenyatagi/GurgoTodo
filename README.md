# Gürgen To-Do

**Version 1.0**

A modern, feature-rich desktop To-Do List application built with Python and PyQt6.

![Application Screenshot](icons/check.png)

## Features

### Core Functionality
- **Task Lists Management**: Create, delete, and organize multiple task lists
- **Master List View**: See all tasks across all lists in one unified view
- **Task Creation**: Add new tasks with detailed information
- **Task Completion**: Mark tasks as complete with checkbox functionality
- **Task Deletion**: Remove tasks permanently with confirmation dialogs
- **History Tracking**: View completed tasks with completion dates

### Advanced Features
- **Recurring Tasks**: Set up tasks that automatically recreate after completion
  - Daily, weekly, or monthly recurrence patterns
  - Customizable intervals (e.g., every 2 weeks, every 3 months)
- **Due Date Management**: Calendar-based date selection with visual indicators
- **Overdue Detection**: Visual highlighting of overdue tasks
- **Rich Task Details**: Add descriptions and detailed information to tasks
- **Persistent Storage**: All data automatically saved to local JSON file

### User Interface
- **Modern Design**: Clean, intuitive interface with professional styling
- **Dual-tab Layout**: Separate views for active tasks and history
- **Visual Feedback**: Color-coded due dates and status indicators
- **Context Menus**: Right-click functionality for additional actions
- **Responsive Design**: Adaptable layout that works on different screen sizes

## Installation

### Prerequisites
- Python 3.8 or higher
- Windows operating system

### Dependencies
Install the required packages using pip:

```bash
pip install -r requirements.txt
```

Required packages:
- PyQt6 >= 6.0.0

### Running from Source
1. Clone the repository:
   ```bash
   git clone https://github.com/mertgurgenyatagi/GurgoTodo.git
   cd GurgoTodo
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python src/main.py
   ```

### Executable Version
A standalone executable is available in the `dist/` folder:
- `Gürgen To-Do.exe` - No Python installation required

## Usage

### Getting Started
1. Launch the application
2. You'll see default "Personal" and "Work" task lists
3. Select a task list from the left panel
4. Click "New" to create your first task

### Creating Tasks
1. Click the "New" button
2. Fill in the task details:
   - **Title**: Short description of the task
   - **Description**: Detailed information (optional)
   - **Due Date**: Use the calendar picker
   - **Task Type**: Choose between One-time or Recurring
   - **Recurrence**: Set pattern for recurring tasks

### Managing Tasks
- **Complete a Task**: Click the checkbox next to the task
- **Delete a Task**: Select the task and click "Delete" button
- **View Details**: Click on a task to see full details
- **View History**: Switch to the "History" tab to see completed tasks

### Task Lists
- **Create New List**: Enter name and click "Add List"
- **Delete List**: Select list and click "Delete List"
- **Master List**: Click "📋 Master List" to see all tasks

### Recurring Tasks
When you complete a recurring task, a new instance is automatically created based on the recurrence pattern:
- **Daily**: Next occurrence tomorrow
- **Weekly**: Next occurrence in specified weeks
- **Monthly**: Next occurrence in specified months

## Data Storage

Task data is automatically saved to `todo_data.json` in the application directory. This file contains:
- All task lists and their tasks
- Task details (title, description, due dates, recurrence patterns)
- Completion history
- Application settings

**Note**: The data file is excluded from version control and remains local to your machine.

## Development

### Project Structure
```
GurgoTodo/
├── src/
│   ├── main.py          # Main application entry point
│   ├── models.py        # Data models (Task, TaskList)
│   └── data_store.py    # Data persistence layer
├── icons/
│   └── check.png        # Application icon
├── dist/
│   └── Gürgen To-Do.exe # Compiled executable
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

### Building Executable
To create a new executable:

```bash
# Install PyInstaller
pip install pyinstaller

# Build executable
python -m PyInstaller --name "Gürgen To-Do" --onefile --windowed --icon=icons/check.png --add-data "icons/check.png;icons" src/main.py
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Technical Details

### Architecture
- **Frontend**: PyQt6 for modern, native GUI
- **Data Models**: Python dataclasses for type safety
- **Storage**: JSON-based persistence with automatic backups
- **Date Handling**: Python datetime with timezone awareness

### Performance
- Optimized for thousands of tasks
- Minimal memory footprint
- Fast startup and responsive UI
- Efficient data serialization

## Version History

### Version 1.0 (Current)
- Initial release
- Complete task management functionality
- Recurring tasks support
- Master list view
- Task deletion with confirmation
- Professional UI design
- Executable distribution

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Author

**Mert Gürgen Yatağı**
- Email: mert.gurgenyatagi@gmail.com
- GitHub: [@mertgurgenyatagi](https://github.com/mertgurgenyatagi)

## Acknowledgments

- PyQt6 team for the excellent GUI framework
- Python community for comprehensive documentation
- Beta testers for valuable feedback

---

*Gürgen To-Do - Organize your life, one task at a time.*
