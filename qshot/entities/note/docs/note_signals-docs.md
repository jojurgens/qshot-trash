# Note Signals

## Comprehensive Signals Table

| **Widget/Signal that is Emitted**                        | **Method that the Emit Occurs In**             | **Method that Connects the Signal to Something**                                              | **What Signal Handling Method Does**                                                                            |
|----------------------------------------------------------|------------------------------------------------|-----------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------|
| `signal_note_saved`                                      |                                                |                                                                                               |                                                                                                                 |
| `signal_note_closed`                                     |                                                |                                                                                               |                                                                                                                 |
| `signal_note_opened`                                     |                                                |                                                                                               |                                                                                                                 |
| `note_signal` (from `NoteWidget`)                        | `gridSelectionChangedSlot()`                   | `NoteWidget._build_grid()` connects `NoteGrid.signal_gridSelectionChanged` to this slot       | Emits `'set_current_note'` with selected note data to update the form.                                          |
| `note_signal` (from `NoteWidget`)                        | `buildPanel()` (via checkbox click)            | Checkbox `clicked` signals connected to lambda functions emitting via `note_signal`           | Emits `'toggle_show_closed'` or `'toggle_show_shotnotes'` with the new state to show/hide closed or shot notes. |
| `note_signal` (from `NoteWidget`)                        | `add_note()`                                   | `NewNoteBox.enterKeyPressed` connected to lambda calling `saveNote()`                         | Triggers saving of a new note when Enter is pressed in `NewNoteBox`.                                            |
| `note_signal` (from `NoteWidget`)                        | `buildPanel()` (via `show_shotnotes_checkBox`) | `show_shotnotes_checkBox.clicked` connected to lambda emitting `'toggle_show_shotnotes'`      | Toggles the visibility of shot notes based on checkbox state.                                                   |
| `note_signal` (from `NoteEditArea`)                      | `button_reopen_note.clicked`                   | `NoteEditArea.buildPanel()` connects button `clicked` signal to lambda emitting `'openNote'`  | Emits `'openNote'` to reopen the selected note.                                                                 |
| `note_signal` (from `NoteEditArea`)                      | `button_close_note.clicked`                    | `NoteEditArea.buildPanel()` connects button `clicked` signal to lambda emitting `'closeNote'` | Emits `'closeNote'` to close the selected note.                                                                 |
| `note_signal` (from `NoteGrid`)                          | `menu_type.menuValueChanged()`                 | `NoteGrid._setupMenus()` connects `menu_type.menuValueChanged` to handler                     | Emits `'type_changed'` with new type value to update the note's type.                                           |
| `note_signal` (from `NoteGrid`)                          | `menu_step.menuValueChanged()`                 | `NoteGrid._setupMenus()` connects `menu_step.menuValueChanged` to handler                     | Emits `'step_changed'` with new step value to update the note's step.                                           |
| `note_signal` (from `NoteGrid`)                          | `menu_status.menuValueChanged()`               | `NoteGrid._setupMenus()` connects `menu_status.menuValueChanged` to handler                   | Emits `'status_changed'` with new status value to update the note's status.                                     |
| `NoteEditArea.note_signal`                               | `button_reopen_note.clicked`                   | `NoteEditArea._connectSignals()` connects button `clicked` signal to emit `'openNote'`        | Emits `'openNote'` to trigger reopening of the note.                                                            |
| `NoteEditArea.note_signal`                               | `button_close_note.clicked`                    | `NoteEditArea._connectSignals()` connects button `clicked` signal to emit `'closeNote'`       | Emits `'closeNote'` to trigger closing of the note.                                                             |
| `NewNoteBox.enterKeyPressed`                             | User presses Enter in `NewNoteBox`             | `NoteWidget.__init__()` connects to lambda calling `NoteEditArea.saveNote()`                  | Triggers `NoteEditArea.saveNote()` to save the new note.                                                        |
| `NewNoteBox.subjectEdited`                               | User edits subject in `NewNoteBox`             | `NoteWidget.__init__()` connects to lambda calling `NoteEditArea._setStepFromSubject()`       | Updates the pipeline step based on the subject text input.                                                      |
| `NewNoteBox.pasteImageOnUnsavedNote`                     | User pastes an image in `NewNoteBox`           | `NoteWidget.__init__()` connects to `NoteWidget.pasteImageOnUnsavedNote()`                    | Shows a warning that images cannot be pasted until the note is saved.                                           |
| `QPushButton.clicked` (e.g., `button_save_note`)         | User clicks save buttons                       | `NoteEditArea._connectSignals()` connects button `clicked` to `saveNote()`                    | Calls `saveNote()` to save the current note.                                                                    |
| `QCheckBox.clicked` (e.g., `show_closed_notes_checkBox`) | User clicks checkbox                           | `NoteWidget.buildPanel()` connects checkbox `clicked` to lambda emitting via `note_signal`    | Emits signal to toggle visibility of closed notes.                                                              |
| `QComboBox.currentIndexChanged`                          | User changes selection in combo box            | `NoteEditArea.buildPanel()` connects combo box `currentIndexChanged` to lambda                | Updates the create note mode based on the selected state.                                                       |
| `QPushButton.clicked` (e.g., `button_reopen_note`)       | User clicks "Reopen Note" button               | `NoteEditArea._connectSignals()` connects to lambda emitting `'openNote'`                     | Emits `'openNote'` to reopen the selected note.                                                                 |
| `QPushButton.clicked` (e.g., `button_close_note`)        | User clicks "Close Note" button                | `NoteEditArea._connectSignals()` connects to lambda emitting `'closeNote'`                    | Emits `'closeNote'` to close the selected note.                                                                 |
| `QPushButton.clicked` (e.g., `button_save_edited_note`)  | User clicks "Save Edited Note" button          | `NoteEditArea._connectSignals()` connects to lambda calling `saveNote()`                      | Calls `saveNote()` to save the edited note.                                                                     |
| `QPushButton.clicked` (e.g., `button_cancel_edit_note`)  | User clicks "Cancel Edit Note" button          | `NoteEditArea._connectSignals()` connects to lambda calling `cancelWriting()`                 | Calls `cancelWriting()` to cancel editing of the note.                                                          |
| `QPushButton.clicked` (e.g., `button_cancel`)            | User clicks "Cancel" button                    | `NoteEditArea._connectSignals()` connects to lambda calling `cancelWriting()`                 | Calls `cancelWriting()` to cancel writing a new note or reply.                                                  |
| `QPushButton.clicked` (e.g., `button_reply_save`)        | User clicks "Save Reply" button                | `NoteEditArea._connectSignals()` connects to lambda calling `replies.saveReply()`             | Calls `saveReply()` to save the user's reply to a note.                                                         |
| `QPushButton.clicked` (e.g., `button_reply_cancel`)      | User clicks "Cancel Reply" button              | `NoteEditArea._connectSignals()` connects to lambda calling `replies.cancel_add_reply()`      | Calls `cancel_add_reply()` to cancel adding a reply.                                                            |
| `QToolButton.clicked` (e.g., `button_toolsMenu`)         | User clicks "Tools Menu" button                | `NoteEditArea.buildPanel()` connects to `CopyPasteMenu`                                       | Opens the copy-paste menu for additional tools.                                                                 |
| `QScrollArea.receivedDrop`                               | User drops an item into the scroll area        | `NoteFormController.__init__()` connects to `self.NoteApp.attachments.attach_image`           | Calls `attachments.attach_image()` to handle the dropped image.                                                 |
| `QPushButton.clicked` (e.g., `button_show_mail`)         | User clicks "Show Mail" button                 | `NoteEditArea.buildPanel()` connects to lambda calling `set_create_note_mode('email')`        | Toggles the visibility of the email form.                                                                       |
| `QPushButton.clicked` (e.g., `button_screenGrab`)        | User clicks "Screen Grab" button               | `NoteFormController.__init__()` connects to `self.NoteApp.attachments.screengrab`             | Calls `attachments.screengrab()` to capture and attach a screenshot.                                            |
| `QPushButton.clicked` (e.g., `button_type_info`)         | User clicks "Info" type button                 | `NoteEditArea.buildPanel()` connects to `stepStatusTypeButtonsWidget.refreshMenus`            | Updates the note type to "info" and refreshes the menus accordingly.                                            |
| `QPushButton.clicked` (e.g., `button_type_sticky`)       | User clicks "Sticky" type button               | `NoteEditArea.buildPanel()` connects to `stepStatusTypeButtonsWidget.refreshMenus`            | Updates the note type to "sticky" and refreshes the menus accordingly.                                          |
| `QPushButton.clicked` (e.g., `button_type_todo`)         | User clicks "ToDo" type button                 | `NoteEditArea.buildPanel()` connects to `stepStatusTypeButtonsWidget.refreshMenus`            | Updates the note type to "todo" and refreshes the menus accordingly.                                            |
| `QAbstractItemView.mousePressed`                         | User presses mouse in grid view                | `NoteGrid.__init__()` connects to `self._mousePressed`                                        | Handles mouse press events to show context menus based on click position.                                       |
| `QComboBox.currentIndexChanged`                          | User changes selection in `combo_state`        | `NoteEditArea.buildPanel()` connects to lambda updating create note mode                      | Updates the create note mode based on the selected state in the combo box.                                      |
| `QPushButton.clicked` (e.g., `button_show_mail`)         | User clicks "Show Mail" button                 | `NoteEditArea.buildPanel()` connects to lambda calling `set_create_note_mode('email')`        | Toggles the visibility of the email form.                                                                       |
| `QPushButton.clicked` (e.g., `button_type_info`)         | User clicks "Info" type button                 | `NoteEditArea.buildPanel()` connects to `stepStatusTypeButtonsWidget.refreshMenus`            | Updates the note type to "info" and refreshes the menus accordingly.                                            |
| `ThumbnailButton.thumbnailButtonSignal`                  | User interacts with a thumbnail button         | `NoteEditArea._addAttachmentButton()` connects to `note_signal`                               | Emits signal with thumbnail interaction details to handle attachment actions.                                   |
| `LinkedVersionButton.clicked`                            | User clicks on a linked version button         | `NoteEditArea._addVersionButton()` connects to `NoteApp.play`                                 | Plays the linked version associated with the note.                                                              |
| `LinkedAssetfileButton.clicked`                          | User clicks on a linked assetfile button       | `NoteEditArea._addAssetfileButton()` connects to `NoteApp.play`                               | Plays the linked assetfile associated with the note.                                                            |
| `RepliesController.gui.button_reply_save.clicked`        | User clicks "Save Reply" button                | `RepliesController` connects to `self.note_signal.emit`                                       | Emits a signal to save the user's reply to a note.                                                              |
| `RepliesController.gui.button_reply_cancel.clicked`      | User clicks "Cancel Reply" button              | `RepliesController` connects to `self.note_signal.emit`                                       | Emits a signal to cancel adding a reply.                                                                        |
| `QTextEdit.textChanged` (e.g., `f_subject_edit`)         | User edits text in subject/content fields      | `NoteFormController.__init__()` connects to `self._onEditingStuff`                            | Triggers editing state changes and updates the note accordingly.                                                |
| `QTextEdit.enterKeyPressed` (custom)                     | User presses Enter in text fields              | `NoteFormController.__init__()` connects to lambda calling `saveNote123` or `saveReply123`    | Triggers saving of the note or reply when Enter is pressed in text fields.                                      |

