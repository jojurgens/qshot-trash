"""# ---

Think hard and provide sample scripts with detailed docs

I want to get a list of tasks, with their staff assignments and predecessor tasks.
Filter by project id 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93', and possibly latest update datetime

  How do i get tasks with all their predecessors and linked staff.
- What if I only want the name and uuid column per predecessor.

If i get tasks with predessors, will that be a list of ids, or the full task objects.

Same thing if loading tasks with staff, does the api lookup the relevant resource from a prefetched list of staff, or will it query everything individually, even when the same staff is repeating over and over again. If staff `foo` is used on 56 of the tasks, does it point to the same instance of the `Staff` class


What if i want to use api.post() and just contrsuct the payload to get this
For example get all tasks, including their predecessor ids, then run a python script locally that
Adds predesessor task object to each task
Adds downstream tasks to a list of `children` on each task

And fetches staff separately and add s links between the relevant staff and task dicts
""


## Understanding the Data Flow

When interacting with the Projectal API, the data flow involves:

- **API Requests**: Using the client library's methods to send requests to the server.
- **Entity Instances**: The server's responses are converted into `Entity` subclass instances (e.g., `Task`, `Staff`).
- **Linking**: Linked entities are included based on the `links` parameter in your requests.

Key considerations:

- **Linked Data**: When fetching tasks with links, the linked entities (e.g., staff, predecessors) are included in the response.
- **Data Duplication**: If the same staff member is linked to multiple tasks, you may receive multiple instances of that staff member unless optimized.
- **Partial Data Retrieval**: You can control which fields are retrieved by customizing your query.

To retrieve tasks along with their linked staff and predecessor tasks, you can use the `links` parameter in the `get()` method.
"""

from projectal import Task
import qshot.programs.projectal.bootstrap as bs



Task.query(
    #'eceef97e-1184-43df-bd1d-2091ff59604b',\
    filter=[["TASK.uuId", "eq", 'eceef97e-1184-43df-bd1d-2091ff59604b']],
    links=['staff', 'stage'],#, 'predecessor_task', 'stage']
)

Task.query(
    #'eceef97e-1184-43df-bd1d-2091ff59604b',\
    filter=[["TASK.identifier", "eq", 'seq/5217']],
    links=['staff', 'stage'],#, 'predecessor_task', 'stage']
)


# Constructing a payload for querying specific columns
payload = {
    "name": "Query Example",
    "type": "msql",  # The type of query, which is usually `msql` for these operations.
    #"start": 0,      # Optional offset (pagination start index).
    #"limit": 10,     # Optional limit to the number of results.
    "select": [      # Specifying which columns to include in the response.
        ["TASK.name"],
        ["TASKeceef97e-1184-43df-bd1d-2091ff59604b.startTime"],
        ["TASK.duration"]
    ],
    "filter": [      # Any filters or conditions for the query.
        ["TASK.projectRef", "eq", bs.FULLGASS]
    ]
}

# Make the query to the API using the constructed payload3

from projectal import api as pjapi
import time
tm = time.time()
response = pjapi.query(payload)
print(f"api.query: Fetched {len(response)} tasks in {time.time()-tm:.2f} seconds")

from projectal import Task

tm = time.time()
tasks = Task.query(
    filter=[["TASK.projectRef", "eq", bs.FULLGASS]],
)
print(f"Task.query: Fetched {len(tasks)} tasks in {time.time()-tm:.2f} seconds")

# Define the links to include
links = ['staff', 'predecessor_task']

# Fetch tasks with linked staff and predecessors
##query
##tasks = Task.get(
##    #bs.FULLGASS,
##    links=['staff', 'predecessor_task']
##)

# ### Filtering by Project ID
#
# To filter tasks by a specific project ID, you can use the `Task.query()` method with a filter.

# Define the project UUID to filter by
project_uuid = bs.FULLGASS

# Build the filter
filter = [['TASK.PROJECT.uuId', 'eq', project_uuid]]


FILTER_DATE = False
if FILTER_DATE:
    # ### Filtering by Update Datetime
    #
    # If you want to retrieve tasks updated after a certain datetime, you can include a filter based on the `updateTime` field.
    from projectal.api import timestamp_from_datetime

    # Define the datetime string
    update_datetime_str = '2023-01-01 00:00'

    # Convert to timestamp
    update_timestamp = timestamp_from_datetime(update_datetime_str)

    # Add to the filter
    filter.append(['TASK.updateTime', 'gte', update_timestamp])

    # ### Complete Query

    # Combine the filters
    filter = [
        '_and_',
        [
            ['TASK.PROJECT.uuId', 'eq', project_uuid],
            ['TASK.updateTime', 'gte', update_timestamp],
        ]
    ]
Task.query(filter)

