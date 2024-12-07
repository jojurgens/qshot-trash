"""
## Projectal Tasks
## Understanding the Data Flow

When interacting with the Projectal API, the data flow involves:

- **API Requests**: Using the client library's methods to send requests to the
   server.
- **Entity Instances**: The server's responses are converted into `Entity`
   subclass instances (e.g., `Task`, `Staff`).
- **Linking**: Linked entities are included based on the `links` parameter in
   your requests.

Key considerations:

- **Linked Data**: When fetching tasks with links, the linked entities (e.g.,
   staff, predecessors) are included in the response.
- **Data Duplication**: If the same staff member is linked to multiple tasks,
   you may receive multiple instances of that staff member unless optimized.
- **Partial Data Retrieval**: You can control which fields are retrieved by
   customizing your query.
"""

# Retrieving Tasks with Linked Staff and Predecessors
"""

To retrieve tasks along with their linked staff and predecessor tasks, you can
use the `links` parameter in the `get()` method.
"""

from projectal import Task, Staff, Location,  api
from projectal.entity import Entity
import qshot.programs.projectal.bootstrap as bs

# Fetch tasks with linked staff and predecessors
### This will involve...
##Task.get, Entity.get, api.post

def get_task():
    tasks = Task.get(
        ['6bc27dbc-1b89-4385-9ab4-92ad01446c7c',
         '793ef1d4-83a1-410a-8a82-5097e18fc2ea'],
        links=['staff', 'predecessor_task']
    )

    # Raw query
    tasks_raw = api.post(
        '/api/task/get?links=staff,predecessor_task',
        [{'uuId': '6bc27dbc-1b89-4385-9ab4-92ad01446c7c'},
         {'uuId': '793ef1d4-83a1-410a-8a82-5097e18fc2ea'}]
    )
    return tasks, tasks_raw

# --------------------------------------------------------------------------------------

def staff_speed_tests():

    # Fetch all staff ids
    staff_ids = Staff.list()

    ##staff_ids_raw = api.post(
    ##    '/api/query/match',
    ##    {'name': 'List all entities of type STAFF',
    ##     'type': 'msql', 'start': 0, 'limit': -1,
    ##     'select': [['STAFF.uuId']]}, None, True
    ##)
    ### All data:

    # totally manual, only some columns
    # takeaway: /api/query/match faster than /api/staff/get ?
    staff_keys = [
        'uuId', 'name', 'color', 'email', 'firstName', 'lastName', 'avatarRef', 'bannerRef',
        'staffType', 'position', 'payFrequency', 'payAmount', 'payCurrency', 'startDate', 'endDate',
        'genericStaff', 'resourceQuota', 'socials', 'phones', 'websites', 'identifier']
    staff_keys_less = [
        'uuId', 'name', 'email', 'staffType', 'position', 'startDate', 'endDate', 'identifier'
    ]
    staff_keys_minimal = [
        'uuId', 'email', 'identifier'
    ]

    import time
    print('%s\nStaff.list()' % ('-'*80))
    staff_uuids = Staff.list()

    print('%s\nStaff.get(staff_uuids)' % ('-'*80))
    tm = time.time()
    staff_get = Staff.get(staff_uuids)
    print(   f"   get all: Total time: {time.time()-tm:.2f} seconds")

    print('%s\nStaff MATCH raw' % ('-'*80))
    tm = time.time()
    columns = [['STAFF.'+k] for k in staff_keys]
    staff_match_raw = api.post(
        '/api/query/match',
        {'name': 'BALLS', 'type': 'msql', 'start': 0, 'limit': -1,
         'select': columns}
    )
    print(   f"   match raw all: Total time: {time.time()-tm:.2f} seconds")


    print('%s\nStaff GET raw' % ('-'*80))
    tm = time.time()
    columns = [['STAFF.'+k] for k in staff_keys]
    staff_match_raw = api.post(
        '/api/query/match',
        {'name': 'BALLS', 'type': 'msql', 'start': 0, 'limit': -1,
         'select': columns}
    )
    print(   f"   get raw all: Total time: {time.time()-tm:.2f} seconds")



    tm = time.time()
    staff_get2 = Staff.get(staff_uuids)
    print(   f"   get all: Total time: {time.time()-tm:.2f} seconds")


    RESULTS = {}

    for name, keys in (
        ('all', staff_keys),
        ('less', staff_keys_less),
         ('minimal', staff_keys_minimal)
    ):
        print('%s\nGet staff, %i keys' % ('-'*80, len(keys)))
        columns = [['STAFF.'+k] for k in keys]
        tm = time.time()
        raw = api.post(
            '/api/query/match',
            {'name': 'BALLS', 'type': 'msql', 'start': 0, 'limit': -1,
             'select': columns}
        )
        RESULTS[name] = [dict(zip(keys, row)) for row in raw]
        print(   f"   Total time: {time.time()-tm:.2f} seconds")

    tm = time.time()
    print('%s\nStaff.list(expand=True)' % ('-'*80))
    RESULTS['objects'] = Staff.list(expand=True)
    RESULTS['dicts'] = [dict(obj) for obj in RESULTS['objects']]
    print(   f"   ALL: Total time: {time.time()-tm:.2f} seconds")
    results
