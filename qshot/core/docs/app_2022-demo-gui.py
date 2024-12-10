import datetime as dt
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget
import sys

class Context:
    """Holds datetime and count."""
    def __init__(self):
        self.datetime = dt.datetime.now()
        self.count = 0

class CoreApp:
    """Manages context updates and widget connections."""
    def __init__(self):
        self.context = Context()
        self._children = []
        self._subscribers = []

    def set_context(self, context):
        """Updates context and notifies children."""
        self.context = context
        self.push_context()

    def push_context(self):
        """Notifies all children and subscribers of context changes."""
        for child in self._children:
            if hasattr(child, 'contextChanged'):
                child.contextChanged(self.context)
        for child, properties in self._subscribers:
            data = {prop: getattr(self.context, prop) for prop in properties}
            if hasattr(child, 'propsChanged'):
                child.propsChanged(data)

    def connect(self, child):
        """Connects a child for full context updates."""
        self._children.append(child)

    def subscribe(self, child, properties):
        """Subscribes a child to specific context properties."""
        self._subscribers.append((child, properties))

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

class SimpleApp(QtWidgets.QWidget):
    """Main application window."""
    def __init__(self, app):
        super().__init__()
        self.app = app

        # Setup UI
        self.button = UpdateButton(app)
        self.label_all = FullContextLabel()
        self.label_count = CountOnlyLabel()

        layout = QVBoxLayout()
        layout.addWidget(self.button)
        layout.addWidget(self.label_all)
        layout.addWidget(self.label_count)
        self.setLayout(layout)

        # Connect widgets
        self.app.connect(self.label_all)
        self.app.subscribe(self.label_count, ['count'])

if __name__ == "__main__":
    qt_app = QtWidgets.QApplication(sys.argv)
    core_app = CoreApp()
    demo = SimpleApp(core_app)
    demo.show()
    sys.exit(qt_app.exec_())