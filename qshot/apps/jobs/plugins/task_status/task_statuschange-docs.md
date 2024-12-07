**Specification for Task Status Notification System**

## Task Changes module

The `TaskChanges` class holds data related to task changes.
The data is based on Qshot database entries that are stored when a task status changes.

It contains
 - A list of `ChangedTask` objects in `changed_tasks`.
 - A flat list of all changes in `all_changes`.

It provides helper methods to filter and group `changed_tasks` and `all_changes`


### DbRow
   Represents a database record containing information about a task, asset, or shot. Core fields:
   - **Task-related**: `task_code`, `task_id`, `task_status`, `task_step`, `task_usernames`
   - **Asset-related**: `asset_code`, `asset_id`, `asset_type`
   - **Shot-related**: `shot_code`, `shot_id`, `sequence_code`, `sequence_id`
   - **Project-related**: `project_id`, `projectname`

### ChangeEntry
   Represents a single change made to a task. Core fields:
   - `change_id`: Database id for the change records.
   - `changed`: Timestamp of the change.
   - `changed_by`: User responsible for the change.
   - `new_status`, `previous_status`: Task status before and after the change.
   - Links to the parent task (`_parent`).

### ChangedTask
   Groups changes made to a specific task. Core fields:
   - Inherits all fields from `DbRow`.
   - `change_entries`: List of associated `ChangeEntry` objects.
   - `latest_change`: The most recent change for this task.

### TaskChanges
   Central class for managing and analyzing task changes. Core attributes:
   - `changed_tasks`: List of `ChangedTask` objects.
   - `all_changes`: Flattened list of all `ChangeEntry` objects across tasks.

```python

>>> tasks
<TaskChanges
  <ChangedTask fullgass/addMonolith_model tfix > ip (2 changes) at 0x1e57d06b148>
  <ChangedTask fullgass/aggregate_model ip > tfix (1 change) at 0x1e57d06b088>
  <ChangedTask fullgass/alarmClockWithFlower_model fin > rev (1 change) at 0x1e57d077dc8>
at 0x1e57d06a988>
>>> tasks.changed_tasks[0].__dict__ # abbreviated
{
  'asset_code': 'addMonolith', 'asset_id': 14239, 'asset_type': 'Setdress',
  'change_entries': [
      <ChangeEntry addMonolith_model 2024-12-04 01:00 Jo Jurgens ip at 0x1e57d077f48>,
      <ChangeEntry addMonolith_model 2024-12-04 01:00 Jo Jurgens tfix at 0x1e57d077e48>
  ],
  'latest_change': <ChangeEntry addMonolith_model 2024-12-04 01:00 Jo Jurgens ip at 0x1e57d077f48>,
  'link_code': 14239,  'link_id': 14239,  'link_type': 'Asset',
  'project_id': 1692,  'projectname': 'fullgass',
  'sequence_code': None, # also seq code, and shot id/code
  'task_code': 'addMonolith_model', 'task_id': 358214,
  'task_status': 'ip',  'task_step': 'model', 'task_usernames': 'Adrian.d'
}
>>> tasks.changed_tasks[0].change_entries[0].__dict__
{
  '_parent': <ChangedTask fullgass/addMonolith_model tfix > ip (2 changes) at 0x1e57d06b148>,
  'change_id': 9,
  'changed': datetime.datetime(2024, 12, 4, 1, 0, 19),
  'changed_by': 'Jo Jurgens',
  'code': 'task_status_changed_fullgass/addMonolith_model',
  'new_status': 'ip',
  'previous_change': 'Jo',
  'previous_status': 'tfix',
  'task_id': 358214
}
>>> tasks.changed_tasks[0].change_entries[1].__dict__
{
  'change_id': 8,
  'changed': datetime.datetime(2024, 12, 4, 3, 10, 13),
  'new_status': 'tfix',
  'previous_change': 'Jo',
  'previous_status': 'ip',
  # the rest of the fields are the same as above
}
 ```

## Filter Task Changes
Filter changed tasks based on a set of filtering rules where we consider which
task changes to include based on what status the lastest change on each task has.