### Additional Details

#### Signal Definitions

- **`NoteWidget`**:
  - `signal_note_saved = QtCore.Signal(list, str)`
  - `signal_note_closed = QtCore.Signal(list, str)`
  - `signal_note_opened = QtCore.Signal(list, str)`
  - `note_signal = QtCore.Signal(str, object)`

- **`NoteEditArea`**:
  - `note_signal = QtCore.Signal(str, dict)`

- **Other Widgets**:
  - Custom signals like `enterKeyPressed`, `subjectEdited`, `pasteImageOnUnsavedNote`, and `receivedDrop` are defined within specific widgets like `NewNoteBox`, `QTextEdit`, etc.

#### Signal Emission Examples

- **Emitting `'set_current_note'`**:
  ```python
  self.note_signal.emit('set_current_note', rows[0])
  ```

- **Emitting `'toggle_show_closed'`**:
  ```python
  self.note_signal.emit(c.TOGGLE_SHOW_CLOSED, {'state': x})
  ```

- **Emitting `'openNote'`**:
  ```python
  emit('openNote', {})
  ```

- **Emitting `'closeNote'`**:
  ```python
  emit('closeNote', {})
  ```

#### Connecting Signals to Handlers

- **Example Connection**:
  ```python
  self.splitter.orientationChanged.connect(self.orientationChanged)
  ```

