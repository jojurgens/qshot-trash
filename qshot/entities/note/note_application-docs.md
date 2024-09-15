
"""
# Note Application Module

This module provides classes and functionalities for managing notes within an application that integrates with entities such as tasks, shots, versions, and more. It includes both backend logic and gui components, allowing users to create, view, edit, and manage notes associated with different entities in a seamless manner.

### Overview

The module defines several key classes:

- `NoteApplicationSignals`: Manages Qt signals for note updates.
- `NoteContext`: Handles the context for notes related to a specific entity.
- `NoteApplication`: Provides core functionalities for managing notes.
- `NoteGuiApp`: Extends `NoteApplication` with gui functionalities for user interaction.

### NoteApplicationSignals

This class inherits from `QtCore.QObject` and defines Qt signals used by the application. Specifically, it declares the `note_updated` signal, which is emitted whenever a note is updated. This signal can be connected to slots in the gui to update the interface dynamically when notes change.

## NoteContext

	The Context is used throughout the application to keep track of the
	current entity (the parent of all the notes currently being displayed -
	e.g., task, shot) and all notes associated with it. All access of the
	current parent entity and its notes throughout the app is done by using
	the context's copy of this data.

	When an entity is selected in the parent gui (usually the QShot
	main window), the context is updated to reflect the new entity, and its
	notes are loaded from the database.

	Upon initial creation, the context's `current_note` value is set to None.
	This value is set to a specific note when one is selected in the gui.
-
## NoteApplication

`NoteApplication` is the core class that provides functionalities for
managing notes, including creating, saving, and retrieving notes, as well
as handling context changes. It inherits from `BaseApp`, which depends on
the environment and context in which the application is running.

#### Functionality

- **Context Management**: The `set_context` method establishes the context
for the application by setting the entity and optionally including
specific notes or setting the current note.

- **Note Operations**: Provides methods to create new notes, save replies
to existing notes, open and close notes, and play attached media.

- **Data Persistence**: Interacts with the database to save and retrieve
notes, ensuring that changes are persisted and consistent across sessions.

- **Signal Emission**: Emits signals when notes are updated, which can be
used by the gui to refresh displays and notify users of changes. ####
Example Usage


## NoteGuiApp

`NoteGuiApp` extends `NoteApplication` by adding gui functionalities,
managing user interactions within a graphical interface, handling signals
from the gui, and updating the gui components based on the application's
state.

#### Functionality

- **gui Building**: Constructs the gui components, including note panels
and forms, and connects them to the application logic.

- **Event Handling**: Listens for user actions like clicking buttons or
changing selections and executes corresponding commands.

- **Context Updates**: Overrides `set_context` to not only set the context
but also refresh the gui accordingly, ensuring that the current note is
properly displayed.

- **Command Execution**: Implements `execute_command` to respond to
commands from the gui, such as copying or pasting a note, opening or
closing a note, saving a reply, and handling attachments.

## Key Concepts

- **Context Management**: Encapsulates the current state related to notes
for a specific entity, making it easier to manage notes in relation to
that entity.

- **gui Integration**: Bridges the backend logic with the gui components,
ensuring that user actions are reflected in the application state and vice
versa.

- **Signal Handling**: Uses Qt signals and slots to communicate changes
between different components, especially for updating the gui when notes
are modified.

- **Data Persistence**: Saves and retrieves notes from the database,
ensuring that user changes are persisted across sessions.


## Detailed Flow

1. **Initialization**: The application initializes by setting up the
necessary contexts, signals, and gui components.

2. **Setting Context**: When an entity is selected, `set_context` is
called to load the relevant notes and set the current note.

3. **Loading Notes**: The `get_notes` method in `NoteContext` fetches
notes from the database, handling open and closed notes based on the
parameters.

4. **Displaying Notes**: The gui components are updated to display the
notes, with the current note's details shown in the form.

5. **User Interaction**: Users can create new notes, reply to existing
ones, attach files, and perform other actions through the gui.

6. **Saving Changes**: When changes are made, methods like `SAVE` and
`save_reply` handle the database updates and emit signals to refresh the
gui.

```
python
	# Initialize the gui application
	app = NoteGuiApp()

	# Build the gui components
	parent_widget = ...  # Some Qt widget
	app.build(parent_widget)

	# Set the context to a specific entity (e.g., a task)
	entity = {'entity_type': 'Task', 'id': 123, 'code': 'TASK-001', 'projectname': 'ProjectX'}
	app.set_context(entity)

	# Create a new note
	new_note = app.SAVE(
	    link_type='Task',
	    link_ids=[entity['id']],
	    subject='Review Design',
	    content='Please review the latest design updates.',
	    type='todo',
	    author='Designer'
	)

	# Reply to a note
	app.save_reply(
	    note=new_note,
	    content='I have reviewed the design and it looks good.'
	)

	# Close a note
	app.close_note()

	# Open a note
	app.open_note()
```
