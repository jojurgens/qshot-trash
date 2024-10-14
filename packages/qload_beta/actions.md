# Qload CommandManager

Manages and executes commands. Responsible for initializing commands,
connecting them with UI actions, and handling the execution logic.

`CommandManager` holds a dict - `_commands` - where keys are command identifiers
(e.g., *'OPEN_FILE'*), and values are instances of command classes (e.g., `OpenCommand()`).

When created, `CommandManager` instantiates specific command classes,
passing them any required arguments, and stores these instances in the `_commands` dict.

In order to execute a command, call `execute_command`  with an operation identifier
(e.g., *'OPEN_FILE'*). This will determine which command instance to use. `CommandManager` will call
its `execute` method with any necessary parameters (such as file paths or asset variations).

Upon completion, commands may emit signals (e.g., *'operation_completed'*, *'operation_failed'*),
which are connected to slots in the `CommandManager` or UI components for handling, such as
updating the UI, logging messages, etc.

### Main Methods:

* `_execute_command`:
Executes a specified command based on the operation identifier, preparing any necessary
arguments such as file paths or asset variations. It then triggers the command's `execute` method.

* `create_file`:
Handles the creation of a  new file if the targeted file does not exist, potentially
offering to create it through a user dialog.

* `on_shit_created`:
Handles post-creation tasks, such as registering the new file.

* `register_file`:
Registers a file in the database, potentially showing a dialog for thumbnail creation.
The manager listens for signals from command objects indicating completion or progress,
allowing for UI updates or further actions based on command outcomes.

### Command Definitions and Execution Flow:

Commands are defined as classes extending a base `Command` class, each implementing an
`execute` method. This method encapsulates the command's logic, such as file operations
or interaction with external applications like Maya.

1. **Command Invocation**:
   When a UI action is triggered (e.g., a button press to open a file), `CommandManager`
   determines the appropriate command based on the action's identifier.
2. **Command Execution**:
   The manager calls the `execute` method of the corresponding command object,
   passing any necessary parameters such as file paths or asset information.
3. **Signal Emission**:
   Upon completion, commands may emit signals (e.g., operation completed, error occurred),
   which are connected to slots in the `CommandManager` or UI components for handling
   (e.g., updating the UI, showing messages).
4. **Result Handling**:
   The `CommandManager` or UI components handle the results or feedback from the
   command's execution, such as refreshing views or displaying success/error messages.

Commands may return a variety of results depending on their nature, including boolean
success indicators, file paths of created or modified files, or more complex data
structures representing operation outcomes. The `CommandManager` processes these
results to coordinate the application's state and UI.

## Simplified example:

    ```python
    from PyQt5.QtCore import QObject, pyqtSignal

    class BaseCommand:
        """Base command class with a signal for command execution result."""
        commandExecuted = pyqtSignal(str)

        def __init__(self, operation, **kwargs):
            self.operation = operation
            self.kwargs = kwargs

        def execute(self):
            """Placeholder for the command execution logic."""
            raise NotImplementedError("Command execution logic should be implemented in subclasses.")

    class SimpleCommand(BaseCommand):
        """A simple command that just returns a success message."""
        def execute(self):
            # Simulating some logic that could be executing a file operation, etc.
            result = f"Command '{self.operation}' executed successfully with args {self.kwargs}"
            self.commandExecuted.emit(result)
            return result

    class CommandManager(QObject):
        """Simplified CommandManager initializing and managing commands."""
        def __init__(self):
            super().__init__()
            self.commands = {}

            # Simulating passed arguments as would be in the actual implementation.
            args = {'operation': 'SimpleOperation', 'additional_arg': 'example'}

            # Initializing a simple command as part of the command manager.
            self.simple_command = SimpleCommand(**args)
            self.commands[args['operation']] = self.simple_command

            # Connecting the commandExecuted signal of the SimpleCommand to a slot to handle results.
            self.simple_command.commandExecuted.connect(self.handle_command_result)

        def execute_command(self, operation):
            """Executes a command based on the operation identifier."""
            command = self.commands.get(operation)
            if command:
                print(f"Executing command: {operation}")
                command.execute()
            else:
                print(f"No command found for operation: {operation}")

        def handle_command_result(self, result):
            """Handles the result of command execution."""
            print(f"Command Result: {result}")

    # Example usage
    if __name__ == "__main__":
        manager = CommandManager()
        manager.execute_command('SimpleOperation')
    ```