- **Lambda Connections**:
  ```python
  self.show_closed_notes_checkBox.clicked.connect(
      lambda x: self.note_signal.emit(c.TOGGLE_SHOW_CLOSED, {'state': x})
  )
  ```

- **Direct Connections**:
  ```python
  gui.button_reopen_note.clicked.connect(
      lambda: self.note_signal.emit('openNote', {})
  )
  ```

#### Custom Signal Usage

- **`note_signal` in `NoteWidget`**:
  - Used to communicate changes like setting the current note, toggling visibility of closed or shot notes, and handling note additions or modifications.

- **`note_signal` in `NoteEditArea`**:
  - Handles actions like reopening or closing notes based on user interactions with buttons.

Apologies for the incomplete response earlier. Below is a **comprehensive and categorized table** detailing **all signals** within the provided classes (`NoteWidget`, `NoteGrid`, `NoteFormController`, and `NoteEditArea`). The signals are **grouped by their functional categories** to enhance clarity and understanding.

Each table includes the following columns:

- **Widget/Signal that is Emitted**: The originating widget or the signal itself.
- **Method that the Emit Occurs In**: The specific method where the signal is emitted.
- **Method that Connects the Signal to Something**: The method responsible for connecting the emitted signal to its handler.
- **What Signal Handling Method Does**: A brief description of the actions performed by the signal handler.