- We use a YAML file with fiter rulesto determine which `task_status` changes should trigger email notifications:

```yaml
default:
    include_qshot_auto_changes:
        # Do report the following steps even when changes are made
        # automatically by Qshot. Any other auto changes will be ignored.
        - rej
        - tchck
    ignore_all:
        # Never report changes TO these statuses (mostly render related)
        - view
        - pend
        - run
        - omt
        - hld # hold/block
    ignore:
        - wtg to rdy # convert to list of dicts: [{'wtg': 'rdy'}, {'apr': 'fin'}]
        - apr to fin
    force:
        # Override above ignore settings for some changes. For example, tasks being
        # paused are not reported except when artist is actually working on it
        - ip to hld
```
Note that this config is not set in stone - feel free to adjust it as needed.

- **Keys in Configuration**:
  - `include_qshot_auto_changes`:
    Always report specific changes made automatically by the system (e.g., `rej`, `tchck`).
  - `ignore_all`:
    Ignore all changes to certain statuses (e.g., `view`, `pend`).
  - `ignore`:
    Ignore specific status transitions (e.g., `wtg` â†’ `rdy`, `apr` â†’ `fin`).
  - `force`:
    Force-report specific status transitions, even if they match ignored patterns
    (e.g., `ip` â†’ `hld`).

    Filters changes to tasks based on configuration rules.

Given a set of changed tasks and a configuration YAML describing which status transitions to include,
this class allows selective filtering. Useful for determining which tasks need email notifications.

**Configuration Keys:**
- include_qshot_auto_changes:
  Always include certain transitions made automatically by Qshot.
  Example: ['rej', 'tchck']

- ignore_all:
  Ignore all tasks whose final status matches any of these.
  Example: ['view', 'pend', 'run', 'omt', 'hld']

- ignore:
  Ignore specific transitions. Must use "old to new" format.
  Example: ['wtg to rdy', 'apr to fin']

- force:
  Force-include certain transitions even if ignored by previous rules.
  Example: ['ip to hld']

**Usage Example:** ::

```python
# Demo data
task_data = [{
        'task_id': 1,
        'change_entries': [
            # qshot auto: new_status=rej; should be kept if included
            {'previous_status': 'wtg', 'new_status': 'rej', 'changed_by': 'QShot'}]
    }, {
        'task_id': 2,
        'change_entries': [
            # qshot auto: new_status=pend; ignored if not included
            {'previous_status': 'wtg', 'new_status': 'pend', 'changed_by': 'QShot'}]
    }, {
        'task_id': 3,
        'change_entries': [
            # user change: wtg->rdy ignored if in ignore list
            {'previous_status': 'wtg', 'new_status': 'rdy', 'changed_by': 'User'}]
    },{
        'task_id': 4,
        'change_entries': [
            # user change: ip->hld forced even if ignored
            {'previous_status': 'ip', 'new_status': 'hld', 'changed_by': 'User'}]
    }, {
        'task_id': 5,
        'change_entries': [
            # user change: wtg->ip normal transition not ignored
            {'previous_status': 'wtg', 'new_status': 'ip', 'changed_by': 'User'}]
    }
]

changes = TaskChanges(None, [ChangedTask(d) for d in task_data])

config = {
    'include_qshot_auto_changes': ['rej'],
    'ignore_all': ['view', 'pend'],
    'ignore': ['wtg to rdy'],
    'force': ['ip to hld']
}

filtered = (
    FilterBunny(changes, config)
    .filter_ignore_all()
    .filter_include_qshot_auto_changes()
    .filter_ignore()
    .filter_force()
)

# After filtering:
# Task 1: rej by QShot included
# Task 2: pend by QShot ignored (not in include_qshot_auto_changes, also in ignore_all)
# Task 3: wtg->rdy ignored by ignore list
# Task 4: ip->hld forced
# Task 5: wtg->ip included (not ignored)

for t in filtered.filtered.changed_tasks:
    print("Task {} final status: {}".format(t.task_id, t.latest_change.new_status))
# Expected output:
# Task 1 final status: rej
# Task 4 final status: hld
# Task 5 final status: ip
```
---

