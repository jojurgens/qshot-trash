# CoreApp: Foundation of QShot Applications

## Introduction

The `CoreApp` class is a common starting point for QShot applications - both gui and commandline. It manages essential functionalities such as context changes, logging, error reporting, and communication between parent and child apps or widgets.

The main purpose of CoreApp is to make managing application/gui state easier, and to effeciently push state changes to all child widgets. Aditionally, CoreApp handles a few user login things, and provides error reporting functiinality. More stuff may be added in the future.

**NOTE:** CoreApp is used by QClock, MySpace and several other Qshot applications. It is NOT used by the main Qshot gui, which prefers the good ol' spaghetti approach - though porting it to CoreApp may eventually happen.

## Communication with Children


```python
# Very simplified, none-working example
class Context:
    """Holds application state."""
    def __init__(self):
        self.foo = 1
        self.bar = 2
        self.booboo = True

class App(CoreApp):
    # Here we could have had lots of code managing api queries and
    # gui settings and context changes and all that jazz
    # In this example, we only show what happens when widgets have
    # been connected and the context has been updated:

    def push_context(self):
        # There's no need to actually implement this method - it is already
        # part of the standard CoreApp class. We're only including it here
        # to show how things work behind the scenes

        # Push WHOLE context object to CONNECTED widgets whenever it is changed
        for child in self.children:
            child.context_changed(self.context)

        # Push ONLY specific context values to widgets that are SUBSCRIBING
        # to them, and only when the vakue has actually changed from the value
        # in use on the widget
        for child, properties in self._subscribers:
            child.props_changed({...})

    def message_from_child(self, action, args):
        # There are many ways to implement communication from children to the app.
        # Here is one way that isn\t more tighly coupled than stictly necessary
        if action=='button_clicked':
            print('Someone clicked a button', args)

class ConnectedButton:
    """Button that receives whole context each time any part of it is changed."""
    def __init__(self, app):
        app.subscribe(self, "foo")  # Subscribe to changes to 'foo'
        self.clicked.connect(
            lambda x: app.message_from_child('button_clicked', {'hello': '1234'})
        )

    def context_changed(self, context):
        self.setText(context.foo)
        self.setToolTip(context.boo)
        self.setENabled(context.booboo)

class SubscribedLineEdit:
    """LineEdit that receives messages when a subscribed value is changed."""
    def __init__(self, app):
        app.subscribe(self, "foo")

    def props_changed(self, key, value):
        self.setText(value)
```


While `CoreApp` is designed to be used with Qt guis, it does not use the traditional signal/slot mechanisms. This simplifies communication by avoiding a complex web of signal-slot connections through deep widget hierarchies. Instead, widgets call the app directly, and the app pushes updates directly to them, making it easier to trace and debug code without chasing signals across multiple layers.

This approach is closer to the reactive model used by web frameworks such as React and Vue, which both provide a single, shared `context` that acts as the source of truth for application state. In Vue/React, components automatically re-render when the state changes. In `CoreApp`, connected components are automatically notified of `context` updates, and can be designed to behave  like Vue/React components when  state changes.

CoreApp currently allows widgets to call app methods directly, but this will hange...




## Simple Example
```python

class Context:
    """Holds application state as a dictionary."""
    def __init__(self):
        self.data = {}

class CoreApp:
    """Core application managing state and updates."""
    def __init__(self):
        self.context = Context()
        self._children = []

    def set_context(self, key, value):
        """Updates context and notifies children."""
        self.context.data[key] = value
        self.push_context()

    def push_context(self):
        """Notifies all connected components about context changes."""
        for child in self._children:
            if hasattr(child, 'context_changed'):
                child.context_changed(self.context)

    def connect(self, child):
        """Connects a child component to receive context updates."""
        self._children.append(child)

# Example of a component receiving updates
class DisplayWidget:
    """Receives and displays updates from CoreApp."""
    def context_changed(self, context):
        print(f"Updated Context: {context.data}")

# Example of a component pushing updates to CoreApp
class InputWidget:
    """Sends updates to CoreApp."""
    def __init__(self, app):
        self.app = app

    def update_context(self, key, value):
        print(f"Sending update: {key} = {value}")
        self.app.set_context(key, value)

# Main program
if __name__ == "__main__":
    # Initialize CoreApp
    app = CoreApp()

    # Create components
    display = DisplayWidget()
    input_widget = InputWidget(app)

    # Connect display to CoreApp
    app.connect(display)

    # Simulate updates
    input_widget.update_context("name", "Alice")
    input_widget.update_context("age", 30)
```

## QT Example
And another simflified example that uses Qt gui widgets:

```python

class Context:
    """Holds datetime and count."""
    def __init__(self):
        self.datetime = dt.datetime.now()
        self.count = 0

class MyApp(CoreApp):
    """Manages context updates and widget connections."""
    def __init__(self):
        super().__init__()
        self.context = Context()

    def increment_count(self):
        """Increments count and updates datetime."""
        self.context.count += 1
        self.context.datetime = dt.datetime.now()
        self.set_context(self.context)

class UpdateButton(QPushButton):
    """Button to trigger context updates."""
    def __init__(self, app, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.app = app
        self.setText("Click Me")
        self.clicked.connect(self.on_click)

    def on_click(self):
        """Triggers context update."""
        self.app.increment_count()

class FullContextLabel(QLabel):
    """Displays count and datetime."""
    def contextChanged(self, context):
        """Updates label with full context."""
        self.setText(f"Count: {context.count}, Time: {context.datetime}")

class CountOnlyLabel(QLabel):
    """Displays only the count."""
    def propsChanged(self, props):
        """Updates label with count."""
        self.setText(f"Count: {props['count']}")
```

## The QClock App

### Implementation Details of QClock Class

`QClock` extends `CoreApp` and introduces functionalities tailored to managing and displaying time logs and tasks within a specific week or day. It builds on the base state/context management provided by `CoreApp` while integrating domain-specific operations, such as task handling and user-based configurations.

#### CoreApp Integration

- **State Management**:
  QClock modifies and extends the `set_context` method to include custom attributes (`week`, `user`, `qclock_entries`) relevant to its use case.
  Changes to the state trigger updates across the application and any subscribed widgets.

- **Event Handling**:
  Implements additional methods like `message_from_child` to process actions initiated by UI components, maintaining separation between logic and UI.

#### Context and Configuration

- The `Context` object manages attributes specific to QClock, such as `week`, `date`, `user`, and fetched task data (`qclock_entries` and `tasks`).
- Provides compatibility with legacy settings while transitioning to newer configurations like `app_id_2024`.

#### User and Task Operations

- Introduces user-specific data resolution (`set_user`), fetching detailed user records when needed.
- Task-related functionality includes:
  - Adding activities (`add_weekview_activity`).
  - Copying prior week data (`copy_previous_week`).
  - Batch editing tasks (`batch_set_value`).

#### Flex Hours Integration

- Supports optional tracking of flex hours, with operations for fetching, updating, and injecting this data into the application state.

#### GUI-Specific Adjustments

- Extends `CoreApp` to handle GUI-specific workflows, such as emitting signals for UI updates (`somethingHappened.emit`) and managing user interactions via warnings and pop-ups.
- Retains compatibility with both headless and GUI-based contexts.

#### Error and Message Reporting

- Custom error and message handling tailored to the operational context (`show_error`, `show_warning`).

### Summary

QClock leverages the `CoreApp` framework for reactive context updates and augments it with task-specific and user-centric features. Its design supports both legacy compatibility and incremental modernization while focusing on task and time management efficiency.
