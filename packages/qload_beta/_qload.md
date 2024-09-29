# Qload

The part about loading file lists has been edited and condensed. The rest is just the usual ChatGPT drivel


## Loading File Lists

### `load_filelist_2023()`

Assembles a list of `AssetVariant`s (with additional data for gui display) based on entities and filtering criteria.

- First, `get_default_paths_2023()` retrieves expected file paths for the provided entities and their respective steps as a list of `AssetVariant` objects. These paths are generated automatically based on the path template
- But then `get_default_paths_2023()` ALSO looks on disk for any additional variants
- And THEN it checks all paths on disk and retirievs stats for those files that do exist.
- Quite an amazing mess of tangled spaghetti

The result is returned to `load_filelist_2023()` and merged with registered `ProjectFiles` - meaning variants that have been saved to the database. As a lot of files aren't registered a lot of the time, we'll end up using a combination of default paths and registered ones.

NOTE: The part above about `ProjectFiles` is a lie. That functionality must have fallen off the wagon at some point during some refactor. It's kind'a useles as it is now anyway, since not all files are registered to db

We then apply filtering rules to the file list, and add additional metadata to each AssetVariant object for gui display.

### `get_default_paths_2023`

Generates default expected file paths for given entities and steps using the 2023 template.

For each entity and step, it:

 *  Calls `_get_usd__oh_i_dont_know()` to determine the
     - **tpl_args** - For example `{'asset': 'chicken', 'projectdir': 'N:/fullgass/feature', 'step': model, 'template': 2023.0, 'type': 'char'}`
     - **rootdir** - *N:/fullgass/feature/asset/char/chicken*
     - **usdfile** - *N:/fullgass/feature/asset/char/chicken/chicken.usda*
     - **stepdir** - *N:/fullgass/feature/asset/char/chicken/model*
*  Calls `_search_for_variants_on_disk()`, which searches for existing variants by looking into the step directory.
     - If the step directory exists, it lists subdirectories (variants).
     - If a variant's workfile exists, it adds that variant to the list.
 *  For each variant, constructs the development (*dev*) and published (*pub*)
    file paths using the template system.
* Populates an `AssetVariant` object with file data.
* Retrives stats for each file (if they exist) using `api.publish.get_fucking_filedata()`
* Returns a list of `AssetVariant` or `AssetMissingVariant` representing the shit that will show in the gui


### `_get_usd__oh_i_dont_know()`
Retrieves the root folder, USD file, and step folder for an asset and step.

For example, with arguments

```python
  entity = {
    'code': 'chicken', 'type': 'Char',
    'project': {'path_root': 'N:/fullgass/feature', 'path_template': 2023.0}
  }
  step = 'model'
```

`qtemplates.get()` is called with these arguments: ::
```python
  qtemplates.get(
      key = 'assetdir',
      type = 'char',
      step = 'model',
      asset = 'chicken',
      projectdir = 'N:/fullgass/feature',
      template = 2023.0
)
```
Which gives us the the path to the asset root folder - *'N:/fullgass/feature/asset/char/chicken'*

We then construct the usd and step folder paths based on this and return...

- **tpl_args** - `{'asset': 'chicken', 'projectdir': 'N:/fullgass/feature', 'step': model, 'template': 2023.0, 'type': 'char'}`
- **rootdir** - `Qpath('N:/fullgass/feature/asset/char/chicken')`
- **usdfile** - `Qpath('N:/fullgass/feature/asset/char/chicken/chicken.usda')`
- **stepdir** - `Qpath('N:/fullgass/feature/asset/char/chicken/model')`



### `AssetVariant`

Represents a variant of an asset/step. All asset steps have a default variant, but then there may be other versions of the same asset - for example *'wet_hair', 'missing_left_leg', 'dressed_up_as_a_donkey'*, etc holding attributes for:

- **File Paths & States:** `code`, `name`, `rootdir`, `full_path`, `dev`, `pub`.
- **Entity Info:** `entity`, `entity_type`, `context_data`.
- **Flags & Types:** `file_loaded_state`, `is_public`, `is_master`, `placeholder`.
- **Utility Data:** `asset_type`, `assetname`, sizes, ages for dev and pub states.