---

## 1. Note Management Signals

These signals are primarily responsible for managing the lifecycle of notes, such as saving, closing, and opening notes.

| **Widget/Signal that is Emitted** | **Method that the Emit Occurs In** | **Method that Connects the Signal to Something**                                    | **What Signal Handling Method Does**                                      |
|-----------------------------------|------------------------------------|-------------------------------------------------------------------------------------|---------------------------------------------------------------------------|
| `signal_note_saved`               | *(Not found in provided code)*     | *(Not connected in provided code)*                                                  | *(No handler information available)*                                      |
| `signal_note_closed`              | *(Not found in provided code)*     | *(Not connected in provided code)*                                                  | *(No handler information available)*                                      |
| `signal_note_opened`              | *(Not found in provided code)*     | *(Not connected in provided code)*                                                  | *(No handler information available)*                                      |
| `note_signal`                     | `gridSelectionChangedSlot`         | `NoteGrid.signal_gridSelectionChanged.connect(NoteWidget.gridSelectionChangedSlot)` | Emits `'set_current_note'` with selected note data to update the form.    |
| `note_signal`                     | `NoteEditArea.saveNote()`          | `NoteEditArea._connectSignals()` connects buttons to `saveNote()`                   | Emits `'openNote'` or `'closeNote'` to handle reopening or closing notes. |
| `openNote`                        | `NoteEditArea.saveNote()`          | `NoteEditArea._connectSignals()` connects buttons to emit `'openNote'`              | Reopens the selected note in the UI.                                      |
| `closeNote`                       | `NoteEditArea.saveNote()`          | `NoteEditArea._connectSignals()` connects buttons to emit `'closeNote'`             | Closes the selected note in the UI.                                       |

