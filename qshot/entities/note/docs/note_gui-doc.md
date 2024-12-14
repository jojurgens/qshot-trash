# Note gui hierarchy & widgets

## Sidepanel Hierarchy

`note_sidepanel.NoteWidget`
 
 ```
NoteWidget (main widget)
└─ mainLayout : QVBoxLayout
   └─ splitter : ToggleOrientationSplitter (vertical)
      ├─ top area (if pageType != 'Note')
      │  └─ splitterTopFrame : _NoteWidget
      │     └─ splitterTopLayout : QVBoxLayout
      │        ├─ headerWidget : NotePanelHeader
      │        ├─ noteGrid : NoteGrid
      │        │  └─ gridView : _qgrid.TreeView
      │        └─ checkBoxesBelowGrid : QHBoxLayout
      │           ├─ show_closed_notes_checkBox : ClosedNotesCheckBox
      │           └─ [optional] show_shotnotes_checkBox : QCheckBox
      └─ bottom area
         └─ edit_area : NoteEditArea (accessed via form._form)
            ├─ newNoteBox : NewNoteBox
            ├─ emailForm : EmailForm
            ├─ picture_boxes[] : ThumbnailButton
            ├─ combo_step : QComboBox
            ├─ combo_state : QComboBox (if present)
            ├─ f_subject_edit : QLineEdit
            ├─ f_content_edit : QTextEdit
            ├─ add_reply_textedit : QTextEdit
            ├─ button_status : QPushButton
            ├─ button_type : QPushButton
            ├─ button_step : QPushButton
            ├─ button_toolsMenu, button_toolsMenu2 : QToolButton (with menus)
            ├─ button_type_info, button_type_sticky, button_type_todo : QPushButton
            ├─ button_screenGrab : QPushButton
            ├─ button_show_mail : QPushButton
            ├─ attachedFilesWidget : QWidget (complex)
            ├─ noteAttachmentsWidget : QWidget (Layout for picture_boxes)
            ├─ _versionButton : LinkedVersionButton
            ├─ _assetfileButton : LinkedAssetfileButton
```
## Form Hierarchy

note_edit.NoteFormController/NoteEditArea`

```NoteFormController
└─ _form : NoteEditArea
   └─ gui (from Ui_Form)
      ├─ combo_step : QComboBox
      ├─ combo_state : QComboBox (if present)
      ├─ f_subject_edit : QLineEdit
      ├─ f_content_edit : QTextEdit
      ├─ add_reply_textedit : QTextEdit
      ├─ button_status : QPushButton
      ├─ button_type : QPushButton
      ├─ button_step : QPushButton
      ├─ button_toolsMenu, button_toolsMenu2 : QToolButton
      ├─ button_type_info, button_type_sticky, button_type_todo : QPushButton
      ├─ button_screenGrab : QPushButton
      ├─ button_show_mail : QPushButton
      ├─ attachedFilesWidget : QWidget
      ├─ noteAttachmentsWidget : QWidget
   ├─ emailForm : EmailForm
   ├─ newNoteBox : NewNoteBox
   ├─ picture_boxes[] : ThumbnailButton
   ├─ _versionButton : LinkedVersionButton
   ├─ _assetfileButton : LinkedAssetfileButton