#### **Group Changes**
- Group task changes to reduce email noise and improve relevance:
  - **By Sequence**: Use `sequence_code` to group shot-related tasks.
  - **By User**: Organize changes based on the assigned user.
  - **By Step**: Categorize changes by task step (e.g., modeling, animation).
  - **By Task Type**: Distinguish between asset and shot tasks.

Note that all these resolution levels need to be configurable.
- We may want to send individual mails about shot task changes,
  or we want to group by sequence.
- We may want to send a mail about rig changes to the assigned user only,
  or we may want to send mails about ALL changes to rig tasks to the rig supervisor.
---

#### **Email Construction**
- Generate emails with varying levels of detail:
  - **Per User**:
    Summarize changes for a single user.
  - **Per Step**:
    Summarize changes for a specific task step.
  - **Detailed/Collapsed**:
    Provide detailed task-by-task updates or a collapsed summary (e.g., "10 animation tasks updated").
  - **Per Sequence**:
    Group shot-related changes by sequence and summarize by task count or step.

---

#### **Time Delay for Notifications**
- Introduce a delay mechanism:
  - Queue changes and send notifications only after a configurable time
     (e.g., 60 minutes) has passed since the last recorded change.

---

### Functionality Requirements

#### **Core Functions**
- **Filter Changes**:
    Function to filter task status changes based on YAML rules.
- **Group Changes**:
    Functions to group changes by sequence, user, step, or task type.
- **Construct Email Data**:
    Functions to build email data (`TaskChangeInfo`) for grouped changes.

#### **Email Formatting**
Design a `MailFormatter` class to generate email content:
  - **Per User**:
    Example: "Bobby updated 4 tasks. Details: old/new statuses."
  - **Per Sequence**:
    Example: "4 shots updated in sequence q001. Details below."
  - **Aggregated Across Sequences**:
    Example: "NisseFar changed statuses on `n` shots in `m` sequences."
  -
Create a yaml config for the diferent messages, containing python fstrings for the different types of messages.
Read this and cast to a COnfig class

#### **Configurable Resolutions**
Crete a yaml config with default and per-project settings for resolution levels, time delay, etc.

Create a `Config` class with predefined resolutions (e.g., per user, sequence, step).
Use these levels to drive filtering, grouping, and email construction logic.

---

### Experimental Considerations
- Implement functions to build grouped summaries:
  - By user: "6 rig tasks updated, assigned to Bobby."
  - By sequence: "3 shots in sequence q001 updated in the animation step."
- Support different levels of grouping:
  - Minimal detail: Sequence-level summaries.
  - High detail: Per-task breakdowns.

---

### Open Discussion Points
- Determine optimal granularity for emails:
  - Single email with all changes.
  - Separate emails per step.
  - One email per individual task (to be avoided due to overkill).
- For shot-related tasks:
  - Always group by sequence.
  - Options for further grouping (per step, per user, all changes together).
- Introduce email subject standardization to ensure thread merging in email clients.
- Configure the delay to avoid spamming during high-activity periods, e.g., "1 hour after the last change."

- Introduce a priority system in the YAML configuration to classify changes
  (e.g., high, medium, low). For example, consider all changes to status 'rej' as high pririty.
---

### Deliverables
- Functions to filter, group, and summarize task status changes.
- Classes for email construction (`TaskChangeInfo`) and formatting (`MailFormatter`).
- A YAML-driven configuration system for flexible notification rules.



Dont change or reimplement the original data and TaskChanges classes. Make
a FilterBunny class that takes a TaskChanges object and then has a bunch
of granular methods for performing the different filter operations - using the yaml config. Make
as granualar and encapsiulated and single purpose as possible. Result should be a new TaskChanges object

Dont repeat the same test data over and over again.
Make test data constructor methods and just pass the differences to them when you need none-default values

Add a single line docstring, without types and arguments, to each method, including unittest methods
