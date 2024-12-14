### `Box2` 
Base class for Filter Boxes used in sidebars. It includes mechanisms
for managing its widgets, emitting signals, and applying preferences. 

When the filters in the current box are changed by the user, it emits
`signal_box_changed_2015` and/or `signal_boxChanged_2018`. There will
probably be another implementation of this during 2025!
    
| Method Name                | Description                                                        |
|----------------------------|--------------------------------------------------------------------|
| `buildBox`                 | Set up the main layout for the box.                               |
| `getCondition`             | Retrieve the current filtering condition.                        |
| `hasFilters`               | Check if the box has active filters.                             |
| `onChanged`                | Emit a signal indicating the box state has changed.              |
| `clearSelection`           | Clear all widget selections and optionally suppress signals.     |
| `getBoxSettings`           | Retrieve and optionally update the current box settings.         |
| `_getSettingsData`         | Gather GUI-related values for saving settings.                   |



### `ComboFilterBox` 
Extends `Box2` to build rows of combos for filtering. 

Each row holds a label, a combo and buttons for choosing filter operator and optionally clearing the combo selection. 

| Aspect                         | Difference from Parent Class (`Box2`                                   |
|--------------------------------|------------------------------------------------------------------------|
| `filterRowConfigs`*            | Custom method to lazily initialize filter row configurations.         |
| `_applyRowDefaults`*           | Applies default settings to filter rows, tailored for combo widgets.  |
| `buildBox`                     | Customizes the box-building process to include filter rows.           |
| `getWidget`*                   | Retrieve specific widgets by their identifier.       |
| `getGuiValues`                 | Gathers filter values from GUI for saving or restoring settings.      |
| `getCondition`                 | Overrides to include extended filtering logic with custom behavior.   |
| `_buildComboWidget`            | Custom custom combo widgets with additional properties.               |
| `_buildComboBox`               | Adds a method to construct standard combo boxes for specific uses.    |
| `appPrefs_boxApplyState`       | Implements applying preferences with specific handling for widgets.   |

_(custom methods marked by *)_

`ListFilterBox` extends `Box2` and uses a `QListWidget` to present a filterable set of values. It allows multiple selections and returns conditions based on chosen items. It is simpler than `ComboFilterBox` and suited for flat lists. `TagFilterBox` extends `ListFilterBox` for tag-specific filtering with icons and styling. Both rely on a basic list widget and direct user selection of items.

`XTreeFilterBox2` supersedes `ListFilterBox` by using a more advanced `XTreeFilterWidget2`. It is more flexible, can group items into hierarchical categories, and supports dynamic data fetching. It preserves the general idea of filtering by selected items but with more robust data handling and grouping logic. Unlike `ListFilterBox`, it can handle structured data and is easily customized. `ProjectBox`, `UserBox`, and `TaskgGroupBox` specialize `XTreeFilterBox2` for domain-specific use-cases, each providing its own data loading logic and conditions.

Incompatibilities exist where `ListFilterBox` relies on simple `QListWidget` approaches, expecting static lists and minimal grouping. `XTreeFilterBox2` assumes more complex data, grouping, and dynamic loading. The shift introduces new data handling patterns and a more complex selection model.

A possible merged `ListFilter` class should unify both approaches. It would provide a consistent API for loading data (flat or hierarchical), handling operators, saving state, and building conditions. It could toggle between a simple or hierarchical UI. This reduces redundancy and supports future extension with minimal rewriting.

  
| Class                | Base       | Purpose                                                      | Key Features                                                    |
|----------------------|------------|--------------------------------------------------------------|-----------------------------------------------------------------|
| Box2                 | q.QFrame   | Base box container with basic signals, layout, prefs loading | Provides a layout, logging, and signals for derived filter boxes|
| _WidgetRow           | q.QFrame   | Internal helper for labeled widget rows                      | Simplifies creation of label-input pairs                        |
| ComboFilterBox       | Box2       | Filter box using combos for selection and operator toggling   | Builds configurable combo rows, applies operators to selections |
| ListFilterBox        | Box2       | Filter box presenting a selectable list of items             | Simple, flat list filtering, saves/restores selections          |
| _ListFilterWidget    | QListWidget| Internal widget for `ListFilterBox` item display and selection| Basic list, extended selection, responds to user choices        |
| TagFilterBox         | ListFilterBox | Specialized tag filtering with icons and style          | Tag-specific display and condition building                     |
| _TagListFilterWidget | QListWidget| Internal widget for `TagFilterBox` with colored styling      | Styled item rendering                                           |
| XTreeFilterBox2      | Box2       | Newer hierarchical filter box using `XTreeFilterWidget2`     | Grouping, dynamic data loading, improved flexibility            |
| XTreeFilterWidget2   | XTreeWidget2 | Internal widget for `XTreeFilterBox2` supporting hierarchy | Hierarchical display, filtering by groups or categories         |
| ProjectBox, UserBox, TaskgGroupBox | XTreeFilterBox2 | Domain-specific filter boxes       | Specialized data loading and conditions for projects, users, tasks |
