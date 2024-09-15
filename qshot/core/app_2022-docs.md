# CoreApp

This module is a foundational part of the QShot application framework, designed to manage the core functionality of
QShot-based applications. It provides a basic structure that can be extended by more specific apps or GUIs within the
QShot ecosystem. CoreApp is designed to handle a variety of tasks including:

* **Application Lifecycle Management**:
CoreApp manages the app's lifecycle from initialization to termination,
handling internal state such as context, logging, and child widgets.
It allows easy extension of new applications based on its core functionality.

* **Context Management**:
CoreApp uses a "context" to manage the app’s state. The context is
propagated to child widgets, which can either be connected (receiving all
context updates) or subscribed (receiving specific property updates).

* **Child-Parent App Structure**:
CoreApp supports hierarchical app relationships, enabling child apps to
inherit properties like logging, error reporting, and context from parent
apps. Useful for building complex apps with interdependent modules.

* **Error Reporting and Logging**:
CoreApp includes error logging, which can be sent to external services like
RollBar, or displayed to the user via print statements or GUI dialogs,
depending on the environment.

* **GUI vs. Non-GUI Functionality**:
CoreApp works in both GUI and non-GUI modes. In GUI mode, messages and
warnings are shown via dialogs; in non-GUI mode, they are printed or raised
as exceptions. This flexibility allows creating headless or interactive
apps using the same framework.

* **Inter-app Communication**:
CoreApp facilitates communication between apps and widgets through a message
system, reducing the need for Qt signal chaining and simplifying message passing.

* **Extendability**:
CoreApp is designed for subclassing. Developers can extend its functionality
to implement specific app logic (e.g., GUI apps, clock apps) without rewriting
core features like logging or context management.

**NOTE:** CoreApp is used by QClock, MySpace and several other Qshot
applications. It is NOT used by the main Qshot gui, which prefers the
spaghetti approach, though porting it to CoreApp is in progress.

---

### Key Concepts:

#### Context

The context represents the current state of the application, often used to
store data that needs to be shared across different parts of the app.
CoreApp allows child widgets to connect to this context or subscribe to
specific properties within it. When the context is updated, connected
widgets are notified of the change via their `contextChanged` or
`context_changed` methods. Subscribed widgets only receive updates if the
context properties they are interested in have changed.

Context is propagated downward to child widgets, allowing them to stay
synchronized with the app’s state. It’s also pushed selectively to
subscribed widgets that are interested in specific data points.

#### Logging and Error Handling

Logging is an important part of the CoreApp framework. If an app is
running in a GUI environment, errors and logs can be reported to external
services like RollBar. If not, they are printed or raised as exceptions.
This allows the developer to quickly identify issues, while still
providing the option to integrate with more advanced monitoring systems.

Each app can attach its own logger, and error reporting is customizable
with the ability to send detailed reports containing the current state of
the app, the user, and the environment.

#### Child Widgets and Subscriptions

Child widgets can be connected to the app, receiving full updates whenever
the context changes. Alternatively, they can subscribe to specific context
properties. When those properties are updated, the app pushes the changes
to the subscribed widgets. This allows for fine-grained control over which
widgets get updated and when, improving performance by not flooding all
widgets with unnecessary updates.

#### Parent-Child App Relationships

An app in the CoreApp framework can be the parent of one or more child
apps. This is useful in cases where multiple apps or submodules work
together within a larger application. For example, a main app may control
multiple smaller apps or widgets, ensuring that they all share a common
context or state. Child apps can inherit logging and error reporting
configurations from the parent app, reducing the need for redundant setup
across apps.

#### Message Reporting

CoreApp provides methods for reporting messages to external services,
showing messages or warnings to the user, or logging errors. Messages can
be sent with additional metadata or payloads to external monitoring
services such as RollBar, allowing for detailed monitoring of the app’s
behavior in production environments.

---