### `AssetVariant` (longer ChatGPT drivel)


  `AssetVariant` represents a variant of an asset file, holding attributes for:

  - **File Paths & States:** `code`, `name`, `rootdir`, `full_path`, `dev`, `pub`.
  - **Entity Info:** `entity`, `entity_type`, `context_data`.
  - **Flags & Types:** `file_loaded_state`, `is_public`, `is_master`, `placeholder`.
  - **Utility Data:** `asset_type`, `assetname`, sizes, ages for dev and pub states.

  It encapsulates all details needed to manage, load, and display an asset   variant in a pipeline.

  `AssetVariant` is designed to be flexible and hold all necessary data about an asset file variant to support operations like filtering, path generation, loading, and rendering in a project pipeline.


  `AssetVariant` is a data structure representing a variant of an asset   file. It contains attributes describing both development (`dev`) and   published (`pub`) states of the asset, file paths, entity metadata, and   context data for use in a project pipeline. This class encapsulates   detailed information about each asset file variant, such as:

  - **Attributes for File Management:**
	- `code`, `name`, `id`: Identifiers for the asset variant.
	- `rootdir`, `usdfile`, `full_path`: Various paths related to the asset.
	- `dev`, `pub`: Dictionaries containing details of development and published versions of the file, such as paths, existence status, creation and modification times.
	- `thumbnail`: A path or identifier for the file�s thumbnail.

  - **Entity and Context Data:**
	- `entity`, `entity_type`: Describe the entity this variant is associated with, such as an asset or project file.
	- `context_data`: Metadata and context information for rendering or using the asset variant in its respective environment.

  - **State Flags:**
	- `file_loaded_state`: Tracks whether the asset is loaded, referenced, or unloaded in the host application.
	- `is_public`, `is_master`, `is_file`, `is_dir`: Various booleans indicating the state and type of the asset variant.
	- `placeholder`: A flag to indicate if the variant is a placeholder (i.e., not a registered project file).

  - **Utility Attributes:**
	- `asset_type`, `assetname`: General information about the asset type and name.
	- `dev_age`, `dev_size_bytes`, `dev_size_mb`: Development-related attributes such as file size and age.
	- `pub_age`, `pub_size_bytes`, `pub_size_mb`: Similar attributes for the published version.


---


## File Paths Decision and Loading

### Context Management

The application uses a `Context` object to manage the current state, including selected entities (assets), steps, variations, etc. The `QloadApp` class handles setting and updating this context.

#### `set_context` Method

- Sets the application's current context based on provided arguments.
- If `clear=True` is passed, it clears the context.
- If new context data is provided, it creates a new `Context` object using `get_context` and then pushes it onto a context stack with `push_context`.

#### `get_context` Method

- Builds a `Context` object from provided parameters.
- Ensures that if entities are provided without current entities, the first entity is set as the current entity.
- If current entities are provided without a project, it infers the project from the first current entity.
- Collects local variables and updates them with any additional keyword arguments (`swallow`).

### Determining File Paths

The application uses template systems (either 2020 or 2023 templates) to construct file paths based on asset data.

#### Templates

- **2020 Template**: An older template system that is now deprecated.
- **2023 Template**: The current template system used for constructing file paths.

#### `get_default_paths_2023` Function

- Generates default expected file paths for given entities and steps using the 2023 template.
- For each entity and step, it:

   *  Calls `_get_usd__oh_i_dont_know` to determine the root folder, USD file,
      and step directory using `qtemplates._get_value`.
   *  Searches for existing variants by looking into the step directory.
   - If the step directory exists, it lists subdirectories (variants).
   - If a variant's workfile exists, it adds that variant to the list.
   *  For each variant, constructs the development (`dev`) and published (`pub`)
      file paths using the template system.
   * Populates an `AssetVariant` or `AssetMissingVariant` object with file data.
 * Returns a list of `AssetVariant` or `AssetMissingVariant` representing the shit that will show in te gui

#### `_get_usd__oh_i_dont_know` Function

- Constructs template arguments required for file path resolution.
- Retrieves the root directory, USD file, and step directory for an asset and step.

### Loading File Lists

#### `load_filelist_2023` Function

- Loads a list of files (variants) for given entities and filters.
- Calls `get_default_paths_2023` to get the default paths.
- Merges default paths with any registered project files from the database (if any).
- Filters files based on the provided filters (e.g., steps, hide missing files).
- Populates file entries with additional data such as thumbnails, file existence, and context data.

#### `QloadApi.get_files` Method

- Fetches files based on the entities and filters.
- Decides whether to use custom file lists (e.g., Favorites, Recent) or to call `load_filelist_2023`.
- For standard assets, calls `load_filelist_2023` to retrieve the file list.

---

## Command Execution

The application handles various commands that can be executed, such as opening files, creating files, referencing files, etc. Commands are encapsulated in classes derived from `Command` and executed through the application's command execution methods.

### Command Execution Flow

1. **User Action**: The user triggers an action in the GUI (e.g., clicks "Open File").
2. **Application Method**: The application calls `_execute_command` with the operation (e.g., `c.OPEN_FILE`).
3. **Command Resolution**: `_execute_command` calls `_run_command`, which resolves the command class to use (e.g., `commands.OpenCommand`) and prepares arguments.
4. **Argument Resolution**: `_run_command` uses `_resolve_args` to determine the file path and variant based on the current context.
5. **Command Execution**: The command class's `execute` method is called with the resolved file path and variant.

### Example Commands

#### `OpenCommand`

- Opens a file in the appropriate application (e.g., Maya, Nuke).
- Checks if the file exists before attempting to open it.
- In Maya, uses `qcm.openFile` to open the file.

#### `CreateCommand`

- Creates a new file based on a template.
- For Maya files, calls `create_asset_step_files` to create the default files for an asset and step.

#### `CreateAssetVariant`

- Creates a new variant of an asset.
- Prompts the user for the name of the new variant.
- Copies the default variant's workfile to the new variant's directory or creates a new file from a template.

