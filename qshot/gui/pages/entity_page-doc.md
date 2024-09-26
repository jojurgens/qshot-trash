# EntityPage:

## Life Cycle

### 1. **Instantiation, configuration, building gui**

- The page is connected to `App`.
- The main widget (`self.widget`) is created as part of the page setup.
- Various configuration parameters are applied by `_setPageConfig()`,  
  by combining global settings, overrides, and page-specific parameters.
- `buildPage()` initiates creating  child components like grids, toolbars, sub-tabs, sidebars, and detail panels.
- `_init_slots_after_build()` connects signals for grid events like selection changes, data loading, and double-clicks.

### 2. **Data loading**

Once built, the page handles events like mouse clicks, keyboard inputs, etc - as long as it is visible.

When a user changes a filter in either the sidebar or the toolbar, the grid data is reloaded with the updated filtering criteria. 

Filter change signals are typically picked up by `_on_sidebar_filters_changed()`, which either 
- Dlears the page/grid if not filters are active (or loads the default data)
- Calls `LoadManager.gigaLoad()` to initiate the data reload.

Once the data loading process is complete, the method `finishedLoadingGrid()` is called to handle UI updates after the new data is loaded. This  reloads panels and subtabs by calling `loadSubtabs()` to reflect the filtered results in the side or detail panels.


## Grouped Functionality

#### **Initialization & Configuration**

- `__init__(self, ...)`:
  - Sets up the main widget
  - Applies initial configurations
  - Registers the page within the app.
  -  Handles deprecated arguments and defaults for various 
    layout and UI components.
  - Initializes the `LoadManager` class responsible for handling page data loading.
- `_setPageConfig()`:
  Sets up page-specific configurations, including grid configurations and overrides, combining global settings, grid configuration, and overrides.

#### **Widget Setup**
The class sets up the main widget for each page and manages various GUI components:
- `self.widget`: Main widget associated with the page.
- `self._mainWindow`: Main application window.
- `self._internal`: Dictionary to track build status and loading state.

#### **Page Building**
- `buildPage()`: Kicks off the page building process, including loading a GUI class, setting up grids, sidebars, and sub-tabs.
- `restoreSettings()`: Restores UI settings such as tab indexes.

#### **Grid and View Management**
Grid setup and management, including data loading and user interaction:
- `pageGrid`: Handles the page's grid data and view.
- `reload()`: Reloads grid data based on filters or other triggers. 
- `finishedLoadingGrid()`: Triggered when the grid finishes loading.
   Responsible for refreshing details, toolbars, and sub-tabs.
- `gridSaved()`: Handles events related to grid data saving.

#### **Selection & Filtering**
Selection and filter management for entities in the grid:
- `selectedEntities()`: Returns the currently selected entities in the grid.
- `hasFilters()`: Determines if the page or sidebar has active filters.
- `_on_sidebar_filters_changed()`: Reacts to filter changes, triggering a data reload or clearing the page.

#### **Signal Handling**
Connecting signals for various events in the grid, toolbar, and sub-tabs:
- `afterGridSelectionChangedSlot()`: Handles selection change events and updates sub-tabs or details panels. 

#### **Commands and Actions**
- `_command_delegator()`: Delegates specific commands to the correct function.
- `appCommand()`: Executes a command at the application level.
- `runCommand()`: General method to run actions based on user input.

#### **Panels and Tabs**
- `rightPane`: Handles the right sidebar panel, often used for displaying notes or information panels.
- `notePanel()`: Manages the note panel, providing quick access to entity-related notes.
- `sub_tabs`: Handles sub-tabs within the page.

#### **Error Handling and Debugging**
- `_debug_info()` and `_debug_pageinfo()`: Methods to provide detailed debug information about the page, useful for diagnosing issues.

-------------------------------------------------------------------------



## Commands

### General Commands:
1. **`reloadPage`**: Reloads the grid data.
2. **`open_dir`**: Opens a directory.
3. **`open_dir_signalBanana`**: Similar to `open_dir`, likely for a specific context.
4. **`open_dir_2018`**: Opens a directory for entities selected in 2018 context.
5. **`pageOpenDir2021`**: Opens a directory with refactored logic (2021 version).
6. **`reload_subtab`**: Reloads a specific subtab.
7. **`play`**: Initiates playback.
8. **`copyUrl`**: Copies an RV link to the clipboard.
9. **`save_multiple`**: Handles saving of multiple entities.
10. **`gridSave2018`**: Handles grid save operation.
11. **`addImage`**: Adds an image, supports multiple operations like screenshots, gallery grabs, etc.
12. **`push_priority_to_tasks`**: Pushes priority to tasks.
13. **`push_priority_to_shots`**: Pushes priority to shots.
14. **`create_xsheet`**: Creates an xsheet.
15. **`take_created`**: Handles a take created event.
16. **`CUSTOM_COLUMN_ADD`**: Adds a custom column to the grid.
17. **`CUSTOM_COLUMNS_EDIT`**: Edits existing custom columns.
18. **`EXPORT_CSV`**: Exports grid data to CSV.
19. **`EXPORT_MOV`**: Exports data to a MOV file.
20. **`EXPORT_EDITORIAL_MOV`**: Exports editorial MOVs for selected entities.
21. **`showAddEntitiesWindow`**: Shows a window to add new entities.
22. **`showBurndown`**: Displays a burndown chart.

### Subcommands for specific contexts:
1. **`thumbnail_screengrab`**: Creates a thumbnail from a screenshot.
2. **`gallery_screengrab`**: Grabs an image for the gallery.
3. **`pasteImage`**: Pastes an image into the system.
4. **`push_priority_to_tasks`**: Updates task priority based on grid selection.
5. **`push_priority_to_shots`**: Updates shot priority.

### Application Commands:
1. **`showCreateShot`**: Displays a window to create a shot.
2. **`show_logwindow`**: Shows the log window.
3. **`show_qtake1`**: Shows QTake window 1.
4. **`show_qtake2`**: Shows QTake window 2.

### Exporting and File Handling:
1. **`export_entitylist_webpage`**: Exports the entity list to a webpage.
2. **`export_entity_gallery_webpage`**: Exports an entity gallery to a webpage.
3. **`export_excel_2019`**: Exports data to an Excel format.
4. **`export_edl`**: Exports an EDL (edit decision list).
5. **`SUBMIT_CACHE`**: Submits a cache.
6. **`export_single_mov`**: Exports a single MOV file.
7. **`showAppMessage`**: Displays a message in the app.

### Other:
1. **`changed_value`**: API action for changing a value.
2. **`QShot Editorial Movs`**: Submits deadline jobs for editorial MOVs.

This list categorizes commands based on the functionality they provide and their intended usage in the code.