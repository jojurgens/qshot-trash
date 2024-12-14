# Steps and Statuses

## Understanding Steps and Statuses

### Steps

**Steps** represent the different stages or tasks in the production pipeline for entities like assets and shots. They define the sequence of processes that an entity goes through during production.

- **Examples of Steps:**
  - `design`
  - `model`
  - `rig`
  - `anim`
  - `render`
  - `comp`

### Statuses

**Statuses** indicate the progress or state of an entity within a specific step. They help in tracking the workflow and identifying bottlenecks.

- **Common Status Codes:**
  - `wtg` (Waiting to Start)
  - `rdy` (Ready)
  - `ip` (In Progress)
  - `rev` (To Approval)
  - `apr` (Approved)
  - `fin` (Final)
  - `hld` (On Hold)

---

## Module Responsibilities

### step_status_config.py


Defines the central configuration for steps and statuses used in the QShot pipeline.

* `get_step_icon` is a helper function that returns icons for steps based on the step name.

- `STATUS_CONFIG`:
  List of status definitions with codes, names, and icons.

#### `STEP_STATUS_CONFIG`
is a dict that contains the following
keys:
- `playable_steps`: List of steps that have footage that can be played in RV.
- `playable_steps_2`: Dict of project-specific playable steps.
- `cache_steps`: Dict of cache steps.
- `step_gui_names`: Dict of GUI display names used in asset/shot/seq columns and task filters box.
- `shotlist_steps_hidden`: Dict of shot steps that are hidden in the shotlist.
- `shotlist_steps_minimal_width`: Dict of shot steps that are hidden in the shotlist.
- `taskfilter_steps_hidden`: Dict of task filter steps that are hidden.
- `page`: Dict of page settings.
- `fps`: Dict of FPS settings.
- `status`: Dict of status settings.
- `tasks`: Dict of task settings.
-
### status.py

Defines classes and functions for managing statuses.
Includes the `Status` and `Statuses` classes for creating and handling status objects,
and functions to retrieve statuses based on entity types and projects.


#### Classes

| Name             | Description                                                        |
|------------------|--------------------------------------------------------------------|
| `Status`         | Represents a single status in the pipeline.                        |
| `Statuses`       | Manages a collection of `Status` instances.                        |
| `GalleryStatuses`| Subclass of `Statuses` for managing gallery-specific statuses.     |

#### Functions

| Name                              | Description                                                                           |
|-----------------------------------|---------------------------------------------------------------------------------------|
| `get_all_statuses`                | Returns a list of all available statuses.                                             |
| `get_statuses`                    | Retrieves statuses for a given entity type and project.                               |
| `get_status_groups`               | Returns grouped statuses according to predefined categories.                          |
| `get_status_color`                | Returns the color associated with a status.                                           |
| `get_status_name_icon_weight`     | Returns the name, icon, and weight of a status, optionally formatted as an image tag. |

#### Variables
  - `STATUS_WAITING`: List of status codes representing waiting statuses - *wtg, rdy*.
  - `STATUS_WORKING`: List of status codes representing working statuses - *ip, tfix, rev, rej*.
  - `STATUS_FINAL`: List of status codes representing final statuses - *apr, fin, omt*.
  - `STATUS_NOT_FINAL`: List of status codes not considered final - * wish, apr, fin, omt*.
  - `STATUS_GROUPS`: Dictionary grouping statuses into categories - *Not Started, Working, Done*, etc.
  - `STATUS_GROUPS_ORDER`: List defining the order of status groups - *Not Started, Working, Done*, etc.
  - `STATUSES`: Instance of `Statuses`, initialized with default statuses.
  - `GALLERY_STATUSES`: Instance of `GalleryStatuses`.
-
### step.py

-Manages step objects and their interactions. It provides the `Step` and `Steps3` classes for creating and handling step objects,
and functions to retrieve and sort steps based on entity types and projects.


#### Classes

| Name    | Description                                                             |
|---------|-------------------------------------------------------------------------|
| `Step`  | Represents a single pipeline step with code, name, icon, and weight.                   |
| `Steps3`| Manages a collection of `Step` instances across different entity types. |

#### Functions

| Name                       | Description                                                                    |
|----------------------------|--------------------------------------------------------------------------------|
| `get_task_link_type`       | Determines the link type of a task based on its attributes.                    |
| `sort_tasks_by_step`       | Sorts a list of tasks based on their steps' weights.                           |
| `sort_steps`               | Sorts a list of steps based on their weights.                                  |
| `get_steps`                | Retrieves steps for a given entity type and project, optionally filtering playable steps. |
| `get_steps_all`            | Returns all steps across all entity types.                                     |
| `get_artists`              | Retrieves the artists associated with a given step for an entity type and project. |

### Project-Specific Configuration: `sabeltann2.py`

#### Variables

- `PIPELINE_STEPS`: Dictionary containing steps and statuses specific to the `sabeltann2` project.
  - `steps`: Dictionary defining steps for `Asset` and `Shot` entity types.
  - `status`: Dictionary mapping statuses to tasks.
- `STATUS_ASSET`: List of default status codes for asset tasks.
- `STATUS_SHOT`: List of default status codes for shot tasks.
- `_TASK_STATUS`: Dictionary assigning statuses to specific steps in `PIPELINE_STEPS`.
- `_seqsteps`: Variable assigning the same steps to sequences as shots.


## Configurations Details