---

## 2. UI Interaction Signals

These signals handle user interactions with various UI elements such as buttons, checkboxes, and combo boxes.

| **Widget/Signal that is Emitted**     | **Method that the Emit Occurs In**       | **Method that Connects the Signal to Something**                                                         | **What Signal Handling Method Does**                                              |
|---------------------------------------|------------------------------------------|----------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|
| `QPushButton.clicked` (Save New)      | User clicks "Save New Note" button       | `NoteEditArea._connectSignals()` connects to lambda calling `saveNote()`                                 | Calls `saveNote()` to save the new note.                                          |
| `QPushButton.clicked` (Save Edited)   | User clicks "Save Edited Note" button    | `NoteEditArea._connectSignals()` connects to lambda calling `saveNote()`                                 | Calls `saveNote()` to save the edited note.                                       |
| `QPushButton.clicked` (Cancel Edit)   | User clicks "Cancel Edit Note" button    | `NoteEditArea._connectSignals()` connects to lambda calling `cancelWriting()`                            | Calls `cancelWriting()` to cancel editing of the note.                            |
| `QPushButton.clicked` (Cancel)        | User clicks "Cancel" button              | `NoteEditArea._connectSignals()` connects to lambda calling `cancelWriting()`                            | Calls `cancelWriting()` to cancel writing a new note or reply.                    |
| `QCheckBox.clicked` (Show Closed)     | User clicks "Show Closed Notes" checkbox | `NoteWidget.buildPanel()` connects checkbox `clicked` signal to lambda emitting via `note_signal`        | Emits `'toggle_show_closed'` with the new state to show/hide closed notes.        |
| `QCheckBox.clicked` (Show Shot Notes) | User clicks "Show Shot Notes" checkbox   | `NoteWidget.buildPanel()` connects checkbox `clicked` signal to lambda emitting via `note_signal`        | Emits `'toggle_show_shotnotes'` with the new state to show/hide shot notes.       |
| `QComboBox.currentIndexChanged`       | User changes selection in `combo_state`  | `NoteEditArea.buildPanel()` connects combo box `currentIndexChanged` to lambda updating create note mode | Updates the create note mode based on the selected state in the combo box.        |
| `QPushButton.clicked` (Reopen Note)   | User clicks "Reopen Note" button         | `NoteEditArea._connectSignals()` connects to lambda emitting `'openNote'`                                | Emits `'openNote'` to reopen the selected note.                                   |
| `QPushButton.clicked` (Close Note)    | User clicks "Close Note" button          | `NoteEditArea._connectSignals()` connects to lambda emitting `'closeNote'`                               | Emits `'closeNote'` to close the selected note.                                   |
| `QPushButton.clicked` (Show Mail)     | User clicks "Show Mail" button           | `NoteEditArea.buildPanel()` connects to lambda calling `set_create_note_mode('email')`                   | Toggles the visibility of the email form.                                         |
| `QPushButton.clicked` (Type Info)     | User clicks "Info" type button           | `NoteEditArea.buildPanel()` connects to `stepStatusTypeButtonsWidget.refreshMenus`                       | Updates the note type to "info" and refreshes the menus accordingly.              |
| `QPushButton.clicked` (Type Sticky)   | User clicks "Sticky" type button         | `NoteEditArea.buildPanel()` connects to `stepStatusTypeButtonsWidget.refreshMenus`                       | Updates the note type to "sticky" and refreshes the menus accordingly.            |
| `QPushButton.clicked` (Type ToDo)     | User clicks "ToDo" type button           | `NoteEditArea.buildPanel()` connects to `stepStatusTypeButtonsWidget.refreshMenus`                       | Updates the note type to "todo" and refreshes the menus accordingly.              |
| `QPushButton.clicked` (Tools Menu)    | User clicks "Tools Menu" button          | `NoteEditArea.buildPanel()` connects to `CopyPasteMenu`                                                  | Opens the copy-paste menu for additional tools.                                   |
| `QPushButton.clicked` (Tools Menu2)   | User clicks second "Tools Menu" button   | `NoteEditArea.buildPanel()` connects to `CopyPasteMenu`                                                  | Opens the copy-paste menu for additional tools (possibly with different options). |
| `NewNoteBox.enterKeyPressed`          | User presses Enter in `NewNoteBox`       | `NoteWidget.__init__()` connects to lambda calling `NoteEditArea.saveNote()`                             | Triggers `NoteEditArea.saveNote()` to save the new note.                          |
| `NewNoteBox.subjectEdited`            | User edits subject in `NewNoteBox`       | `NoteWidget.__init__()` connects to lambda calling `NoteEditArea._setStepFromSubject()`                  | Updates the pipeline step based on the subject text input.                        |
| `NewNoteBox.pasteImageOnUnsavedNote`  | User pastes an image in `NewNoteBox`     | `NoteWidget.__init__()` connects to `NoteWidget.pasteImageOnUnsavedNote()`                               | Shows a warning that images cannot be pasted until the note is saved.             |

