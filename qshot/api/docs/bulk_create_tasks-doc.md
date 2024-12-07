# Script Documentation: Creating Missing Tasks in Qshot Projects

Automate the creation of missing tasks for all entities (Assets, Sequeces
or Shots) within a specified project. Identifies entities that lack certain tasks and
creates them.

## Overview

The script performs the following steps:

1. Fetches all entities (Assets or Shots) of a specified type within a project.
2. Determines which tasks are missing for each entity based on the project's defined steps.
3. Creates the missing tasks for each entity.

## Usage

You can run the script either interactively or by providing command-line arguments.

### Running with Command-Line Arguments

The script accepts the following command-line arguments:

- `-link_type`: The type of entity to create tasks for (`Asset` or `Shot`).
- `-project_id`: The ID of the project within Qshot.
- `-steps`: (Optional) A comma-separated list of specific steps to create tasks for. If omitted, tasks for all steps will be created.


To create all missing tasks for assets in project with ID `1008`:

```bash
python create_missing_tasks.py -link_type Asset -project_id 1008
```

To create missing tasks only for the `design`, `model`, and `rig` steps:

```bash
python create_missing_tasks.py -link_type Asset -project_id 1008 -steps design,model,rig
```

### Interactive Mode

If you run the script without command-line arguments, it will enter interactive mode:

```bash
python create_missing_tasks.py
```

**Interactive Steps:**

1. **Select Entity Type**: You'll be prompted to choose between creating tasks for Assets or Shots.
   - Enter `1` for Assets.
   - Enter `2` for Shots.

2. **Enter Project ID**: Provide the Qshot project ID. Examples:
   - `1008` for `kardemommeby`.
   - `1005` for `knutsen2`.
   - `1202` for `kutoppen2`.

3. **Specify Steps**: Enter specific steps to create tasks for, separated by commas (e.g., `design,model,rig`). To create tasks for all steps, simply press Enter without typing anything.

4. **Confirmation**: The script will display the number of entities found and the number of missing tasks. You'll be prompted to press Enter to proceed with task creation.

#### Example Interaction

```
--------------------------------------------------------------------------------
Enter 1 to create asset tasks, 2 for shot tasks...
1

Enter the qshot project id.
For example 1008 for kardemommeby, 1005 for knutsen2, 1202 for kutoppen2.
You can find the id on the project's Overview page in Qshot...
1008

Enter the names of specific steps - separated with commas and with no spaces.
For example "design,model,rig"
To create tasks for ALL steps, just hit Enter

design,model,rig

Found 15 assets with 30 missing tasks on 3 different steps
Press Enter to create 30 new tasks
1 of 30: Task(code='Asset001_design')
2 of 30: Task(code='Asset001_model')
...
Done. Press Enter to start again, or close this window
```

## Functions Explained

### `_get_stuff()`

```python
def _get_stuff(link_type, project_id, entity_ids, steps, skip_omitted=True):
    # Retrieves entities and their tasks based on the provided filters.
```

- **Parameters:**
  - `link_type`: The entity type (`Asset` or `Shot`).
  - `project_id`: The project ID to filter entities.
  - `entity_ids`: Specific entity IDs to filter.
  - `steps`: Specific steps to consider.
  - `skip_omitted`: If `True`, entities with status `'omt'` (omitted) are skipped.

### `get_missing_tasks()`

```python
def get_missing_tasks(link_type, project_id=None, entity_ids=None, steps=None):
    # Identifies entities missing certain tasks and returns them.
```

- **Parameters:**
  - Same as `_get_stuff()`.

- **Returns:**
  - A list of tuples containing entities and the steps for which tasks are missing.

### `run()`

```python
def run(link_type, project_id, entity_ids=None, steps=None, interactive=True):
    # Main function to execute the task creation process.
```

- **Parameters:**
  - `interactive`: If `True`, prompts the user before creating tasks.

## Unit Testing

Unit tests are essential to ensure the script functions correctly. The script includes sample code for creating test data using SQLite.

### Setting Up Test Data

```python
def project_seq_shots(commit=True, num_shots=5, project_args=None):
    # Creates a test project with sequences and shots.
```

- **Creates:**
  - A project with two sequences.
  - A specified number of shots per sequence.

### Creating Users

```python
def create_users(data, commit=False):
    # Creates test users for assigning to tasks.
```

- **Users:**
  - Frank
  - Ollie

### Assigning Assets to Shots

```python
def assign_assets_to_shots(data):
    # Assigns assets to shots in the test data.
```

### Running Unit Tests

To run the unit tests, execute the script that sets up the test environment:

```bash
python test_create_missing_tasks.py
```

## Understanding the SQLAlchemy Model

The script interacts with the Qshot database using SQLAlchemy ORM. Here's a brief overview of the model and how to use it.

### Entities and Relationships

- **Project**: Contains sequences, shots, assets, tasks, etc.
- **Sequence**: Contains shots.
- **Shot**: May have associated tasks and assets.
- **Asset**: May have associated tasks.
- **Task**: Assigned to users and linked to shots or assets.
- **User**: Assigned to tasks.

### Common Fields

- `id`: Unique identifier.
- `code`: Unique code or name.
- `status`: Current status (e.g., `'active'`, `'omt'`).
- `created_at`, `updated_at`: Timestamps.

### Querying the Database

Use the provided `find()` and `find_one()` functions to query the database.

```python
# Find all active projects
projects = find('Project', [['status', 'is', 'active']])

# Find a specific asset
asset = find_one('Asset', [['code', 'is', 'Asset001']])
```

### Creating Records

To create a new entity, instantiate the model and add it to the session.

```python
new_asset = m.Asset('Asset010', project=project)
new_asset.add_to_session(commit=True)
```

## Conclusion

This script automates the tedious task of ensuring all entities within a project have the appropriate tasks assigned. By using the provided command-line arguments or interactive prompts, you can efficiently create missing tasks and maintain consistency across your Qshot projects.

**Note**: Always ensure you have the necessary permissions and that you are operating on the correct project to prevent unintended modifications.