# Gui: Sidebar


This documentation provides an extensive, detailed explanation of the modules and classes related to the `SideBar` GUI component in the application. It focuses on the initialization, configuration, GUI building, preferences loading and saving, interaction with the parent GUI, construction of search filters, and the data flow within the sidebar component.

The main classes involved are:

- [`SideBarGui`](#sidebargui): Responsible for building and managing the sidebar GUI components.
- [`SideBar`](#sidebar): The main class that initializes the sidebar, manages configurations, and handles interactions.
- [`CustomSearchWidget`](#customsearchwidget): A widget for handling custom search functionality within the sidebar.
- [`Box_ShotData`](#box_shotdata): An example implementation of a filter box within the sidebar, demonstrating how filters are constructed and applied.

We will describe the lifetime of a sidebar, from initialization to interaction with the parent GUI, and detail how GUI values are collected and combined into filters.

---

## Classes and Their Responsibilities

### `SideBarGui`

The `SideBarGui` class is responsible for building the GUI components of the sidebar. It inherits from `_SideBarGui_base` (not defined in the provided code) and manages the layout, accordion widgets, filter boxes, and custom search widget.

**Main Methods:**

- `buildSidebar()`: Constructs the main layout of the sidebar, including the accordion widget and custom search widget.
- `_addItems2018()`: Adds filter boxes to the accordion widget based on the configurations.
- `_buildBox2018(...)`: Builds individual filter boxes and adds them to the accordion.
- `clearGuiFilters(blockSignals=False)`: Clears all filters in the GUI and resets the sidebar state.
- `refreshClearButtons()`: Updates the visibility of the clear buttons based on active filters.
- `_setBoxHeightsFromContent(caller=None)`: Adjusts the height of filter boxes based on their content.
- `_expandBoxesWithFilters()`: Expands accordion sections that have active filters.

**Responsibilities:**

- Manage the GUI layout of the sidebar.
- Build and configure filter boxes within the accordion widget.
- Handle user interactions within the sidebar (e.g., clearing filters).
- Update the sidebar's visual state based on active filters.

### `SideBar`

The `SideBar` class initializes the sidebar, manages configurations, loads and saves preferences, and handles interactions with the parent GUI. It creates an instance of `SideBarGui` and connects signals for filter changes.

**Main Methods:**

- `__init__(...)`: Initializes the sidebar, sets up configurations, and builds the GUI.
- `buildSidebar(parent, objectName2018)`: Creates an instance of `SideBarGui` and sets up signals.
- `get_standard_filters()`: Collects standard filters from the GUI components.
- `getSidebarFilters()`: Constructs the full set of filters based on GUI inputs.
- `hasFilters()`: Checks if any filters are active.
- `hasDefaultFilters()`: Checks if only default filters are active (needs implementation in child classes).
- `_setCustomSearch(state)`: Handles changes in the custom search widget.
- `applySidebarSettings()`: Applies saved preferences to the sidebar and its components.
- `setBoxDefaults(bx18)`: Sets default configurations for filter boxes.
- `appPrefs_sidebarGetState(saveBoxes=None, )`: Gathers the current state of the sidebar for saving preferences.
- `_emit_filters_changed(*x)`: Emits a signal when filters have changed.
- `_setupBoxSignals()`: Connects signals from filter boxes to the sidebar.

**Responsibilities:**

- Initialize the sidebar with configurations and preferences.
- Build the sidebar GUI using `SideBarGui`.
- Manage preferences loading and saving.
- Handle interactions between the sidebar and the parent GUI.
- Construct and provide filters based on user inputs.

### `CustomSearchWidget`

The `CustomSearchWidget` class provides a widget for Provide a GUI component for entering custom search queries. It includes a checkbox and a line edit for inputting custom search criteria.

**Main Methods:**

- `setActive(state, text, label='Custom Filter', blockSignals=False)`: Activates the custom search with specified parameters.
- `isChecked()`: Checks if the custom search is active.
- `clearCustomSearch(blockSignals=False)`: Clears the custom search and resets the widget.
- `text()`: Retrieves the current text from the custom search input.

**Responsibilities:**

- Provide a GUI component for entering custom search queries.
- Manage the state of custom search activation.
- Communicate custom search changes to the sidebar.

### `Box_ShotData`

An example implementation of a filter box within the sidebar, inheriting from `sidebar_box2.ComboFilterBox`. It demonstrates how filters are constructed and applied based on GUI inputs.

**Main Methods:**

- `buildBox()`: Builds the GUI components for the filter box.
- `_getFilterRowConfigs()`: Defines the configurations for filter rows within the box.
- `_buildTextSearchWidget()`: Builds a text search widget within the box (if enabled).
- `_buildTagsRow()`: Builds the tags filter row.
- `getGuiValues()`: Retrieves the values from GUI components for constructing filters.
- `clearSelection(blockSignals=False)`: Clears selections in the filter box.
- `getCondition(caller='?')`: Constructs the filter conditions based on GUI inputs.
- `_getClearableComboFilters_doTheGetting()`: Helper method to gather filter values from combo boxes.
- `_getClearableComboFilters()`: Constructs asset-related filter conditions.
- `_getClearableComboFilters_tags(widget)`: Constructs tag-related filter conditions.

**Responsibilities:**

- Provide specific filter options for shot data.
- Build GUI components for selecting assets, tags, and performing text searches.
- Collect user-selected filter values and construct conditions.
- Integrate with the overall sidebar to contribute to the combined filter set.

---

## Lifetime of a Sidebar

### Initialization and Configuration

A `SideBar` object is created, typically within the parent GUI (e.g., an `EntityPage_Gui` instance).

 - If `app` is provided, the sidebar loads preferences specific to its object name from `app.preferences2018`.

   ```python
   self.sidebar = SideBar(
       parent=self,
       app=app_instance,
       objectName2018='SideBarDemo',
       config_page=config_page,
       SEARCH_FIELD_UGLY_HACK=ClearableLineEdit(self),
       secretArgument=92232372309
   )
   ```


### Building the GUI

1. **GUI Creation**:

   - The `SideBar` calls `buildSidebar()`, which creates an instance of `SideBarGui`.

   - `SideBarGui` sets up the main layout, scroll policies, and creates an accordion widget.
   - It calls `_addItems2018()` to add filter boxes to the accordion.

2. **Adding Filter Boxes**:

   - `_addItems2018()` retrieves box configurations and determines the order in which boxes should appear, possibly adjusting based on saved preferences.
   - For each box code, it calls `_buildBox2018()` to create the filter box.

   ```python
   def _addItems2018(self):
       # ... retrieve box configurations ...
       for code in boxOrder:
           if code in boxes:
               boxConfig = boxes[code]
               boxConfig.setdefault('boxCode', code)
               boxConfig.setdefault('boxTitle', code.capitalize())
               self._buildBox2018(**boxConfig)
   ```

3. **Building Filter Boxes**:

   - `_buildBox2018()` constructs individual filter boxes based on their class and configurations.
   - It passes preferences specific to each box when creating them.
   - Each box is added to the accordion widget.

   ```python
   def _buildBox2018(self, boxCode, boxClass, boxTitle, boxHeight=None, boxCollapse=False, **kwargs):
       boxPrefs = self.sideBarGuiSavedPrefs.get('boxes', {}).get(boxCode, {})
       # ... construct box instance ...
       acc = self.accordion_widget.addItem(boxCode, boxTitle, box, boxCollapse, **kwargs)
       self.boxes[boxCode] = box
       self.accordions[boxCode] = acc
   ```

4. **Adding Other Search Widget**:

   - After adding filter boxes, `SideBarGui` creates a `CustomSearchWidget` and adds it to the main layout.
   - If enabled, a "Clear Filters" button is added to the layout.

5. **Applying Preferences**:

   - After building the GUI, the `SideBar` calls `applySidebarSettings()`.
   - This method applies saved preferences to the sidebar components, such as text search content, box collapse states, and expands boxes with active filters.

   ```python
   def applySidebarSettings(self):
       if self.sideBarPrefs.get('text_search'):
           self.SEARCH_FIELD_UGLY_HACK.setText(self.sideBarPrefs['text_search'], blockSignals=True)
       # ... apply box collapse states ...
       self.gui._expandBoxesWithFilters()
   ```

6. **Connecting Signals**:

   - The `SideBar` sets up signals by calling `_setupBoxSignals()`.
   - It connects signals from the filter boxes and custom search widget to methods that handle filter changes.

   ```python
   def _setupBoxSignals(self):
       for code, box in self.gui.boxes.items():
           box.signal_box_changed_2015.connect(lambda *x: self._emit_filters_changed(*x))
       self.SEARCH_FIELD_UGLY_HACK.funkyTextEditDone.connect(lambda x: self._onSidebarTextSearch())
   ```

### Interaction with Parent GUI

1. **Filter Changes**:

    - When a filter is changed in the sidebar (e.g., a selection in a filter box is made), the connected signals trigger methods in the `SideBar`.
    - `_emit_filters_changed()` is called, which emits the `sidebar_filters_changed` signal.

    ```python
    def _emit_filters_changed(self, *x):
        self.sidebar_filters_changed.emit()
        self.gui.refreshClearButtons()
    ```

2. **Parent GUI Update**:

    - The parent GUI listens to the `sidebar_filters_changed` signal.
    - Upon receiving the signal, the parent GUI can call `getSidebarFilters()` to retrieve the current filters and refresh the displayed data accordingly.

    ```python
    self.sidebar.sidebar_filters_changed.connect(self.onChanged_filters)
    ```

---

## Data Flow of Filters

### Collecting GUI Values

- Each filter box provides a method `getGuiValues()` that collects the current values from its GUI components.
- For example, `Box_ShotData.getGuiValues()` gathers values from text search inputs, tag selections, and other filter widgets.

  ```python
  def getGuiValues(self):
      values = super(Box_ShotData, self).getGuiValues()
      # ... collect values from text search and tags ...
      return values
  ```

### Constructing Filter Conditions

- The `getCondition()` method in each filter box constructs filter conditions based on the collected GUI values.
- Conditions are structured as dicts with operators and values that can be used in queries.
- Special handling is implemented for different types of filters, such as assets, tags, and text searches.

  ```python
  def getCondition(self, caller='?'):
      entries = []
      # ... construct conditions based on GUI values ...
      if entries:
          filters = {
              'operator': 'all',
              'conditions': entries
          }
      else:
          filters = {}
      return filters
  ```

### Combining Filters

- The `SideBar.getSidebarFilters()` method gathers conditions from all filter boxes.
- It constructs a combined filter dict that includes all active conditions.
- If a custom search is active, it overrides other filters with the custom conditions.

  ```python
  def getSidebarFilters(self):
      if self.gui.customSearch.isChecked():
          # ... construct custom search filter ...
      else:
          filters = {'conditions': {'conditions': []}}
          # ... gather conditions from filter boxes ...
      return filters
  ```

### Triggering Data Reloads

- When filters change, the sidebar emits the `sidebar_filters_changed` signal.
- The parent GUI listens for this signal and retrieves the updated filters.
- The parent GUI then performs data queries or updates its display based on the new filters.

  ```python
  def onChanged_filters(self, *x):
      filters = self.sidebar.getSidebarFilters('DemoWindow.onChanged_filters')
      # ... update data based on filters ...
  ```

---

## Preferences Loading and Saving

### Loading Preferences

- Upon initialization, the `SideBar` loads preferences from `app.preferences2018`, specific to its object name.
- Preferences include settings such as box order, collapse states, and saved filter values.

  ```python
  if self.app18:
      self.sideBarPrefs = self.app18.preferences2018.get(objectName2018, {})
  else:
      self.sideBarPrefs = {}
  ```

### Applying Preferences

- The `applySidebarSettings()` method applies loaded preferences to the sidebar components.
- This includes setting text in the search field, applying box collapse states, and restoring previous filter selections.

  ```python
  def applySidebarSettings(self):
      if self.sideBarPrefs.get('text_search'):
          self.SEARCH_FIELD_UGLY_HACK.setText(self.sideBarPrefs['text_search'], blockSignals=True)
      # ... apply box collapse states ...
  ```

### Saving Preferences

- The `appPrefs_sidebarGetState(saveBoxes=None, )` method collects the current state of the sidebar.
- It gathers box order, collapse states, text search content, and individual box settings.
- The collected state is saved back to `self.sideBarPrefs` and can be persisted by the application.

  ```python
  def appPrefs_sidebarGetState(self, saveBoxes=None, ):
      # ... collect state ...
      self.sideBarPrefs.clear()
      self.sideBarPrefs.update(save)
      return save
  ```

---

## How GUIs are Defined and Built

### Filter Box Configurations

- Filter boxes are defined using configurations that specify their code, label, operator options, and values.
- For example, in `Box_ShotData`, the `_getFilterRowConfigs()` method defines configurations for asset filters based on the project data.

  ```python
  def _getFilterRowConfigs(self):
      filterRowConfigs = []
      # ... define filter configurations based on assets ...
      self._applyRowDefaults(filterRowConfigs)
      return filterRowConfigs
  ```

### Building Filter Boxes

- The `SideBarGui._buildBox2018()` method builds each filter box based on its class and configuration.
- It passes any relevant preferences to the filter box during construction.

  ```python
  def _buildBox2018(self, boxCode, boxClass, boxTitle, boxHeight=None, boxCollapse=False, **kwargs):
      boxPrefs = self.sideBarGuiSavedPrefs.get('boxes', {}).get(boxCode, {})
      box = boxClass(
          parent=self,
          boxObjectName=self.objectName() + '/bx/' + boxCode,
          config_page=self.config_page,
          appPrefsPassToBox=boxPrefs,
          **kwargs
      )
      # ... add box to accordion ...
  ```

### Layout and Widgets

- The `SideBarGui.buildSidebar()` method sets up the main layout, including margins and spacing.
- It adds the accordion widget, filter boxes, custom search widget, and clear filters button to the layout.

  ```python
  def buildSidebar(self):
      self.mainLayout = QtGui.QVBoxLayout(self)
      # ... setup layout ...
      acc = self.accordion_widget = accordion.AccordionWidget(self)
      # ... add accordion and custom search widget ...
  ```

---

## How the Sidebar Triggers Loads in Its Parent GUI

- When a filter changes, the sidebar emits the `sidebar_filters_changed` signal via `_emit_filters_changed()`.
- The parent GUI listens to this signal and calls `getSidebarFilters()` to retrieve the current filters.
- The parent GUI then uses these filters to query data and update the display.

  ```python
  def _emit_filters_changed(self, *x):
      self.sidebar_filters_changed.emit()
  ```

---

## How Search Filters are Constructed

### Collecting Values

- GUI values are collected from filter boxes using methods like `getGuiValues()` and `getCondition()`.
- Values include selected options, text inputs, and other user interactions.

  ```python
  def getGuiValues(self):
      values = super(Box_ShotData, self).getGuiValues()
      # ... collect additional values ...
      return values
  ```

### Building Conditions

- Conditions are built as dicts that represent query criteria.
- Operators such as `'is'`, `'contains'`, `'is_not'`, etc., are used to define how the values should be matched.

  ```python
  def getCondition(self, caller='?'):
      entries = []
      # ... build conditions based on GUI values ...
      if entries:
          filters = {
              'operator': 'all',
              'conditions': entries
          }
      else:
          filters = {}
      return filters
  ```

### Combining Conditions

- Conditions from all filter boxes are combined into a single filter structure.
- The `SideBar.getSidebarFilters()` method handles the combination, ensuring that all active filters are included.

  ```python
  def getSidebarFilters(self):
      filters = {'conditions': {'conditions': []}}
      # ... gather conditions from boxes ...
      return filters
  ```

---

## Example Implementation: `Box_ShotData`

The `Box_ShotData` class is an example of how to implement a filter box within the sidebar.

### Purpose

- Provide specific filtering options for shot data, including assets, tags, and text search.
- Demonstrate how to collect GUI values and construct filter conditions.

### Key Methods

- `__init__()`: Initializes the box with project-specific data.
- `buildBox()`: Builds the GUI components, including tags and text search widgets.
- `_getFilterRowConfigs()`: Defines filter rows based on assets from the project.
- `getGuiValues()`: Retrieves current values from GUI components.
- `getCondition()`: Constructs filter conditions based on GUI values.

### How Filters are Constructed

- Asset Filters: Collect selected assets and construct conditions to include or exclude them.
- Tag Filters: Collect selected tags and construct conditions accordingly.
- Text Search: Collect text input and construct conditions based on the selected search column.

### Example Code Snippet

```python
def getCondition(self, caller='?'):
    entries = []
    asset_condition, other_filters = self._getClearableComboFilters(caller)
    if asset_condition:
        entries.append(asset_condition)
    if other_filters:
        entries.extend(other_filters)

    if hasattr(self, 'textSearch'):
        searchText = self.textSearch.text()
        if searchText:
            name = qth.getValue(self.textSearchColumns)
            code = [x for n, x in self._textSearchColumnNames if n == name][0]
            entries.append([code, 'contains', searchText])

    if entries:
        filters = {
            'operator': 'all',
            'conditions': entries
        }
    else:
        filters = {}
    return filters
```

---

## Conclusion

The `SideBar` module provides a flexible and extensible way to build filterable sidebars in a GUI application. By defining filter boxes and their configurations, connecting signals, and handling preferences, it allows users to interactively filter data displayed in the parent GUI. The data flow from GUI inputs to constructed filters and the interaction with the parent GUI ensures that the application remains responsive to user inputs.

---

This documentation covers the lifecycle of the sidebar, how configurations are set up, how GUIs are built, preferences are loaded and saved, how the sidebar triggers updates in the parent GUI, and how filters are constructed from GUI inputs. Classes and their main methods are listed, with their responsibilities clearly defined.