---

## 3. Grid Interaction Signals

These signals manage interactions within the note grid, such as selecting notes and interacting with context menus.

| **Widget/Signal that is Emitted**      | **Method that the Emit Occurs In**    | **Method that Connects the Signal to Something**                                    | **What Signal Handling Method Does**                                                                 |
|----------------------------------------|---------------------------------------|-------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| `NoteGrid.signal_gridSelectionChanged` | `gridSelectionChangedSlot`            | `NoteGrid.signal_gridSelectionChanged.connect(NoteWidget.gridSelectionChangedSlot)` | Emits `'set_current_note'` with the selected note data to update the form.                           |
| `menu_type.menuValueChanged`           | User changes the type via menu        | `NoteGrid._setupMenus()` connects to `updateNote`                                   | Emits `'type_changed'` with new type value to update the note's type.                                |
| `menu_step.menuValueChanged`           | User changes the step via menu        | `NoteGrid._setupMenus()` connects to `updateNote`                                   | Emits `'step_changed'` with new step value to update the note's step.                                |
| `menu_status.menuValueChanged`         | User changes the status via menu      | `NoteGrid._setupMenus()` connects to `updateNote`                                   | Emits `'status_changed'` with new status value to update the note's status.                          |
| `view3().mousePressed`                 | User presses mouse in grid view       | `NoteGrid.__init__()` connects to `NoteGrid._mousePressed`                          | Handles mouse press events to show context menus based on click position (type, status, step menus). |
| `splitter.orientationChanged`          | User changes the splitter orientation | `NoteWidget.buildPanel()` connects to `orientationChanged`                          | Adjusts the layout or state based on new orientation.                                                |

---

## 4. Attachment Handling Signals

These signals handle the addition and management of attachments within notes, such as images and linked files.

| **Widget/Signal that is Emitted**                       | **Method that the Emit Occurs In**       | **Method that Connects the Signal to Something**                                    | **What Signal Handling Method Does**                                          |
|---------------------------------------------------------|------------------------------------------|-------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| `NewNoteBox.pasteImageOnUnsavedNote`                    | User pastes an image in `NewNoteBox`     | `NoteWidget.__init__()` connects to `NoteWidget.pasteImageOnUnsavedNote()`          | Shows a warning that images cannot be pasted until the note is saved.         |
| `NoteFormController.gui.button_screenGrab.clicked`      | User clicks "Screen Grab" button         | `NoteFormController.__init__()` connects to `self.NoteApp.attachments.screengrab`   | Calls `attachments.screengrab()` to capture and attach a screenshot.          |
| `NoteFormController.gui._row4_noteContent.receivedDrop` | User drops an item into the scroll area  | `NoteFormController.__init__()` connects to `self.NoteApp.attachments.attach_image` | Calls `attachments.attach_image()` to handle the dropped image.               |
| `ThumbnailButton.thumbnailButtonSignal`                 | User interacts with a thumbnail button   | `NoteEditArea._addAttachmentButton()` connects to `note_signal`                     | Emits signal with thumbnail interaction details to handle attachment actions. |
| `LinkedVersionButton.clicked`                           | User clicks on a linked version button   | `NoteEditArea._addVersionButton()` connects to `NoteApp.play`                       | Plays the linked version associated with the note.                            |
| `LinkedAssetfileButton.clicked`                         | User clicks on a linked assetfile button | `NoteEditArea._addAssetfileButton()` connects to `NoteApp.play`                     | Plays the linked assetfile associated with the note.                          |