"""
---
## Working with Linked Entities

### Understanding Linked Data Returned

When you request linked entities using the `links` parameter:

- **Full Objects**: The API returns full entity objects for the linked entities, not just their UUIDs.
- **Linked Data in Task**: The linked entities are accessible via specific keys in the task object, e.g., `task['staffList']` and `task['taskList']` (for predecessors).

### Retrieving Specific Fields from Linked Entities

If you only want specific fields (e.g., name and UUID) from linked entities, you need to customize your query.

#### Customizing the Query Select Fields

The `Task.query()` method allows you to specify the `select` parameter to control which fields are retrieved.
"""
# Define the fields to select for the task
task_fields = [
    ['TASK.uuId'],
    ['TASK.name'],
##    ['TASK.updateTime'],
    # Add other task fields as needed
]

# Define the fields to select for linked staff
staff_fields = [
    ['TASK.STAFF.uuId'],
    ['TASK.STAFF.firstName'],
    ['TASK.STAFF.lastName'],
]

# Define the fields to select for linked predecessor tasks
predecessor_fields = [
    ['TASK.PLAN.TASK.uuId'],
    ['TASK.PLAN.TASK.name'],
]

# Combine all select fields
## Retrieving Tasks with Linked Staff and Predecessors
#
### Fetching Tasks with Links
#
select_fields = task_fields + staff_fields + predecessor_fields

# #### Adjusting the Query Payload

# Build the query payload
payload = {
    'name': 'Retrieve Tasks with Links',
    'type': 'msql',
    'select': select_fields,
    'filter': filter,
    'start': 0,
    'limit': -1,
}

# #### Executing the Query

# Execute the query
from projectal import api as pjapi
results = pjapi.query(payload)

# #### Processing the Results

# Since we're customizing the fields, the results will be a list of lists, each inner list containing the selected fields in order.

for row in results:
    task_uuid = row[0]
    task_name = row[1]
    task_update_time = row[2]
    staff_uuid = row[3]
    staff_first_name = row[4]
    staff_last_name = row[5]
    predecessor_uuid = row[6]
    predecessor_name = row[7]
    # Process the data as needed
"""
# ---
## Optimizing Data Retrieval

### Avoiding Duplicate Fetches

When multiple tasks are linked to the same staff or predecessor tasks, you may receive duplicate data. To optimize:

- **Use Sets or Dictionaries**: Store linked entities in a dictionary keyed by their UUIDs to avoid duplicates.
- **Process Data Locally**: After fetching, process the results to build a unique set of staff and predecessor tasks.

### Reusing Instances of Linked Entities

The client library does not automatically reuse instances of linked entities. Each task's linked entities are separate instances. To reuse instances:

- **Create a UUID-to-Entity Map**: Build a mapping of UUIDs to entity instances.
- **Replace Duplicates**: When processing tasks, replace duplicate linked entities with references to the shared instance.

---

## Constructing Custom Queries with `api.post()`

### Building a Custom Query Payload

If you prefer to construct the payload manually using `api.post()`, you can do so.
"""
from projectal import api

# Define the endpoint
endpoint = '/api/query/match'

# Build the payload as before
payload = {
    'name': 'Retrieve Tasks with Links',
    'type': 'msql',
    'select': select_fields,
    'filter': filter,
    'start': 0,
    'limit': -1,
}

# Execute the query
results = api.post(endpoint, payload)
"""
### Processing Data Locally

After retrieving the data, you can:

- **Build Task Objects**: Create a dictionary of tasks.
- **Add Predecessor and Successor Relationships**: For each task, add references to its predecessors and successors.
- **Add Staff Assignments**: Link staff to tasks, ensuring staff instances are unique.

#### Example Processing
"""
tasks = {}
staff_map = {}
predecessor_map = {}

for row in results:
    # Extract fields as before
    task_uuid = row[0]
    task_name = row[1]
    # ... (other fields)

    # Build task object if not exists
    if task_uuid not in tasks:
        tasks[task_uuid] = {
            'uuId': task_uuid,
            'name': task_name,
            'staff': [],
            'predecessors': [],
            'successors': [],
        }

    # Process staff
    staff_uuid = row[3]
    if staff_uuid:
        if staff_uuid not in staff_map:
            staff_map[staff_uuid] = {
                'uuId': staff_uuid,
                'firstName': row[4],
                'lastName': row[5],
            }
        tasks[task_uuid]['staff'].append(staff_map[staff_uuid])

    # Process predecessor tasks
    predecessor_uuid = row[6]
    if predecessor_uuid:
        if predecessor_uuid not in predecessor_map:
            predecessor_map[predecessor_uuid] = {
                'uuId': predecessor_uuid,
                'name': row[7],
            }
        tasks[task_uuid]['predecessors'].append(predecessor_map[predecessor_uuid])
        # Add successor relationship
        if predecessor_uuid not in tasks:
            tasks[predecessor_uuid] = {
                'uuId': predecessor_uuid,
                'name': row[7],
                'staff': [],
                'predecessors': [],
                'successors': [],
            }
        tasks[predecessor_uuid]['successors'].append(tasks[task_uuid])

