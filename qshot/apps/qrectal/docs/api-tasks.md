# Detailed Guide with Sample Scripts: Retrieving Tasks with Staff Assignments and Predecessor Tasks

In this guide, we'll focus on how to retrieve a list of tasks from the Projectal API, including their staff assignments and predecessor tasks. We'll filter the tasks by a specific project ID and optionally by the latest update datetime. We'll also cover how to retrieve only specific fields (e.g., name and UUID) from linked entities.

**Contents:**

1. [Prerequisites](#prerequisites)
2. [Understanding the Data Flow](#understanding-the-data-flow)
3. [Retrieving Tasks with Linked Staff and Predecessors](#retrieving-tasks-with-linked-staff-and-predecessors)
   - [Fetching Tasks with Links](#fetching-tasks-with-links)
   - [Filtering by Project ID](#filtering-by-project-id)
   - [Filtering by Update Datetime](#filtering-by-update-datetime)
4. [Working with Linked Entities](#working-with-linked-entities)
   - [Understanding Linked Data Returned](#understanding-linked-data-returned)
   - [Retrieving Specific Fields from Linked Entities](#retrieving-specific-fields-from-linked-entities)
5. [Optimizing Data Retrieval](#optimizing-data-retrieval)
   - [Avoiding Duplicate Fetches](#avoiding-duplicate-fetches)
   - [Reusing Instances of Linked Entities](#reusing-instances-of-linked-entities)
6. [Constructing Custom Queries with `api.post()`](#constructing-custom-queries-with-apipost)
   - [Building a Custom Query Payload](#building-a-custom-query-payload)
   - [Processing Data Locally](#processing-data-locally)
7. [Complete Sample Script](#complete-sample-script)
8. [Conclusion](#conclusion)

---

## Prerequisites

Before we begin, ensure you have the following:

- **Projectal Client Library**: The Python client library provided in your code snippets.
- **Access Credentials**: API base URL, username, and password for your Projectal server.
- **Python Environment**: Python 3.x installed on your system.

**Setup:**

```python
import projectal

# Set the API base URL (replace with your Projectal server URL)
projectal.api_base = 'https://your-projectal-server.com'

# Set your API credentials
projectal.api_username = 'your_username'
projectal.api_password = 'your_password'

# Optional: Verify the connection
try:
    status = projectal.api.status()
    print('Connected to Projectal server:', status)
except projectal.errors.ProjectalException as e:
    print('Error connecting to Projectal server:', e)
```

---

## Understanding the Data Flow

When interacting with the Projectal API, the data flow involves:

- **API Requests**: Using the client library's methods to send requests to the server.
- **Entity Instances**: The server's responses are converted into `Entity` subclass instances (e.g., `Task`, `Staff`).
- **Linking**: Linked entities are included based on the `links` parameter in your requests.

Key considerations:

- **Linked Data**: When fetching tasks with links, the linked entities (e.g., staff, predecessors) are included in the response.
- **Data Duplication**: If the same staff member is linked to multiple tasks, you may receive multiple instances of that staff member unless optimized.
- **Partial Data Retrieval**: You can control which fields are retrieved by customizing your query.

---

## Retrieving Tasks with Linked Staff and Predecessors

### Fetching Tasks with Links

To retrieve tasks along with their linked staff and predecessor tasks, you can use the `links` parameter in the `get()` method.

```python
from projectal import Task

# Define the links to include
links = ['staff', 'predecessor_task']

# Fetch tasks with linked staff and predecessors
tasks = Task.get(task_ids, links=links)
```

### Filtering by Project ID

To filter tasks by a specific project ID, you can use the `Task.query()` method with a filter.

```python
# Define the project UUID to filter by
project_uuid = 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'

# Build the filter
filter = [['TASK.PROJECT.uuId', 'eq', project_uuid]]
```

### Filtering by Update Datetime

If you want to retrieve tasks updated after a certain datetime, you can include a filter based on the `updateTime` field.

```python
from projectal.api import timestamp_from_datetime

# Define the datetime string
update_datetime_str = '2023-01-01 00:00'

# Convert to timestamp
update_timestamp = timestamp_from_datetime(update_datetime_str)

# Add to the filter
filter.append(['TASK.updateTime', 'gte', update_timestamp])
```

### Complete Query

```python
# Combine the filters
filter = [
    '_and_',
    [
        ['TASK.PROJECT.uuId', 'eq', project_uuid],
        ['TASK.updateTime', 'gte', update_timestamp],
    ]
]
```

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

```python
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
```

#### Adjusting the Query Payload

```python
# Build the query payload
payload = {
    'name': 'Retrieve Tasks with Links',
    'type': 'msql',
    'select': select_fields,
    'filter': filter,
    'start': 0,
    'limit': -1,
}
```

#### Executing the Query

```python
# Execute the query
results = projectal.api.query(payload)
```

#### Processing the Results

Since we're customizing the fields, the results will be a list of lists, each inner list containing the selected fields in order.

Example:

```python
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
```

---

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

```python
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
```

### Processing Data Locally

After retrieving the data, you can:

- **Build Task Objects**: Create a dictionary of tasks.
- **Add Predecessor and Successor Relationships**: For each task, add references to its predecessors and successors.
- **Add Staff Assignments**: Link staff to tasks, ensuring staff instances are unique.

#### Example Processing

```python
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
```

---

## Complete Sample Script

Below is a complete script that demonstrates how to retrieve tasks with their staff assignments and predecessor tasks, filtered by project ID and update datetime. It includes detailed comments explaining each step.

```python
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
```

**Explanation:**

- **Setup**: We set up the API credentials and verify the connection.
- **Filter Construction**: We build a filter to select tasks under the specified project and updated after a certain datetime.
- **Select Fields**: We specify the fields to retrieve from tasks, staff, and predecessor tasks.
- **Query Execution**: We execute the query using `projectal.api.query(payload)`.
- **Result Processing**: We process the results to build dictionaries of tasks, staff, and predecessors, ensuring we avoid duplicates.
- **Optional Full Staff Details**: If needed, we fetch full staff details using their UUIDs.
- **Output**: We print out each task and its linked staff and predecessors.

---

## Conclusion

By customizing your queries and processing data locally, you can efficiently retrieve tasks with their staff assignments and predecessor tasks from the Projectal API. Using the client library's `api.query()` method allows you to specify exactly which fields you need, reducing data transfer and processing time.

**Key Takeaways:**

- **Use Filters and Select Fields**: Tailor your queries to retrieve only the data you need.
- **Process Results Locally**: Build data structures that suit your application's needs.
- **Optimize Data Retrieval**: Avoid duplicates and unnecessary data by reusing instances and fetching only required details.
- **Understand the Data Flow**: Knowing how the API returns linked data helps in designing efficient data processing.

Feel free to modify the sample script to fit your specific requirements or to add additional functionality.

If you have further questions or need clarification on any part of this guide, please don't hesitate to ask!