# objects:
##print('%s\nGet staff, 3 keys' % ('-'*80))
##tm = time.time()
##api.post(
##    '/api/query/match',
##    {'name': 'BALLS', 'type': 'msql', 'start': 0, 'limit': -1,
##     'select': [['STAFF.'+k] for k in staff_keys_less]}
##)
##print(   f"   LESS: Total time: {time.time()-tm:.2f} seconds")


##tasks_get =
# enssure connection established to get more precise timing data
api.login()


# Get tasks using get ()
##
### takeaway: /api/query/match faster than /api/staff/get ?
##payload = {
##    "name": "Query Example",
##    "type": "msql",  # The type of query, which is usually `msql` for these operations.
##    #"start": 0,      # Optional offset (pagination start index).
##    #"limit": 10,     # Optional limit to the number of results.
##    "select": [      # Specifying which columns to include in the response.
##        ["TASK.name"],
##        ["TASK.startTime"],
##        ["TASK.duration"]
##    ],
##    "filter": [      # Any filters or conditions for the query.
##        ["TASK.projectRef", "eq", bs.FULLGASS]
##    ]
##}
##print('pissa')
##gasstasks = Task.query(
##    #'eceef97e-1184-43df-bd1d-2091ff59604b',\
##    filter=[["TASK.projectRef", "eq", bs.FULLGASS]],
##    #links=['staff', 'stage', 'skill'],#, 'predecessor_task', 'stage']
##)
# Task.query()...
#   First calls api/post('/api/query/match') with  to get ONLY the uuIds
#   It then then calls Task.get() with the retrived uuIds
#   Task.get() does another server roundtrip by calling api.post('/api/task/get')

# All queries filtering projectRef

"""

Normal Python api query
Task.query(filter=[['TASK.projectRef', 'eq', 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93']])
Elapsed time: 9.016 seconds

Raw query without links
api.post('/api/query/match', {..., 'filter': <same as above>, 'select': [['TASK.uuId'],['TASK.name'], etc...')
Elapsed time: 1.367 seconds

"""
import sys, time
class timing:
    def __enter__(self):
        self.start = time.time()

    def __exit__(self, *args):
        self.end = time.time()
        print(f"Elapsed time: {self.end - self.start:.3f} seconds")