### Example
```python

    """ Simplified example of a framework for managing application state,
    context, and interactions between parent apps and child widgets.

    The `Context` class holds values for `foo`, `bar`, and `kaboohm`.

    The `CoreApp`, the `__init__` holds the context and alist of child widgets
    and subscribers.

    `set_context` updates the app’s context and pushes it to all
    connected children and subscribers. This is done via `push_context`,
    which sends full context updates to connected children - and
    `_push_to_subscribers`, which targets specific context updates to
    subscribed widgets.

    The `connect` method registers child widgets to receive all context
    updates, and `subscribe` registers widgets to only receive updates on
    specific properties. The `message_from_child` method allows child
    components to send messages or changes directly back to the app
    (rather than through a hierearchy of Qt signals moving through tons of
    parent widgets), triggering context updates.

    Child classes can either respond to full context updates or subscribe to
    specific property changes, sending updates back to `CoreApp` when
    necessary.

    """

    class Context:
        def __init__(self, foo=0, bar=0, kaboohm=0):
            # Initialize context values
            self.foo = foo
            self.bar = bar
            self.kaboohm = kaboohm

    class CoreApp:
        def __init__(self):
            # Initialize the core app with default context and empty child/subscriber lists
            self.context = Context()
            self._children = []
            self._subscribers = []

        def set_context(self, context):
            # Update the current context and push it to all connected and subscribed children
            self.context = context
            self.push_context()

        def push_context(self):
            # Push the current context to all children that are connected to the full context
            print(f"Pushing context: foo={self.context.foo}, "
                  f"bar={self.context.bar}, kaboohm={self.context.kaboohm}")
            for child in self._children:
                # Notify each child that the context has changed
                child.contextChanged(self.context)

            # Push context updates to subscribers (those interested in specific properties)
            self._push_to_subscribers()

        def _push_to_subscribers(self):
            # Push updates to children who subscribe to specific context properties
            for child, properties in self._subscribers:
                props = {}
                for prop in properties:
                    # Gather the updated values for subscribed properties
                    props[prop] = getattr(self.context, prop)
                if props:
                    # Call the child's propsChanged method with the updated property values
                    child.propsChanged(props)

        def subscribe(self, widget, keys):
            """Subscribe a widget to specific context properties."""
            # Register a widget and the specific properties it wants updates for
            self._subscribers.append((widget, keys))

        def connect(self, child):
            """Connect a child to receive full context updates."""
            # Add a child to the list of full-context receivers
            self._children.append(child)

        def message_from_child(self, what_did, updated_value):
            """Receive message from child class and apply changes."""
            # Log the message from the child and update the context with the new value
            print(f"Message from child: {what_did} changed to {updated_value}")
            setattr(self.context, what_did, updated_value)
            # Push the updated context to all children and subscribers
            self.push_context()

    class ChildAllContext:
        def contextChanged(self, context):
            # Receive the full context update and react to it
            print(f"ChildAllContext received: foo={context.foo}, bar={context.bar}, kaboohm={context.kaboohm}")
            if context.foo == 1:
                # Example logic: when foo equals 1, send a change message back to CoreApp
                app.message_from_child('foo', context.foo * 10)  # Multiply foo by 10 when it's 1

    class ChildFoo:
        def contextChanged(self, context):
            # This child doesn't care about the full context, so this method is a placeholder
            pass

        def propsChanged(self, props):
            # Receive specific updates for 'foo' and react accordingly
            print(f"ChildFoo received updated foo={props['foo']}")
            if props['foo'] == 5:
                # Example logic: when foo equals 5, send a change message back to CoreApp
                app.message_from_child('foo', props['foo'] + 5)  # Add 5 to foo when it's 5

    class ChildBar:
        def contextChanged(self, context):
            # This child doesn't care about the full context, so this method is a placeholder
            pass

        def propsChanged(self, props):
            # Receive specific updates for 'bar' and react accordingly
            print(f"ChildBar received updated bar={props['bar']}")
            if props['bar'] == 2:
                # Example logic: when bar equals 2, send a change message back to CoreApp
                app.message_from_child('bar', props['bar'] * 2)  # Multiply bar by 2 when it's 2

    if __name__=='__main__':
        # Create app instance
        app = CoreApp()

        # Create child instances
        child_all_context = ChildAllContext()
        child_foo = ChildFoo()
        child_bar = ChildBar()

        # Connect children that need full context
        app.connect(child_all_context)

        # Subscribe children that only care about specific properties
        app.subscribe(child_foo, ['foo'])
        app.subscribe(child_bar, ['bar'])

        # Initial context setup
        context = Context(foo=1, bar=2, kaboohm=3)
        app.set_context(context)

        # Simulate changing context through foo
        context.foo = 5
        app.set_context(context)
```

### Classes:

#### CoreApp
CoreApp is the primary class in this module, providing all the core functionality outlined above. It is designed to
be subclassed by more specific application classes. It handles context management, error reporting, child widget
connections, and message reporting. CoreApp is the backbone for managing the interaction between different parts of
an application, whether in a GUI or non-GUI environment.