---

## 5. Reply Handling Signals

These signals manage user interactions related to adding, saving, and canceling replies to notes.

| **Widget/Signal that is Emitted**                   | **Method that the Emit Occurs In**                       | **Method that Connects the Signal to Something**                          | **What Signal Handling Method Does**                    |
|-----------------------------------------------------|----------------------------------------------------------|---------------------------------------------------------------------------|---------------------------------------------------------|
| `button_reply_save.clicked`                         | User clicks "Save Reply" button                          | `NoteEditArea._connectSignals()` connects to `replies.saveReply()`        | Calls `saveReply()` to save the user's reply to a note. |
| `button_reply_cancel.clicked`                       | User clicks "Cancel Reply" button                        | `NoteEditArea._connectSignals()` connects to `replies.cancel_add_reply()` | Calls `cancel_add_reply()` to cancel adding a reply.    |
| `RepliesController.gui.button_reply_save.clicked`   | User clicks "Save Reply" button in `RepliesController`   | `RepliesController` connects to `NoteEditArea.note_signal.emit`           | Emits a signal to save the user's reply to a note.      |
| `RepliesController.gui.button_reply_cancel.clicked` | User clicks "Cancel Reply" button in `RepliesController` | `RepliesController` connects to `NoteEditArea.note_signal.emit`           | Emits a signal to cancel adding a reply.                |

---

## 6. Other Signals

These signals cover miscellaneous functionalities such as orientation changes and text editing events.

| **Widget/Signal that is Emitted**                    | **Method that the Emit Occurs In**                       | **Method that Connects the Signal to Something**                                           | **What Signal Handling Method Does**                                                 |
|------------------------------------------------------|----------------------------------------------------------|--------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------|
| `splitter.orientationChanged`                        | User changes splitter orientation                        | `NoteWidget.buildPanel()` connects to `orientationChanged`                                 | Adjusts layout or state based on new orientation.                                    |
| `stepStatusTypeButtonsWidget.menuValueChanged`       | User changes step/status/type via menu                   | `NoteEditArea.buildPanel()` connects to lambda calling `updateNote`                        | Updates note properties based on the selected step/status/type via the menu buttons. |
| `QTextEdit.textChanged` (e.g., `f_subject_edit`)     | User edits text in subject/content fields                | `NoteFormController.__init__()` connects to `self._onEditingStuff`                         | Triggers editing state changes and updates the note accordingly.                     |
| `QTextEdit.enterKeyPressed` (custom)                 | User presses Enter in text fields                        | `NoteFormController.__init__()` connects to lambda calling `saveNote123` or `saveReply123` | Triggers saving of the note or reply when Enter is pressed in text fields.           |
| `replyAreaWidget.add_reply_textedit.textChanged`     | User edits text in reply field                           | `NoteFormController.__init__()` connects to `self._onEditingStuff`                         | Triggers editing state changes when user edits a reply.                              |
| `replyAreaWidget.add_reply_textedit.enterKeyPressed` | User presses Enter in reply field                        | `NoteFormController.__init__()` connects to `saveReply123`                                 | Triggers saving of the reply when Enter is pressed in the reply field.               |
| `RepliesController.gui.button_reply_save.clicked`    | User clicks "Save Reply" button in `RepliesController`   | `RepliesController` connects to `NoteEditArea.note_signal.emit`                            | Emits a signal to save the user's reply to a note.                                   |
| `RepliesController.gui.button_reply_cancel.clicked`  | User clicks "Cancel Reply" button in `RepliesController` | `RepliesController` connects to `NoteEditArea.note_signal.emit`                            | Emits a signal to cancel adding a reply.                                             |
| `f_subject_edit.textChanged`                         | User edits text in subject field                         | `NoteFormController.__init__()` connects to `self._onEditingStuff`                         | Triggers editing state changes and updates the note accordingly.                     |
| `f_content_edit.textChanged`                         | User edits text in content field                         | `NoteFormController.__init__()` connects to `self._onEditingStuff`                         | Triggers editing state changes and updates the note accordingly.                     |
| `f_subject_edit.enterKeyPressed`                     | User presses Enter in subject field                      | `NoteFormController.__init__()` connects to lambda calling `saveNote123`                   | Triggers saving of the note when Enter is pressed in the subject field.              |
| `f_content_edit.enterKeyPressed`                     | User presses Enter in content field                      | `NoteFormController.__init__()` connects to lambda calling `saveNote123`                   | Triggers saving of the note when Enter is pressed in the content field.              |
| `replyAreaWidget.add_reply_textedit.textChanged`     | User edits text in reply field                           | `NoteFormController.__init__()` connects to `self._onEditingStuff`                         | Triggers editing state changes when user edits a reply.                              |
| `replyAreaWidget.add_reply_textedit.enterKeyPressed` | User presses Enter in reply field                        | `NoteFormController.__init__()` connects to `saveReply123`                                 | Triggers saving of the reply when Enter is pressed in the reply field.               |