---

## Process of Selecting an Asset and Opening a File in Maya

### GUI Interaction

1. **Asset Selection**: The user selects an asset in the GUI.
   - Triggers `_asset_selection_changed` in `QloadGuiApp`.
   - Updates the context with the selected entities.
   - Calls `_load_filelist` to load the list of files for the asset.

2. **Step Selection**: The user selects a step or task associated with the asset.
   - Triggers `_assettask_selection_changed` in `QloadGuiApp`.
   - Updates the context with the selected steps.
   - Calls `_load_filelist` to refresh the file list based on the new steps.

3. **File Selection**: The user selects a file (variant) from the file list.
   - The application updates the context with the selected variation.
   - Enabled actions (e.g., "Open File") are determined based on the selected file's state (e.g., whether it exists, whether it is already open in Maya).

### Executing the Open File Command

1. **User Action**: The user clicks the "Open File" button.
2. **Command Execution**:
   - The application calls `_execute_command` with `operation=c.OPEN_FILE`.
   - `_execute_command` calls `_run_command`, specifying `commands.OpenCommand` as the command class.
   - `_resolve_args` is called to determine the file path and variant based on the current context.
3. **OpenCommand Execution**:
   - The `OpenCommand.execute` method checks if the file exists.
   - If the file exists:
     - In Maya, calls `qcm.openFile` with the file path to open the file.
   - If the file does not exist:
     - Optionally offers to create the file if the user agrees.

---

## Handling of File Paths in the Application

### Path Resolution

- The application uses a combination of entity data and template systems to determine file paths.
- Templates are defined in `qtemplates` and provide patterns for constructing paths based on parameters like project, asset code, type, step, variation, etc.
- The 2023 template system is the current standard, while the 2020 template system is deprecated.

### Deprecated 2020 Template

- In functions like `get_default_paths_2023`, the code checks the `template` parameter to decide whether to use the 2020 or 2023 template.
- Example of deprecated code that can be removed:

  ```python
  if template == 2020:
      pub = filesys.path_from_entity(entity, step, default_pubfile=True)
      dev = filesys.path_from_entity(entity, step, default_devfile=True)
  else:
      pub = qtemplates._get_value('asset_pubfile', version='latest', **tpl_args)
      dev = qtemplates._get_value('asset_workfile', **tpl_args)
  ```

- Since the 2020 template is deprecated, the code related to `template == 2020` can be removed to simplify the path resolution logic.

---

## Where Deprecated 2020 Code Can Be Removed

- **`get_default_paths_2023` Function**:
  - Remove the checks and code blocks related to `template == 2020`.
  - Update the function to assume that the 2023 template is always used.

- **Template Parameter Removal**:
  - Remove the `template` parameter from functions like `get_default_paths_2023` and `_get_usd__oh_i_dont_know`.
  - Update calls to these functions to no longer pass the `template` parameter.

- **Path Resolution Simplification**:
  - Eliminate any branching logic that handles both 2020 and 2023 templates.
  - Ensure all path resolution uses the 2023 template via `qtemplates._get_value`.

---

## Summary

- **File Path Decision**: The application determines file paths using a template system (2023 template) based on entity data (project, asset code, type, step, variation).
- **Loading Files**: When an asset is selected, the application loads the list of files (variants) by calling `load_filelist_2023`, which uses `get_default_paths_2023` to get expected paths.
- **Command Execution**: User actions in the GUI trigger commands that are executed by command classes (e.g., `OpenCommand`), which perform operations like opening files in Maya.
- **Process Flow**:
  - Asset and step selection updates the context.
  - File paths are resolved based on the current context and templates.
  - Commands are executed using the resolved paths and variations.
- **Deprecated 2020 Template**: The 2020 template system is deprecated, and code related to it can be removed to simplify the application and focus on the 2023 template.

---

## Code References

### `QloadApp` Class

- **`set_context`**: Manages the current context.
- **`_execute_command`**: Entry point for executing commands based on operations.
- **`_run_command`**: Resolves command classes and executes them with appropriate arguments.

### `QloadGuiApp` Class

- **`_asset_selection_changed`**: Handles changes in asset selection.
- **`_load_filelist`**: Loads the file list for the selected assets.

### `QloadApi` Class

- **`get_files`**: Fetches files based on entities and filters, calling `load_filelist_2023`.

### `load_filelist_2023` Function

- Loads file entries for given entities and steps.
- Uses `get_default_paths_2023` to get expected file paths.

### `get_default_paths_2023` Function

- Generates default file paths using the 2023 template.
- Loops over entities and steps to construct paths.

### Command Classes

- **`OpenCommand`**: Opens files in the appropriate application.
- **`CreateCommand`**: Creates new files based on templates.
- **`CreateAssetVariant`**: Creates new variants of assets.

---

By understanding the flow of data and commands in the application, we can see how user interactions in the GUI lead to file operations, and how the application's structure supports these processes. Removing deprecated code related to the 2020 template will streamline the application and focus development on the current standards.
