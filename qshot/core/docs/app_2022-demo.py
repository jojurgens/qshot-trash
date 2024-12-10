from __future__ import annotations

class Context:
    """`Context` holds values for `foo`, `bar`, and `kaboohm`."""

    def __init__(self, foo=0, bar=0, kaboohm=0):
        # Initialize context values
        self.foo = foo
        self.bar = bar
        self.kaboohm = kaboohm

class CoreApp:
    """`CoreApp` holds the context and a list of child objects and subscribers."""
    def __init__(self):
        self.context = Context()
        self._children = []
        self._subscribers = []

    def set_context(self, context):
        """
        Update the context and push it to all connected children and subscribers.
        """
        self.context = context
        self.push_context()

    def push_context(self):
        """
        Push the current context to all children that are connected to the full context.
        """
        print(f"Pushing context: foo={self.context.foo}, "
              f"bar={self.context.bar}, kaboohm={self.context.kaboohm}")
        for child in self._children:
            # Notify each child that the context has changed
            child.contextChanged(self.context)

        # Push context updates to subscribers (those interested in specific properties)
        self._push_to_subscribers()

    def _push_to_subscribers(self):
        """
        Push only specific updates to children who subscribe to specific context properties
        """
        for child, properties in self._subscribers:
            props = {}
            for prop in properties:
                # Gather the updated values for subscribed properties
                props[prop] = getattr(self.context, prop)
            if props:
                # Call the child's propsChanged method with the updated property values
                child.propsChanged(props)

    def subscribe(self, child: object, keys: list[str]):
        """
        Subscribe a widget to receive specific context properties (`keys`) when they change.
        Other changes to context will not be sent to subcribers.
        """
        self._subscribers.append((child, keys))

    def connect(self, child):
        """
        Set an object as a child of the app, in order to receive full context updates.
        """
        self._children.append(child)

    def message_from_child(self, what_did, updated_value):
        """
        Receive message from child class and apply changes. This is used as an alternative
        to Qt's signal/slot mechanism, to avoid having to maintain a hierearchy of
        Qt signals moving through tons of parent widgets until they make it to the app.
        """
        # Log the message from the child and update the context with the new value
        print(f"Message from child: {what_did} changed to {updated_value}")
        setattr(self.context, what_did, updated_value)
        # Push the updated context to all children and subscribers
        self.push_context()

class ChildAllContext:
    def contextChanged(self, context):
        # Receive the full context update and react to it
        print(
            f"ChildAllContext received:"
            f" foo={context.foo}, bar={context.bar}, kaboohm={context.kaboohm}"
        )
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