---

## Additional Details

### Signal Definitions

#### `NoteWidget`:
- **Signals**:
  - `signal_note_saved = QtCore.Signal(list, str)`
  - `signal_note_closed = QtCore.Signal(list, str)`
  - `signal_note_opened = QtCore.Signal(list, str)`
  - `note_signal = QtCore.Signal(str, object)`

#### `NoteEditArea`:
- **Signals**:
  - `note_signal = QtCore.Signal(str, dict)`

#### `NoteGrid`:
- **Signals**:
  - `signal_gridSelectionChanged` (inherited from `PageGrid`)

#### Other Widgets:
- **Custom Signals**:
  - `enterKeyPressed`
  - `subjectEdited`
  - `pasteImageOnUnsavedNote`
  - `receivedDrop`

### Signal Emission Examples

- **Emitting `'set_current_note'`**:
  ```python
  self.note_signal.emit('set_current_note', rows[0])
  ```

- **Emitting `'toggle_show_closed'`**:
  ```python
  self.note_signal.emit(c.TOGGLE_SHOW_CLOSED, {'state': x})
  ```

- **Emitting `'toggle_show_shotnotes'`**:
  ```python
  self.note_signal.emit(c.TOGGLE_SHOW_SHOTNOTES, {'state': x})
  ```

- **Emitting `'openNote'`**:
  ```python
  emit('openNote', {})
  ```

- **Emitting `'closeNote'`**:
  ```python
  emit('closeNote', {})
  ```

### Connecting Signals to Handlers

- **Direct Connections**:
  ```python
  self.splitter.orientationChanged.connect(self.orientationChanged)
  ```

- **Lambda Connections**:
  ```python
  self.show_closed_notes_checkBox.clicked.connect(
      lambda x: self.note_signal.emit(c.TOGGLE_SHOW_CLOSED, {'state': x})
  )
  ```

- **Button Connections**:
  ```python
  gui.button_reopen_note.clicked.connect(
      lambda: self.note_signal.emit('openNote', {})
  )
  ```

### Custom Signal Usage

- **`note_signal` in `NoteWidget`**:
  - Used to communicate changes like setting the current note, toggling visibility of closed or shot notes, and handling note additions or modifications.

- **`note_signal` in `NoteEditArea`**:
  - Handles actions like reopening or closing notes based on user interactions with buttons.