# ---
## Complete Sample Script
"""
Below is a complete script that demonstrates how to retrieve tasks with their staff assignments and predecessor tasks, filtered by project ID and update datetime. It includes detailed comments explaining each step.
"""
"""

**Explanation:**

- **Setup**: We set up the API credentials and verify the connection.
- **Filter Construction**: We build a filter to select tasks under the specified project and updated after a certain datetime.
- **Select Fields**: We specify the fields to retrieve from tasks, staff, and predecessor tasks.
- **Query Execution**: We execute the query using `projectal.api.query(payload)`.
- **Result Processing**: We process the results to build dictionaries of tasks, staff, and predecessors, ensuring we avoid duplicates.
- **Optional Full Staff Details**: If needed, we fetch full staff details using their UUIDs.
- **Output**: We print out each task and its linked staff and predecessors.
"""

# Define project UUID and update datetime for filtering
project_uuid = 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'
update_datetime_str = '2023-01-01 00:00'
update_timestamp = timestamp_from_datetime(update_datetime_str)

# Build the filter
filter = [
    '_and_',
    [
        ['TASK.PROJECT.uuId', 'eq', project_uuid],
        ['TASK.updateTime', 'gte', update_timestamp],
    ]
]

# Define select fields
select_fields = [
    ['TASK.uuId'],                 # Task UUID
    ['TASK.name'],                 # Task name
    ['TASK.updateTime'],           # Task update time
    ['TASK.STAFF.uuId'],           # Linked staff UUID
    ['TASK.STAFF.firstName'],      # Staff first name
    ['TASK.STAFF.lastName'],       # Staff last name
    ['TASK.PLAN.TASK.uuId'],       # Predecessor task UUID
    ['TASK.PLAN.TASK.name'],       # Predecessor task name
]

# Build the query payload
payload = {
    'name': 'Retrieve Tasks with Links',
    'type': 'msql',
    'select': select_fields,
    'filter': filter,
    'start': 0,
    'limit': -1,
}

# Execute the query
try:
    results = projectal.api.query(payload)
except projectal.errors.ProjectalException as e:
    print('Error executing query:', e)
    exit(1)

# Process the results
tasks = {}
staff_map = {}
predecessor_map = {}

for row in results:
    # Extract task fields
    task_uuid = row[0]
    task_name = row[1]
    task_update_time = row[2]

    # Build or get the task object
    if task_uuid not in tasks:
        tasks[task_uuid] = {
            'uuId': task_uuid,
            'name': task_name,
            'updateTime': task_update_time,
            'staff': [],
            'predecessors': [],
            'successors': [],
        }

    task = tasks[task_uuid]

    # Process staff
    staff_uuid = row[3]
    if staff_uuid:
        if staff_uuid not in staff_map:
            staff = {
                'uuId': staff_uuid,
                'firstName': row[4],
                'lastName': row[5],
            }
            staff_map[staff_uuid] = staff
        else:
            staff = staff_map[staff_uuid]
        if staff not in task['staff']:
            task['staff'].append(staff)

    # Process predecessor tasks
    predecessor_uuid = row[6]
    if predecessor_uuid:
        if predecessor_uuid not in predecessor_map:
            predecessor = {
                'uuId': predecessor_uuid,
                'name': row[7],
                'staff': [],
                'predecessors': [],
                'successors': [],
            }
            predecessor_map[predecessor_uuid] = predecessor
        else:
            predecessor = predecessor_map[predecessor_uuid]

        if predecessor not in task['predecessors']:
            task['predecessors'].append(predecessor)

        # Add successor relationship
        if task not in predecessor.get('successors', []):
            predecessor.setdefault('successors', []).append(task)

# Optional: Fetch full staff details if needed
# Since we may have limited staff data, you can fetch full staff details using their UUIDs
staff_ids = list(staff_map.keys())
if staff_ids:
    try:
        full_staff_list = projectal.Staff.get(staff_ids)
        # Update staff_map with full details
        for staff in full_staff_list:
            staff_map[staff['uuId']].update(staff)
    except projectal.errors.ProjectalException as e:
        print('Error fetching full staff details:', e)

# Print out the tasks and their linked data
for task in tasks.values():
    print(f"Task: {task['name']} (UUID: {task['uuId']})")
    print(f"  Updated At: {task['updateTime']}")
    # Staff assignments
    print("  Staff Assigned:")
    for staff in task['staff']:
        print(f"    - {staff.get('firstName', '')} {staff.get('lastName', '')} (UUID: {staff['uuId']})")
    # Predecessor tasks
    print("  Predecessor Tasks:")
    for pred in task['predecessors']:
        print(f"    - {pred['name']} (UUID: {pred['uuId']})")
    print()  # Blank line for readability