RESULT = {}
with timing():
    print("Normal Python api query")
    print("Task.query(filter=[['TASK.projectRef', 'eq', 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93']])")
    RESULT['objects'] = Task.query(filter=[['TASK.projectRef', 'eq', 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93']])

with timing():
    print("\nWith 1 link")
    print("Task.query(filter=[['TASK.projectRef', 'eq', 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93']], links=['staff'])")
    RESULT['objects'] = Task.query(
        filter=[['TASK.projectRef', 'eq', 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93']],
        links=['staff']
    )

with timing():
    print("\nWith 3 links")
    print("Task.query(filter=[['TASK.projectRef', 'eq', 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93']], links=['staff', 'stage', 'predecessor_task'])")
    RESULT['objects'] = Task.query(
        filter=[['TASK.projectRef', 'eq', 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93']],
        links=['staff', 'stage', 'predecessor_task']
    )

with timing():
    task_keys = ['uuId', 'name', 'color', 'startTime', 'closeTime', 'duration', 'durationAUM', 'progress',
               'taskType', 'estimatedTimeToComplete', 'fixedDuration', 'estimatedDuration', 'actualDuration',
               'plannedProgress', 'fullPath', 'autoScheduling', 'lockDuration', 'order', 'constraintType',
               'projectRef', 'parent', 'totalFixedDuration', 'seq']
    columns = [['TASK.'+k] for k in task_keys]

    #boo = "Task.query(filter=[['TASK.projectRef', 'eq', 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93']])"

    print("Raw query without links")
    print("api.post('/api/query/match', {..., 'filter': <same as above>, 'select': [['TASK.uuId'],['TASK.name'], etc...')")
    RESULT['raw'] = api.post(
        '/api/query/match',
        {'name': 'test', 'type': 'msql', 'start': 0, 'limit': -1,
         'filter': [['TASK.projectRef', 'eq', 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93']],
         'select': columns}
    )
# Full query (wuthout links)
sys.exit(0)
from projectal import Task
import qshot.programs.projectal.bootstrap as bs

"""
Normal Python api query
Elapsed time: 8.458 seconds

With 1 link
Elapsed time: 14.416 seconds

With 3 links
Elapsed time: 22.357 seconds

Raw REST query (no links)
Elapsed time: 1.362 seconds
"""

from qshot.sql.model import Task as QsTask
from qshot.sql.helpers import print_query
q = QsTask.query(joinedload=['shot', 'asset', 'users']).filter(QsTask.project_id==1008).limit(800)
print_query(q)
import sys
sys.exit(0)
# Manually built query
columns
# List just task ids     0.6
# Fetch all staff objects  2.60 (0.61 list,
endpoint, payload
api.post(
    '/api/query/match',
    {'name': 'List all entities of type STAFF',
     'type': 'msql',
     'start': 0,
     'limit': -1,
     'select': [['STAFF.uuId'], ['STAFF.name']]
    }
)
# Fetch ALL staff data
Staff.list(expand=True)

tasks
"""
### Filtering by Project ID

To filter tasks by a specific project ID, you can use the `Task.query()` method
with a filter.
"""

# Define the project UUID to filter by
project_uuid = 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'

# Build the filter
filter = [['TASK.PROJECT.uuId', 'eq', project_uuid]]

"""
### Filtering by Update Datetime

If you want to retrieve tasks updated after a certain datetime, you can include
a filter based on the `updateTime` field.
"""

from projectal.api import timestamp_from_datetime

# Define the datetime string
update_datetime_str = '2023-01-01 00:00'

# Convert to timestamp
update_timestamp = timestamp_from_datetime(update_datetime_str)

# Add to the filter
filter.append(['TASK.updateTime', 'gte', update_timestamp])

"""
### Complete Query
"""

# Combine the filters
filter = [
    '_and_',
    [
        ['TASK.PROJECT.uuId', 'eq', project_uuid],
        ['TASK.updateTime', 'gte', update_timestamp],
    ]
]

"""
---
"""

"""
## Working with Linked Entities
"""

"""
### Understanding Linked Data Returned

When you request linked entities using the `links` parameter:

- **Full Objects**: The API returns full entity objects for the linked
   entities, not just their UUIDs.
- **Linked Data in Task**: The linked entities are accessible via specific keys
   in the task object, e.g., `task['staffList']` and `task['taskList']` (for
   predecessors).
"""

"""
### Retrieving Specific Fields from Linked Entities

If you only want specific fields (e.g., name and UUID) from linked entities,
you need to customize your query.
"""

"""
#### Customizing the Query Select Fields

The `Task.query()` method allows you to specify the `select` parameter to control
which fields are retrieved.
"""

# Define the fields to select for the task
task_fields = [
    ['TASK.uuId'],
    ['TASK.name'],
    ['TASK.updateTime'],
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
select_fields = task_fields + staff_fields + predecessor_fields

"""
#### Adjusting the Query Payload
"""

# Build the query payload
payload = {
    'name': 'Retrieve Tasks with Links',
    'type': 'msql',
    'select': select_fields,
    'filter': filter,
    'start': 0,
    'limit': -1,
}

"""
#### Executing the Query
"""

# Execute the query
results = projectal.api.query(payload)

"""
#### Processing the Results

Since we're customizing the fields, the results will be a list of lists, each
inner list containing the selected fields in order.

Example:
"""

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
---
"""

"""
## Optimizing Data Retrieval
"""

"""
### Avoiding Duplicate Fetches

When multiple tasks are linked to the same staff or predecessor tasks, you may
receive duplicate data. To optimize:

- **Use Sets or Dictionaries**: Store linked entities in a dictionary keyed by
   their UUIDs to avoid duplicates.
- **Process Data Locally**: After fetching, process the results to build a
   unique set of staff and predecessor tasks.
"""

"""
### Reusing Instances of Linked Entities

The client library does not automatically reuse instances of linked entities. Each
task's linked entities are separate instances. To reuse instances:

- **Create a UUID-to-Entity Map**: Build a mapping of UUIDs to entity instances.
- **Replace Duplicates**: When processing tasks, replace duplicate linked
   entities with references to the shared instance.
"""

"""
---
"""

"""
## Constructing Custom Queries with `api.post()`
"""

"""
### Building a Custom Query Payload

If you prefer to construct the payload manually using `api.post()`, you can do
so.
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
- **Add Predecessor and Successor Relationships**: For each task, add
   references to its predecessors and successors.
- **Add Staff Assignments**: Link staff to tasks, ensuring staff instances are
   unique.
"""

"""
#### Example Processing
"""

tasks = {}
staff_map = {}
predecessor_map = {}

for row in results:
    # Extract fields as before
    task_uuid = row[0]
    task_name = row[1]
    task_update_time = row[2]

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

"""
---
"""

"""
## Complete Sample Script

Below is a complete script that demonstrates how to retrieve tasks with their staff
assignments and predecessor tasks, filtered by project ID and update datetime. It
includes detailed comments explaining each step.
"""

import projectal
from projectal.api import timestamp_from_datetime

# Set up API credentials
projectal.api_base = 'https://your-projectal-server.com'
projectal.api_username = 'your_username'
projectal.api_password = 'your_password'

# Verify connection
try:
    status = projectal.api.status()
    print('Connected to Projectal server:', status)
except projectal.errors.ProjectalException as e:
    print('Error connecting to Projectal server:', e)
    exit(1)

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

"""
# Optional: Fetch full staff details if needed
# Since we may have limited staff data, you can fetch full staff details using
# their UUIDs
"""

staff_ids = list(staff_map.keys())
if staff_ids:
    try:
        full_staff_list = projectal.Staff.get(staff_ids)
        # Update staff_map with full details
        for staff in full_staff_list:
            staff_map[staff['uuId']].update(staff)
    except projectal.errors.ProjectalException as e:
        print('Error fetching full staff details:', e)

"""
# Print out the tasks and their linked data
"""

for task in tasks.values():
    print(f"Task: {task['name']} (UUID: {task['uuId']})")
    print(f"  Updated At: {task['updateTime']}")
    # Staff assignments
    print("  Staff Assigned:")
    for staff in task['staff']:
        print(f"    - {staff.get('firstName', '')} {staff.get('lastName', '')} "
              f"(UUID: {staff['uuId']})")
    # Predecessor tasks
    print("  Predecessor Tasks:")
    for pred in task['predecessors']:
        print(f"    - {pred['name']} (UUID: {pred['uuId']})")
    print()  # Blank line for readability

"""
**Explanation:**

- **Setup**: We set up the API credentials and verify the connection.
- **Filter Construction**: We build a filter to select tasks under the specified
   project and updated after a certain datetime.
- **Select Fields**: We specify the fields to retrieve from tasks, staff, and
   predecessor tasks.
- **Query Execution**: We execute the query using `projectal.api.query(payload)`.
- **Result Processing**: We process the results to build dictionaries of tasks,
   staff, and predecessors, ensuring we avoid duplicates.
- **Optional Full Staff Details**: If needed, we fetch full staff details using
   their UUIDs.
- **Output**: We print out each task and its linked staff and predecessors.

## Conclusion

By customizing your queries and processing data locally, you can efficiently
retrieve tasks with their staff assignments and predecessor tasks from the
Projectal API. Using the client library's `api.query()` method allows you to
specify exactly which fields you need, reducing data transfer and processing
time.

**Key Takeaways:**

- **Use Filters and Select Fields**: Tailor your queries to retrieve only the
   data you need.
- **Process Results Locally**: Build data structures that suit your application's
   needs.
- **Optimize Data Retrieval**: Avoid duplicates and unnecessary data by reusing
   instances and fetching only required details.
- **Understand the Data Flow**: Knowing how the API returns linked data helps in
   designing efficient data processing.

Feel free to modify the sample script to fit your specific requirements or to
add additional functionality.

If you have further questions or need clarification on any part of this guide,
please don't hesitate to ask!
"""