```

## MegaTable

TABLE OF NAMES, TYPE, FUNCTIONALITY, PARENT, AND BUILD METHOD

---------------------------------------------------------------------------------------
| Name                        | Type                        | Functionality                        | Parent              | Built By (Method)                 |
|-----------------------------|-----------------------------|--------------------------------------|---------------------|-----------------------------------|
| NoteWidget                  | _NoteWidget (custom)       | Main sidepanel widget                | parent container    | NoteWidget.__init__               |
| mainLayout                  | QVBoxLayout                 | Main vertical layout                 | NoteWidget          | NoteWidget.__init__               |
| splitter                    | ToggleOrientationSplitter   | Splits top (grid) and bottom (form)  | NoteWidget.mainLayout | NoteWidget.buildPanel            |
| headerWidget                | NotePanelHeader             | Displays header text                 | splitterTopLayout   | NoteWidget.buildPanel             |
| noteGrid                    | NoteGrid                    | Displays notes in a grid             | splitterTopLayout   | NoteWidget._build_grid            |
| show_closed_notes_checkBox  | ClosedNotesCheckBox         | Toggle closed notes visibility        | checkBoxesBelowGrid | NoteWidget.buildPanel             |
| show_shotnotes_checkBox     | QCheckBox (conditional)     | Toggle shot notes visibility         | checkBoxesBelowGrid | NoteWidget.buildPanel             |
| form                        | NoteFormController          | Note form controller                 | splitter (bottom)   | NoteWidget._build_editbox          |
| edit_area (form._form)      | NoteEditArea                | Main note editing form               | form                | NoteFormController.__init__       |
| newNoteBox                  | NewNoteBox                  | Interface for creating new notes     | edit_area           | NoteWidget.buildPanel (injected)  |
| emailForm                   | EmailForm                   | Email sending interface              | edit_area           | NoteEditArea.buildPanel           |
| picture_boxes[]             | ThumbnailButton             | Display attached images as thumbs    | edit_area           | NoteEditArea._addAttachmentButton |
| combo_step                  | QComboBox                   | Step selection combo                 | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| combo_state                 | QComboBox (if present)      | State selection combo                | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| f_subject_edit              | QLineEdit                   | Subject line editor                  | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| f_content_edit              | QTextEdit                   | Note content editor                  | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| add_reply_textedit          | QTextEdit                   | Adds replies to a note               | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_status               | QPushButton                 | Status menu button                   | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_type                 | QPushButton                 | Type menu button                     | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_step                 | QPushButton                 | Step menu button                     | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_toolsMenu            | QToolButton                 | Tools menu                           | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_toolsMenu2           | QToolButton                 | Secondary tools menu                 | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_type_info            | QPushButton                 | Sets note type to info               | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_type_sticky          | QPushButton                 | Sets note type to sticky             | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_type_todo            | QPushButton                 | Sets note type to todo               | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_screenGrab           | QPushButton                 | Screen capture button                | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| button_show_mail            | QPushButton                 | Show email form button               | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| attachedFilesWidget         | QWidget                     | Displays attached files              | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| noteAttachmentsWidget       | QWidget                     | Layout container for attachments     | edit_area           | NoteEditArea.buildPanel (UI_Form) |
| _versionButton              | LinkedVersionButton         | Shows linked version info            | edit_area           | NoteEditArea._addVersionButton    |
| _assetfileButton            | LinkedAssetfileButton       | Shows linked asset file info         | edit_area           | NoteEditArea._addAssetfileButton  |


## Widgets paths

TABLE OF WIDGETS WITH PROGRAMMATIC ACCESS PATH
(Starting from NoteSidepanel = NoteWidget)
--------------------------------------------------------------
| Widget                    | Access Path                                              |
|---------------------------|-----------------------------------------------------------|
| headerWidget              | sidepanel.headerWidget                                   |
| noteGrid                  | sidepanel.noteGrid                                       |
| show_closed_notes_checkBox| sidepanel.show_closed_notes_checkBox                     |
| show_shotnotes_checkBox   | sidepanel.show_shotnotes_checkBox                        |
| form                      | sidepanel.form                                           |
| edit_area                 | sidepanel.form._form (edit_area)                         |
| newNoteBox                | sidepanel.form._form.newNoteBox                          |
| emailForm                 | sidepanel.form._form.emailForm                           |
| picture_boxes[]           | sidepanel.form._form.picture_boxes[i]                    |
| combo_step                | sidepanel.form._form.gui.combo_step                      |
| combo_state               | sidepanel.form._form.gui.combo_state                     |
| f_subject_edit            | sidepanel.form._form.gui.f_subject_edit                  |
| f_content_edit            | sidepanel.form._form.gui.f_content_edit                  |
| add_reply_textedit        | sidepanel.form._form.gui.add_reply_textedit              |
| button_status             | sidepanel.form._form.gui.button_status                   |
| button_type               | sidepanel.form._form.gui.button_type                     |
| button_step               | sidepanel.form._form.gui.button_step                     |
| button_toolsMenu          | sidepanel.form._form.gui.button_toolsMenu                |
| button_toolsMenu2         | sidepanel.form._form.gui.button_toolsMenu2               |
| button_type_info          | sidepanel.form._form.gui.button_type_info                |
| button_type_sticky        | sidepanel.form._form.gui.button_type_sticky              |
| button_type_todo          | sidepanel.form._form.gui.button_type_todo                |
| button_screenGrab         | sidepanel.form._form.gui.button_screenGrab               |
| button_show_mail          | sidepanel.form._form.gui.button_show_mail                |
| attachedFilesWidget       | sidepanel.form._form.gui.attachedFilesWidget             |
| noteAttachmentsWidget     | sidepanel.form._form.gui.noteAttachmentsWidget           |
| _versionButton            | sidepanel.form._form._versionButton                     |
| _assetfileButton          | sidepanel.form._form._assetfileButton                   |

## note_edit

Outdated!
```
Form (QWidget)
└─ _verticalLayout_9 (QVBoxLayout)
   └─ _mainWidget (_NoteWidget)
      └─ _verticalLayout_8 (QVBoxLayout)
         └─ _scrollArea (_NoteScrollArea)
            └─ _scrollAreaWidgetContents (QWidget)
               └─ _verticalLayout_7 (QVBoxLayout)
                  ├─ _row1_typeRadioButtons (QScrollArea)
                  │  └─ _row1__scrollAreaWidgetContents (QWidget)
                  │     └─ _horizontalLayout_13 (QHBoxLayout)
                  │        ├─ xx_lineEdit_3 (QLabel)
                  │        ├─ spacerItem (QSpacerItem)
                  │        ├─ button_type_todo (_NoteRadioButton)
                  │        ├─ button_type_sticky (_NoteRadioButton)
                  │        └─ button_type_info (_NoteRadioButton)
                  ├─ _row2_saveCancel_createNote (QWidget)
                  │  └─ horizontalLayout_4 (QHBoxLayout)
                  │     └─ verticalLayout_8 (QVBoxLayout)
                  │        ├─ horizontalLayout_2 (QHBoxLayout)
                  │        │  ├─ spacerItem1 (QSpacerItem)
                  │        │  ├─ _label_step (QLabel)
                  │        │  └─ combo_step (NoteStepCombo)
                  │        └─ horizontalLayout_3 (QHBoxLayout)
                  │           ├─ spacerItem2 (QSpacerItem)
                  │           ├─ button_save_new_note (_NoteButton)
                  │           └─ button_cancel (_NoteButton)
                  ├─ _row3_authorDateStatus (QWidget)
                  │  └─ _horizontalLayout_2 (QHBoxLayout)
                  │     ├─ xx_lineEdit_1 (QLabel)
                  │     ├─ f_author (_NoteLabel)
                  │     ├─ spacerItem3 (QSpacerItem)
                  │     ├─ f_created_at (_NoteLabel)
                  │     ├─ spacerItem4 (QSpacerItem)
                  │     ├─ button_status (_NoteButton)
                  │     ├─ button_step (_NoteButton)
                  │     └─ stepStatusTypeButtonsWidget (StepStatusTypeButtons)
                  │        └─ horizontalLayout_5 (QHBoxLayout)
                  │           └─ button_type (_NoteButton)
                  ├─ _row3_saveCancel_newNote (_NoteWidget)
                  │  └─ _verticalLayout_4 (QVBoxLayout)
                  ├─ _row4_noteContent (DroppableFrame)
                  │  └─ verticalLayout_10 (QVBoxLayout)
                  │     └─ css_inheritance_driving_me_crazy (QWidget)
                  │        └─ verticalLayout_11 (QVBoxLayout)
                  │           └─ _row4_noteContent_vLayout (QVBoxLayout)
                  │              ├─ f_subject_edit (NoteSubjectLineEdit)
                  │              └─ f_content_edit (AutoSizeTextEdit)
                  ├─ _row5_saveCancel_editNote (_NoteWidget)
                  │  └─ _verticalLayout_11 (QVBoxLayout)
                  │     └─ _horizontalLayout_11 (QHBoxLayout)
                  │        ├─ xx_lineEdit_4 (QLabel)
                  │        ├─ spacerItem5 (QSpacerItem)
                  │        ├─ button_screenGrab_2 (_NoteButton)
                  │        ├─ button_save_edited_note (_NoteButton)
                  │        └─ button_cancel_edit_note (_NoteButton)
                  ├─ _row6_toolsEditClose (QWidget)
                  │  └─ _horizontalLayout_5 (QHBoxLayout)
                  │     ├─ xx_lineEdit_5 (QLabel)
                  │     ├─ spacerItem6 (QSpacerItem)
                  │     ├─ button_toolsMenu (_NoteButton)
                  │     ├─ button_screenGrab (_NoteButton)
                  │     ├─ button_show_mail (_NoteButton)
                  │     ├─ button_reply (_NoteButton)
                  │     ├─ button_close_note (_NoteButton)
                  │     └─ button_reopen_note (_NoteButton)
                  ├─ f_closed_by (QLabel)
                  ├─ attachedFilesWidget (AttachedFilesWidget)
                  ├─ _row6b_toolsEditClose (QWidget)
                  │  └─ _horizontalLayout_7 (QHBoxLayout)
                  │     ├─ xx_lineEdit_7 (QLabel)
                  │     ├─ spacerItem7 (QSpacerItem)
                  │     └─ button_toolsMenu2 (_NoteButton)
                  ├─ noteAttachmentsWidget (QWidget)
                  │  └─ _verticalLayout_2 (QVBoxLayout)
                  │     └─ noteAttachmentsWidget_placeholder (QLabel)
                  └─ replyAreaWidget (QWidget)
                     └─ horizontalLayout (QHBoxLayout)
                        ├─ spacerItem8 (QSpacerItem)
                        └─ verticalLayout (QVBoxLayout)
                           ├─ _row8_writeReply (_NoteWidget)
                           │  └─ _verticalLayout_6 (QVBoxLayout)
                           │     ├─ _frame_add_reply (_NoteWidget)
                           │     │  └─ _verticalLayout_5 (QVBoxLayout)
                           │     │     └─ add_reply_textedit (AutoSizeTextEdit)
                           │     └─ _replySaveCancel_buttonRow (QWidget)
                           │        └─ _horizontalLayout_6 (QHBoxLayout)
                           │           ├─ xx_lineEdit_6 (QLabel)
                           │           ├─ spacerItem9 (QSpacerItem)
                           │           ├─ button_reply_cancel (_NoteButton)
                           │           └─ button_reply_save (_NoteButton)
                           ├─ _row8_replyBoxes (QWidget)
                           │  └─ _verticalLayout (QVBoxLayout)
                           │     └─ _replyBoxes_placeholder (QLabel)
                           ├─ repliesTextBrowser (QTextBrowser)
                           └─ emptyReplyPlaceholder (QLabel)