### Step Configuration

The steps are configured with several attributes:

- **`code`**: Unique identifier for the step (e.g., `'design'`, `'model'`).
- **`name`**: Display name for the step, typically capitalized (e.g., `'Design'`).
- **`icon`**: Icon associated with the step, used in the GUI.
- **`weight`**: Integer value representing the order of the step in the pipeline. Lower weights correspond to earlier steps.
- **`substep`**: Boolean indicating if the step is a substep of another step.
- **`parent_step`**: The `code` of the parent step if `substep` is `True`.
- **`entity_type`**: The type of entity the step is associated with (e.g., `'Asset'`, `'Shot'`).

**Example Configuration from `sabeltann2.py` for `Asset` Steps:**

```python
PIPELINE_STEPS = sdict(
    steps = sdict(
        Asset = [
            'design', 'model', 'crowd', 'look', 'cloth', 'groom',
            'shapes', 'assfx', 'rig', 'setdress',
        ],
        Shot = [
            'editorial', 'animatic', 'layout', 'block', 'anim', 'animcache', 
            'assembly', 'cfxsim', 'crowdsim', 'slaprender', 'vfx', 'lightprep', 
            'light', 'preview', 'render', 'comp'
        ]
    ),
    status = sdict(Task = sdict()),
)
```

### Status Configuration

Statuses are defined with attributes:

- **`code`**: Unique identifier for the status (e.g., `'ip'`, `'fin'`).
- **`name`**: Display name for the status (e.g., `'In Progress'`, `'Final'`).
- **`icon`**: Icon associated with the status.
- **`weight`**: Integer value representing the order or importance of the status.
- **`steps`**: Optional list of steps the status is associated with.
- **`project_id`**: Optional identifier linking the status to a specific project.

**Example Statuses from `sabeltann2.py`:**

```python
STATUS_ASSET = [
    'wtg',   # Not Ready
    'hand',  # Handout
    'rdy',   # Ready
    'urg',   # Urgent
    'ip',    # In Progress
    'smhld', # On Hold
    'view',  # View
    'rev',   # To Approval
    'apr',   # Approved
    'rej',   # Rejected
    'tchk',  # TechCheck
    'tfix',  # TechFix
    'wish',  # Wishlist
    'fin',   # Final
    'omt'    # Omit
]
```

These statuses are then assigned to specific steps in the `_TASK_STATUS` dictionary.

---

## Sample Scripts

Below are sample scripts demonstrating how to retrieve steps and statuses for a given project and entity type.

### Retrieving Steps for a Project and Entity Type

```python
>>> from qshot.config.tasks.step import get_steps
>>> steps = get_steps('Asset', 'sabeltann2')
>>> for step in steps:
... 	print(f"Step Code: {step.code}, Name: {step.name}, Weight: {step.weight}, Icon: {step.icon}")
...
Step Code: design, Name: Design, Weight: 0, Icon: [...]icons/qshot/step/design.png
Step Code: model, Name: Model, Weight: 3, Icon: [...]icons/qshot/step/model.png
Step Code: crowd, Name: Crowd, Weight: 123, Icon: [...]icons/qshot/solan/action_pose.png
Step Code: look, Name: Look, Weight: 7, Icon: [...]icons/qshot/step/shading.png
Step Code: cloth, Name: Cloth, Weight: 11, Icon: [...]icons/qshot/step/cloth.png
Step Code: groom, Name: Groom, Weight: 10, Icon: [...]icons/qshot/step/fur.png
Step Code: shapes, Name: Shapes, Weight: 14, Icon: [...]icons/qshot/step/shapes.png
Step Code: assfx, Name: Assfx, Weight: 22, Icon: [...]icons/icons/tasks/fx_12.png
Step Code: rig, Name: Rig, Weight: 16, Icon: [...]icons/qshot/step/rig.png
Step Code: setdress, Name: Setdress, Weight: 19, Icon: [...]icons/gui/grey_16.png

```


### Retrieving Statuses for a Project, Entity Type, and Step

```python
>>> from qshot.config.tasks.status import get_statuses
>>> statuses = get_statuses('Asset', 'sabeltann2')
>>> for status in statuses:
...     print(f"Status Code: {status.code}, Name: {status.name}, Weight: {status.weight}, Icon: {status.icon}")
...
Status Code: design, Name: design, Weight: 0, Icon: [...]icons/qshot/step/design.png
Status Code: model, Name: model, Weight: 1, Icon: [...]icons/qshot/step/model.png
Status Code: look, Name: look, Weight: 2, Icon: [...]icons/qshot/step/shading.png
Status Code: rig, Name: rig, Weight: 3, Icon: [...]icons/qshot/step/rig.png
Status Code: wtg, Name: wtg, Weight: 4, Icon: [...]icons/shotgun/entities/icon_Task.png
Status Code: rdy, Name: rdy, Weight: 5, Icon: [...]icons/shotgun/entities/icon_Task.png
Status Code: ip, Name: ip, Weight: 6, Icon: [...]icons/shotgun/entities/icon_Task.png
Status Code: omt, Name: omt, Weight: 7, Icon: [...]icons/shotgun/entities/icon_Task.png
Status Code: hld, Name: hld, Weight: 8, Icon: [...]icons/shotgun/entities/icon_Task.png
Status Code: fin, Name: fin, Weight: 9, Icon: [...]icons/shotgun/entities/icon_Task.png
```