A simplified
---

### CoreApp Methods:

#### __init__(self, attach_errorlogger, report_exceptions, parent_app, running_gui, **swallow)
The constructor initializes a CoreApp object. The app can optionally attach an error logger to sys.stderr, report
exceptions, and connect to a parent app. It also sets the running mode (GUI or non-GUI) and configures logging and
context management.

- **Parameters**:
    - attach_errorlogger: Flag to attach error logging to sys.stderr.
    - report_exceptions: Flag to report exceptions to error-tracking services.
    - parent_app: Parent app object, used in parent-child relationships.
    - running_gui: Boolean flag indicating if the app is running in a GUI environment.
    - **swallow: Any additional parameters that can be ignored but trigger an error if not handled.

#### set_context(self, context)
Sets the app’s context and pushes it to all connected child widgets or objects. This is used to update the internal
state of the app and ensure that child objects remain in sync with the current context.

- **Parameters**:
    - context: The new context object to set for the app.

#### refresh_context(self, *x, **xx)
Refreshes the app's context. This method is intended to be implemented by child classes, as it provides the logic
for updating the context based on app-specific needs.

Raises an Exception by default, as it is a placeholder method that must be implemented in subclasses.

#### push_context(self)
Pushes the current context to all connected child widgets. This method loops through all registered children and
calls their `contextChanged` or `context_changed` methods to update them with the new context. The method ensures
that any changes to the context are propagated down to the widgets that rely on it.

#### _push_to_subscribers(self)
Pushes specific context properties to subscribed child widgets. Subscribed widgets receive updates only when the
specific properties they are interested in have changed, as opposed to connected children, which receive all context
updates.

This method ensures that only the necessary updates are sent to each widget, improving performance and reducing
redundant updates.

#### connect(self, child, secret='')
Connects a child widget or object to the app, allowing it to receive context updates. The child must implement either
a `contextChanged` or `context_changed` method to receive these updates. The method also requires a secret key for
internal validation.

- **Parameters**:
    - child: The child object to connect to the app.
    - secret: A security key for validation (must be 'kdjdjd' for now).

#### subscribe(self, widget, keys)
Subscribes a widget or child object to specific properties in the app’s context. When the properties change, the
widget’s `propsChanged` method is called with the updated values. This is useful for widgets that only need to track
certain parts of the app’s state.

- **Parameters**:
    - widget: The widget that subscribes to context property changes.
    - keys: A list of context properties the widget is interested in.

#### report_message(self, msg, extra_data=None, payload_data=None, level='info', prefix='')
Sends a message to external logging services (like RollBar) or reports it locally. Messages can be sent with
additional metadata, and logs can be customized based on severity levels (e.g., 'info', 'error').

- **Parameters**:
    - msg: The message to log.
    - extra_data: Optional dictionary containing additional metadata.
    - payload_data: Additional data to include with the log (e.g., app state, user information).
    - level: The log level (e.g., 'info', 'error').
    - prefix: Optional prefix to prepend to the message text.

#### show_message(self, text='', timeout=2000)
Displays a message to the user. If the app is running in a GUI environment, the message is shown in a popup box.
Otherwise, it is printed to the console.

- **Parameters**:
    - text: The message to display.
    - timeout: The duration (in milliseconds) for which the message should be displayed (for GUI environments).

#### show_error(self, text, dialog_title='')
Displays an error message. In a GUI environment, it shows an error dialog. Otherwise, it raises an exception with
the provided message.

- **Parameters**:
    - text: The error message to display.
    - dialog_title: Optional title for the error dialog.

#### show_warning(self, text='', dialog_title='', none_gui='warn')
Displays a warning message. If running in a GUI environment, the warning is shown in a dialog. If running in a
non-GUI environment, the warning can either be printed or raised as a RuntimeError, depending on the `none_gui`
parameter.

- **Parameters**:
    - text: The warning message.
    - dialog_title: The title of the warning dialog (for GUI environments).
    - none_gui: How to handle warnings in non-GUI environments. 'warn' will log the warning, while 'raise' will
    raise a RuntimeError.

#### save_settings(self)
A placeholder method for saving application settings. The current version raises a NotImplementedError, but future
implementations could involve saving settings to JSON, YAML, INI files, or a database. This would allow user settings
to be persistent across sessions, and possibly even across different devices.

Raises NotImplementedError as the method has not yet been implemented.