```

### Explanation of the Hierarchical Structure:

- **Form (QWidget)**: The top-level widget that contains all other widgets.
  
  - **_verticalLayout_9 (QVBoxLayout)**: Main vertical layout applied to `Form`.
    
    - **_mainWidget (_NoteWidget)**: A custom widget serving as the primary container.
      
      - **_verticalLayout_8 (QVBoxLayout)**: Vertical layout within `_mainWidget`.
        
        - **_scrollArea (_NoteScrollArea)**: Custom scroll area widget.
          
          - **_scrollAreaWidgetContents (QWidget)**: The content widget inside the scroll area.
            
            - **_verticalLayout_7 (QVBoxLayout)**: Main vertical layout for the scroll area content.
              
              - **_row1_typeRadioButtons (QScrollArea)**: Scroll area for type radio buttons.
                
                - **_row1__scrollAreaWidgetContents (QWidget)**: Content of the radio buttons scroll area.
                  
                  - **_horizontalLayout_13 (QHBoxLayout)**: Horizontal layout containing radio buttons and labels.
                    
                    - **button_type_todo (_NoteRadioButton)**: Custom radio button for "To Do".
                    - **button_type_sticky (_NoteRadioButton)**: Custom radio button for "Sticky".
                    - **button_type_info (_NoteRadioButton)**: Custom radio button for "Info/Comment".
              
              - **_row2_saveCancel_createNote (QWidget)**: Widget containing Save and Cancel buttons for creating a note.
                
                - **horizontalLayout_4 (QHBoxLayout)**: Horizontal layout for Save and Cancel.
                  
                  - **verticalLayout_8 (QVBoxLayout)**: Vertical layout containing step selection and buttons.
                    
                    - **horizontalLayout_2 (QHBoxLayout)**: Layout for step selection.
                      
                      - **spacerItem1 (QSpacerItem)**: Spacer.
                      - **_label_step (QLabel)**: Label for "Step".
                      - **combo_step (NoteStepCombo)**: Combo box for selecting steps.
                    
                    - **horizontalLayout_3 (QHBoxLayout)**: Layout for Save and Cancel buttons.
                      
                      - **spacerItem2 (QSpacerItem)**: Spacer.
                      - **button_save_new_note (_NoteButton)**: Save button.
                      - **button_cancel (_NoteButton)**: Cancel button.
              
              - **_row3_authorDateStatus (QWidget)**: Widget displaying author, date, and status.
                
                - **_horizontalLayout_2 (QHBoxLayout)**: Horizontal layout for author and status information.
                  
                  - **xx_lineEdit_1 (QLabel)**: Label.
                  - **f_author (_NoteLabel)**: Label displaying the author's name.
                  - **spacerItem3 (QSpacerItem)**: Spacer.
                  - **f_created_at (_NoteLabel)**: Label displaying creation date.
                  - **spacerItem4 (QSpacerItem)**: Spacer.
                  - **button_status (_NoteButton)**: Button indicating status.
                  - **button_step (_NoteButton)**: Button for step actions.
                  - **stepStatusTypeButtonsWidget (StepStatusTypeButtons)**: Widget containing additional status buttons.
                    
                    - **horizontalLayout_5 (QHBoxLayout)**: Horizontal layout for status type buttons.
                      
                      - **button_type (_NoteButton)**: Button indicating type (e.g., info).
              
              - **_row3_saveCancel_newNote (_NoteWidget)**: Placeholder for additional Save/Cancel functionality.
                
                - **_verticalLayout_4 (QVBoxLayout)**: Vertical layout.
              
              - **_row4_noteContent (DroppableFrame)**: Frame for note content that accepts drops.
                
                - **verticalLayout_10 (QVBoxLayout)**: Vertical layout for note content.
                  
                  - **css_inheritance_driving_me_crazy (QWidget)**: Container widget with specific styling.
                    
                    - **verticalLayout_11 (QVBoxLayout)**: Vertical layout.
                      
                      - **_row4_noteContent_vLayout (QVBoxLayout)**: Vertical layout for subject and content.
                        
                        - **f_subject_edit (NoteSubjectLineEdit)**: Line edit for the note's subject.
                        - **f_content_edit (AutoSizeTextEdit)**: Text edit for the note's content.
              
              - **_row5_saveCancel_editNote (_NoteWidget)**: Widget containing Save and Cancel buttons for editing a note.
                
                - **_verticalLayout_11 (QVBoxLayout)**: Vertical layout.
                  
                  - **_horizontalLayout_11 (QHBoxLayout)**: Horizontal layout for edit buttons.
                    
                    - **xx_lineEdit_4 (QLabel)**: Label.
                    - **spacerItem5 (QSpacerItem)**: Spacer.
                    - **button_screenGrab_2 (_NoteButton)**: Screen grab button.
                    - **button_save_edited_note (_NoteButton)**: Save button.
                    - **button_cancel_edit_note (_NoteButton)**: Cancel button.
              
              - **_row6_toolsEditClose (QWidget)**: Widget containing tool and action buttons.
                
                - **_horizontalLayout_5 (QHBoxLayout)**: Horizontal layout for tool buttons.
                  
                  - **xx_lineEdit_5 (QLabel)**: Label.
                  - **spacerItem6 (QSpacerItem)**: Spacer.
                  - **button_toolsMenu (_NoteButton)**: Tools menu button.
                  - **button_screenGrab (_NoteButton)**: Screen grab button.
                  - **button_show_mail (_NoteButton)**: Show mail button.
                  - **button_reply (_NoteButton)**: Reply button.
                  - **button_close_note (_NoteButton)**: Close note button.
                  - **button_reopen_note (_NoteButton)**: Re-open note button.
              
              - **f_closed_by (QLabel)**: Label indicating who closed the note.
              
              - **attachedFilesWidget (AttachedFilesWidget)**: Widget for displaying attached files.
              
              - **_row6b_toolsEditClose (QWidget)**: Additional tools and close buttons.
                
                - **_horizontalLayout_7 (QHBoxLayout)**: Horizontal layout.
                  
                  - **xx_lineEdit_7 (QLabel)**: Label.
                  - **spacerItem7 (QSpacerItem)**: Spacer.
                  - **button_toolsMenu2 (_NoteButton)**: Additional tools menu button.
              
              - **noteAttachmentsWidget (QWidget)**: Widget for note attachments.
                
                - **_verticalLayout_2 (QVBoxLayout)**: Vertical layout.
                  
                  - **noteAttachmentsWidget_placeholder (QLabel)**: Placeholder label.
              
              - **replyAreaWidget (QWidget)**: Widget containing the reply area.
                
                - **horizontalLayout (QHBoxLayout)**: Horizontal layout for replies.
                  
                  - **spacerItem8 (QSpacerItem)**: Spacer.
                  - **verticalLayout (QVBoxLayout)**: Vertical layout for reply components.
                    
                    - **_row8_writeReply (_NoteWidget)**: Widget for writing a reply.
                      
                      - **_verticalLayout_6 (QVBoxLayout)**: Vertical layout.
                        
                        - **_frame_add_reply (_NoteWidget)**: Frame for adding a reply.
                          
                          - **_verticalLayout_5 (QVBoxLayout)**: Vertical layout.
                            
                            - **add_reply_textedit (AutoSizeTextEdit)**: Text edit for adding a reply.
                        
                        - **_replySaveCancel_buttonRow (QWidget)**: Widget containing Save and Cancel buttons for replies.
                          
                          - **_horizontalLayout_6 (QHBoxLayout)**: Horizontal layout.
                            
                            - **xx_lineEdit_6 (QLabel)**: Label.
                            - **spacerItem9 (QSpacerItem)**: Spacer.
                            - **button_reply_cancel (_NoteButton)**: Cancel reply button.
                            - **button_reply_save (_NoteButton)**: Save reply button.
                    
                    - **_row8_replyBoxes (QWidget)**: Widget containing reply boxes.
                      
                      - **_verticalLayout (QVBoxLayout)**: Vertical layout.
                        
                        - **_replyBoxes_placeholder (QLabel)**: Placeholder label for reply boxes.
                    
                    - **repliesTextBrowser (QTextBrowser)**: Text browser displaying replies.
                    
                    - **emptyReplyPlaceholder (QLabel)**: Placeholder label when there are no replies.


### Key Components and Their Relationships:

1. **Layouts (`QVBoxLayout`, `QHBoxLayout`)**: These manage the arrangement of child widgets either vertically or horizontally. Each layout nests within a parent widget or another layout, establishing the hierarchical structure.

2. **Custom Widgets (`_NoteWidget`, `_NoteButton`, `_NoteRadioButton`, etc.)**: These are specialized widgets presumably defined elsewhere in your codebase. They inherit from standard PyQt widgets and likely include custom styling or functionality.

3. **Spacer Items (`QSpacerItem`)**: Used within layouts to create flexible spacing between widgets, ensuring responsive and adaptive UI design.

4. **Specialized Functional Widgets**:
   - **`NoteStepCombo`**: A combo box for selecting steps.
   - **`StepStatusTypeButtons`**: Contains buttons related to step status types.
   - **`AttachedFilesWidget`**: Manages and displays file attachments.
   - **`DroppableFrame`**: A frame that likely accepts drag-and-drop actions.
   - **`AutoSizeTextEdit` & `NoteSubjectLineEdit`**: Text editing widgets with auto-sizing capabilities.

5. **Action Buttons**:
   - **Save/Cancel Buttons**: Present in various contexts (creating, editing, replying).
   - **Tool Buttons**: Include actions like screen grabbing, replying, closing, and reopening notes.

6. **Display Labels**:
   - **Author and Date Labels**: Show information about the note's creator and creation date.
   - **Status Indicators**: Display the current status of the note, such as whether it's closed and by whom.

7. **Reply Area**:
   - **Writing a Reply**: Includes text edit for composing a reply and buttons to save or cancel.
   - **Displaying Replies**: Uses a `QTextBrowser` to show existing replies and placeholders for additional content.

### Notes:

- **Styling**: Several widgets have inline styles applied using `setStyleSheet`, defining their appearance (e.g., background colors, borders).

- **Icons**: Buttons often have icons set via `QIcon`, enhancing the UI's visual cues.

- **Conditional Widgets**: Some widgets, like `show_shotnotes_checkBox` in your example, are conditional based on certain criteria. While not explicitly shown in the code, similar conditions might apply to widgets in this structure.

- **Z-Ordering**: The `raise_()` calls at the end of the `setupUi` method suggest that certain widgets are brought to the front, influencing their stacking order in the UI.

This hierarchical outline should help you visualize the structure and relationships of the widgets in your PyQt application, facilitating easier maintenance and further development.
