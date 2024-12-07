import projectal
from projectal import Project, Task, Staff, Stage
from qshot.programs.projectal import bootstrap
##from projectal.entities.project import Project
##from projectal.entities.task import Task
##from projectal.entities.stage import Stage
##from projectal import Staff
##import qshot.programs.projectal.bootstrap as bs
##from qshot.programs.projectal.simple_model import PoTask, PoStaff, PoStage, PoProject # type: ignore
##stages = Stage.get(Stage.list())
####[st['name'] for st in stages]
##FULLGASS = bs.FULLGASS


def __sync_staff_users():
    # Get all staff
    staff = Staff.get(Staff.list())
    staff = sorted(staff, key=lambda x: x['name'])
    staff_by_identifer = {stf.uuId
    # Get Qshot sqlalchemy users
    from qshot.sql.model import User
    users = User.find()
    users_by_id = {u.id: u for u in users}


    for user in users:
        match: PoStaff = staff_by_identifer.get(str(user.id))
        if match and 3:
            user.pj   = match.uuId
            print(user, match)
    user.commit()


##
##from qshot.programs.projectal.simple_model import PoTask, PoStaff, PoStage, PoProject # type: ignore
##
### Get list of project ids
### Figuring out list() and get() here took a while
##project_ids: list[str] = Project.list()
##
### Use the `get()` method to expand into full Project objects
##projectlist: list[Project] = Project.get(project_ids)


## Get tasks with project FULLGASS AND links to staff and predecessors
tasks = Task.query(
	filter=[["TASK.projectRef", "eq", bootstrap.FULLGASS]],
	links=['staff', 'predecessor_task', 'stage']
)


tasks[0]

from qshot.programs.projectal import simple_model
BOOGERS = simple_model.process_task_query_result(tasks)
BOOGERS.print_task_hierarchy()

tasksWithChildren  = [t for t in BOOGERS.tasks.values() if t.childTasks]
tasksWithStaff  = [t for t in BOOGERS.tasks.values() if t.staffList]
# `match`: Find entities where `field`=`term` (exact match), optionally expanding the results with `links`.
##tasks = Task.match('holder', FULLGASS)

# To query tasks directly by `projectRef` (or any other field), use the `query` method in the `Task` class:

# Example: Query tasks with specific `projectRef`, limit, and offset
tasks = Task.query(
    filter=[["TASK.projectRef", "eq", FULLGASS]],
)
for t in tasks:
    print(t['name'], t)
alltasks = {t['fullPath']: t for t in tasks}

# Thse Entity objects seem like a lot of hassle. Let\s try directly with the api

from projectal import api



# Constructing a payload for querying specific columns
payload = {
    "name": "Query Example",
    "type": "msql",  # The type of query, which is usually `msql` for these operations.
    #"start": 0,      # Optional offset (pagination start index).
    #"limit": 10,     # Optional limit to the number of results.
    "select": [      # Specifying which columns to include in the response.
        ["TASK.name"],
        ["TASK.startTime"],
        ["TASK.duration"]
    ],
    "filter": [      # Any filters or conditions for the query.
        ["TASK.projectRef", "eq", bs.FULLGASS]
    ]
}

# Make the query to the API using the constructed payload
response = api.query(payload)

# The response will contain only the specified columns.




import projectal.api as pjapi
pjapi.post('/api/task/get', [{'uuId': 'b2c17451-30c4-43cf-a0af-21427c5d25b8'}])


# task.query() doesnt take start and offset params, even though they are actually hard
# coded in the actual request ithat is sent
# To include a limit and offset, add "start" and "limit" keys to the payload
# NO! bad idea! query() doesnt
tasks = Task.query(
    filter=[["TASK.projectRef", "eq", FULLGASS]],
    #links=None,
    #start=0,  # offset
    #limit=10  # limit
)
{'uuId': '860513e3-d965-4d26-9aa4-d73c72560429',
  'name': 'In Progress',
  'color': '#29b6f6',
  'description': 'Qtask: ',
  'identifier': 'ip'}
# To filter by other columns, adjust the `filter` argument accordingly. For example:

tasks = Task.query(
    filter=[
        ["TASK.projectRef", "eq", "<PROJECT_UUID>"],
        ["TASK.name", "eq", "Task Name"]
    ],
    links=None
)

from projectal import User

# Define user data
user_data = {
    'username': 'jdoe',
    'email': 'jdoe@example.com',
    'firstName': 'John',
    'lastName': 'Doe',
    # Include any other required fields
}

# Create the user
try:
    new_user = User.create(user_data)
    print('User created:', new_user)
except projectal.errors.ProjectalException as e:
    print('Error creating user:', e)

"""
**Data Flow:**

1. **Prepare Data:** Create a dictionary with user attributes.
2. **Create Request:** The `create()` method constructs a payload and sends a POST request to `/api/user/add`.
3. **Server Processing:** The Projectal server processes the request, creates the user, and returns a response with the new user's data.
4. **Process Response:** The client library wraps the response into a `User` entity instance.
"""

"""
#### Creating Multiple Users
"""

users_data = [
    {
        'username': 'billy',
        'email': 'billy.boing@qvisten.no',
        'firstName': 'Billy',
        'lastName': 'Boing',
    },
    {
        'username': 'benny',
        'email': 'benny.bazooka@qvisten.no',
        'firstName': 'Benny',
        'lastName': 'Bazooka',
    },
    # Add more users as needed
]

# Create multiple users
try:
    new_users = User.create(users_data)
    print('Users created:', new_users)
except projectal.errors.ProjectalException as e:
    print('Error creating users:', e)

"""
**Data Flow:**

- Similar to single user creation, but the payload contains a list of user dictionaries.
"""

"""
### Creating Tasks

Tasks are typically created under a project or another task (as subtasks).

#### Creating a Task Under a Project
"""

from projectal import Task

# Replace with your project UUID
project_uuid = 'your-project-uuid'

# Define task data
task_data = {
    'name': 'Develop Feature X',
    'description': 'Implement the new feature according to specifications.',
    'startTime': projectal.api.timestamp_from_date('2023-01-15'),
    'closeTime': projectal.api.timestamp_from_date('2023-02-15'),
    'duration': 160,  # Duration in hours
    # Include any other required fields
}

# Create the task under the project
try:
    new_task = Task.create(project_uuid, task_data)
    print('Task created:', new_task)
except projectal.errors.ProjectalException as e:
    print('Error creating task:', e)

"""
**Data Flow:**

1. **Prepare Data:** Include task attributes and convert dates to timestamps.
2. **Create Request:** `Task.create()` constructs a payload and sends a POST request to `/api/task/add?holder=project_uuid`.
3. **Server Processing:** The server creates the task under the specified project.
4. **Process Response:** The response is converted into a `Task` entity instance.
"""

"""
#### Creating a Subtask Under a Task
"""

# Replace with your parent task UUID
parent_task_uuid = 'your-parent-task-uuid'

# Define subtask data
subtask_data = {
    'name': 'Design Database Schema',
    'description': 'Create the database schema for the feature.',
    'startTime': projectal.api.timestamp_from_date('2023-01-16'),
    'closeTime': projectal.api.timestamp_from_date('2023-01-22'),
    'duration': 40,  # Duration in hours
    # Include any other required fields
    'parent': parent_task_uuid  # Specify the parent task
}

# Create the subtask under the parent task
try:
    new_subtask = Task.create(parent_task_uuid, subtask_data)
    print('Subtask created:', new_subtask)
except projectal.errors.ProjectalException as e:
    print('Error creating subtask:', e)

"""
**Note:** When creating a subtask, ensure the `parent` field is set to the parent task's UUID.

### Linking Entities Together

Entities can be linked using the methods provided by linker classes. Below are detailed examples of linking different entities.

#### Linking a Staff Member to a Task

Assuming you have a `Staff` entity representing a staff member.



**Step 1: Get the Task and Staff Entities**
"""

from projectal import Task, Staff

# Get the task
task_uuid = 'your-task-uuid'
task = Task.get(task_uuid)

# Get the staff member
staff_uuid = 'your-staff-uuid'
staff = Staff.get(staff_uuid)

"""
**Step 2: Prepare the Staff Object with Required Link Data**

The `resourceLink` data may include utilization, allocation dates, etc.
"""

# Prepare the staff object with required link data
staff['resourceLink'] = {
    'utilization': 0.8,  # 80% utilization
    'allocationStart': projectal.api.timestamp_from_date('2023-01-15'),
    'allocationEnd': projectal.api.timestamp_from_date('2023-02-15'),
}

"""
**Step 3: Link the Staff to the Task**
"""

try:
    # Link the staff to the task
    task.link_staff(staff)
    print('Staff linked to task.')
except projectal.errors.ProjectalException as e:
    print('Error linking staff to task:', e)

"""
**Data Flow:**

1. **Prepare Link Data:** Add `resourceLink` to the staff entity.
2. **Create Payload:** `link_staff()` constructs a payload containing the task UUID and the staff data.
3. **Send Request:** Sends a POST request to `/api/task/link/staff/add`.
4. **Server Processing:** The server links the staff to the task.
5. **Update Local Entity:** The task's `staffList` is updated to include the new link.

#### Linking a Skill to a Task

**Step 1: Get or Create the Skill Entity**
"""

from projectal import Skill

# Try to find the skill by name
skill_name = 'Python Programming'
skills = Skill.match('name', skill_name)

if skills:
    skill = skills[0]
else:
    # Create the skill if it doesn't exist
    skill_data = {'name': skill_name}
    skill = Skill.create(skill_data)

"""
**Step 2: Prepare the Skill Object with Required Link Data**
"""

# Prepare the skill object with required link data
skill['skillLink'] = {
    'required': True,
    'level': 'Expert',
}

"""
**Step 3: Link the Skill to the Task**
"""

try:
    # Link the skill to the task
    task.link_skill(skill)
    print('Skill linked to task.')
except projectal.errors.ProjectalException as e:
    print('Error linking skill to task:', e)

"""
**Data Flow:**

- Similar to staff linking, but uses the `skillLink` data and sends the request to `/api/task/link/skill/add`.
"""

"""
#### Linking Tasks Together (Predecessor and Successor)

**Step 1: Get the Tasks**
"""

# Get the current task
current_task_uuid = 'your-current-task-uuid'
current_task = Task.get(current_task_uuid)

# Get the predecessor task
predecessor_task_uuid = 'predecessor-task-uuid'
predecessor_task = Task.get(predecessor_task_uuid)

"""
**Step 2: Prepare the Predecessor Task with Plan Link Data**
"""

# Prepare the predecessor task with planLink data
predecessor_task['planLink'] = {
    'type': 'FinishToStart',  # Dependency type
    'offset': 0,  # Time offset between tasks
}

"""
**Step 3: Link the Predecessor Task**
"""

try:
    # Link the predecessor task to the current task
    current_task.link_predecessor_task(predecessor_task)
    print('Predecessor task linked.')
except projectal.errors.ProjectalException as e:
    print('Error linking predecessor task:', e)

"""
**Data Flow:**

- The `link_predecessor_task()` method constructs a payload and sends a POST request to `/api/task/plan/task/add`.

#### Linking a File to a Task

**Step 1: Upload a File**

Assuming you have a file to upload.
"""

from projectal import StorageFile

# Define the file path and name
file_path = '/path/to/your/file.pdf'
file_name = 'Specification Document.pdf'

# Read the file content
with open(file_path, 'rb') as f:
    file_content = f.read()

# Create the StorageFile entity
file_data = {
    'name': file_name,
    # Include any other required fields
}

# Upload the file
try:
    new_file = StorageFile.create(file_data, file_content)
    print('File uploaded:', new_file)
except projectal.errors.ProjectalException as e:
    print('Error uploading file:', e)

"""
**Step 2: Link the File to the Task**
"""

try:
    # Link the file to the task
    task.link_file(new_file)
    print('File linked to task.')
except projectal.errors.ProjectalException as e:
    print('Error linking file to task:', e)

"""
### Updating Entities

To update an entity, modify its attributes and call `save()` or `update()`.

**Example: Updating a Task's Description**
"""

# Modify task attributes
task['description'] = 'Updated description with more details.'

# Save changes
try:
    task.save()
    print('Task updated.')
except projectal.errors.ProjectalException as e:
    print('Error updating task:', e)

"""
**Data Flow:**

1. **Detect Changes:** The `Entity` class tracks changes to fields.
2. **Create Payload:** Only changed fields are included in the payload.
3. **Send Request:** A PUT request is sent to `/api/task/update` with the changes.
4. **Server Processing:** The server updates the task.
5. **Update Local Entity:** The local `__old` state is updated to match the current state.
"""

"""
### Deleting Entities

**Example: Deleting a Task**
"""

try:
    # Delete the task
    Task.delete(task)
    print('Task deleted.')
except projectal.errors.ProjectalException as e:
    print('Error deleting task:', e)

"""
**Data Flow:**

- A DELETE request is sent to `/api/task/delete` with the task's UUID.
"""

"""
### Querying Entities

You can query entities based on specific criteria using the query methods provided by the `Entity` class.

#### Finding Tasks by Exact Match
"""

# Find tasks with the exact name
tasks = Task.match('name', 'Develop Feature X')

print('Tasks found:')
for t in tasks:
    print(f"- {t['name']} (UUID: {t['uuId']})")

"""
#### Searching Tasks by Term
"""

# Search tasks containing 'feature' in the description (case-insensitive)
tasks = Task.search(['description'], 'feature', case_sensitive=False)

print('Tasks found:')
for t in tasks:
    print(f"- {t['name']} (UUID: {t['uuId']})")

"""
#### Advanced Query with Filters
"""

# Define a complex filter
filter = [
    '_and_',
    [
        ['TASK.name', 'regex', '(?i).*feature.*'],
        ['TASK.startTime', 'gte', projectal.api.timestamp_from_date('2023-01-01')],
        ['TASK.closeTime', 'lte', projectal.api.timestamp_from_date('2023-12-31')],
    ],
]

# Run the query
tasks = Task.query(filter)

print('Tasks found:')
for t in tasks:
    print(f"- {t['name']} (UUID: {t['uuId']})")

"""
### Fetching Entities with Links

Fetching an entity along with its linked entities can reduce the number of API calls.

**Example: Fetching a Task with Linked Staff and Skills**
"""

# Get the task with linked staff and skills
task = Task.get(task_uuid, links=['staff', 'skill'])

# Access linked staff
staff_list = task.get('staffList', [])

print('Linked Staff:')
for staff in staff_list:
    print(f"- {staff['firstName']} {staff['lastName']} (UUID: {staff['uuId']})")

# Access linked skills
skill_list = task.get('skillList', [])

print('Linked Skills:')
for skill in skill_list:
    print(f"- {skill['name']} (UUID: {skill['uuId']})")

"""
**Data Flow:**

- The `get()` method sends a POST request to `/api/task/get?links=staff,skill`.
- The server returns the task data along with the linked staff and skills.
- The client library converts linked entities into their respective classes (`Staff`, `Skill`).

## Data Flow in Detail

Understanding how data flows between REST calls and entities helps in debugging and optimizing your application.

### Entity Creation

**Process:**

1. **Preparation:**
   - You create a dictionary representing the entity data.
   - For linked entities, ensure required link data is included.

2. **API Request:**
   - The `create()` method sends a POST request to the appropriate endpoint (`/api/<entity>/add`).
   - The payload contains the entity data (minus any link data, which is handled separately).

3. **Server Response:**
   - The server processes the request, creates the entity, and returns a response containing the new entity data, including a UUID.

4. **Entity Instantiation:**
   - The client library wraps the response data into an `Entity` subclass instance.
   - The instance's internal `__old` state is set to the initial data.

**Example:**
"""

# Create a new project
from projectal import Project

project_data = {
    'name': 'New Project',
    'description': 'A description of the new project.',
    # Include any other required fields
}

new_project = Project.create(project_data)

"""
**Data Flow Diagram:**


"""

"""
### Entity Retrieval

**Process:**

1. **API Request:**
   - The `get()` method sends a POST request to `/api/<entity>/get`.
   - The payload contains the UUID(s) of the entities to retrieve.
   - If `links` are specified, they are included as query parameters.

2. **Server Response:**
   - The server returns the requested entity data, optionally including linked entities.

3. **Entity Instantiation:**
   - The client library wraps the data into `Entity` instances.
   - Linked entities are also wrapped into their respective classes.

**Example:**
"""

task = Task.get(task_uuid, links=['staff', 'skill'])

"""
### Entity Update

**Process:**

1. **Change Tracking:**
   - The `Entity` class tracks changes to fields and links.

2. **API Request:**
   - When `save()` or `update()` is called, the client library constructs a payload containing only changed fields.
   - A PUT request is sent to `/api/<entity>/update`.

3. **Link Updates:**
   - If links have changed, additional requests are made to link or unlink entities.
   - These may be batched using composite requests.

4. **Server Response:**
   - The server updates the entity and returns a success status.

5. **State Update:**
   - The entity's `__old` state is updated to match the current state.

**Example:**
"""

# Modify and save the task
task['priority'] = 'High'
task.save()

"""
### Linking Entities

**Process:**

1. **Preparation:**
   - Add any required link data to the linked entity.

2. **API Request:**
   - The link method constructs a payload containing the source entity UUID and the linked entity data.
   - A POST request is sent to `/api/<entity>/link/<linked_entity>/add`.

3. **Server Response:**
   - The server processes the link and returns a success status.

4. **State Update:**
   - The source entity's linked list (e.g., `staffList`) is updated to include the new link.
   - The entity's `__old` state is updated accordingly.

**Example:**
"""

try:
    task.link_staff(staff)
except projectal.errors.ProjectalException as e:
    print('Error:', e)

"""
### Error Handling

**Process:**

- If the server returns an error (non-200 status code), the client library raises a `ProjectalException`.
- Exception messages include details about the error for debugging.

**Example:**
"""

try:
    task.link_staff(staff)
except projectal.errors.ProjectalException as e:
    print('Error:', e)

"""
---
"""

"""
## Best Practices

- **Batch Operations:**
  - Use batch creation or updates to minimize API calls.
  - The `create()` and `update()` methods support lists of entities.

- **Link Data Requirements:**
  - Ensure linked entities include required link data (e.g., `resourceLink`, `skillLink`).
  - Consult the API documentation for required fields.

- **Fetching with Links:**
  - When working with linked entities, fetch the primary entity with the necessary links to reduce API calls.
  - Use the `links` parameter in the `get()` method.

- **Change Tracking:**
  - Use the `changes()` method to inspect changes before saving.
  - This helps in debugging and ensuring only intended changes are saved.

- **Exception Handling:**
  - Wrap API calls in try-except blocks to handle `ProjectalException`.
  - Log or display error messages to assist with troubleshooting.

- **Performance Optimization:**
  - Use the `batch_linking` parameter in `create()` and `update()` to control batching of link updates.
  - For large datasets, adjust `projectal.chunk_size_read` and `projectal.chunk_size_write` to optimize chunk sizes.

- **Data Validation:**
  - Validate entity data before making API calls to prevent server-side errors.
  - Use helper functions to convert dates and times (e.g., `timestamp_from_date()`).

---
"""

"""
## Conclusion

The provided Python modules offer a comprehensive and efficient way to interact with the Projectal server API. By leveraging the `Entity` class and its subclasses, you can perform CRUD operations, manage links between entities, and handle complex data flows with ease.

Understanding the detailed data flow and methods available allows you to build robust applications that integrate seamlessly with Projectal. Always refer to the official API documentation for entity-specific requirements and additional functionalities.

If you have any further questions or need more examples on specific functionalities, feel free to ask!

### Entity Retrieval

**Process:**

1. **API Request:**
   - The `get()` method sends a POST request to `/api/<entity>/get`.
   - The payload contains the UUID(s) of the entities to retrieve.
   - If `links` are specified, they are included as query parameters.

2. **Server Response:**
   - The server returns the requested entity data, optionally including linked entities.

3. **Entity Instantiation:**
   - The client library wraps the data into `Entity` instances.
   - Linked entities are also wrapped into their respective classes.

**Example:**
"""

task = Task.get(task_uuid, links=['staff', 'skill'])

"""
### Entity Update

**Process:**

1. **Change Tracking:**
   - The `Entity` class tracks changes to fields and links.

2. **API Request:**
   - When `save()` or `update()` is called, the client library constructs a payload containing only changed fields.
   - A PUT request is sent to `/api/<entity>/update`.

3. **Link Updates:**
   - If links have changed, additional requests are made to link or unlink entities.
   - These may be batched using composite requests.

4. **Server Response:**
   - The server updates the entity and returns a success status.

5. **State Update:**
   - The entity's `__old` state is updated to match the current state.

**Example:**
"""

# Modify and save the task
task['priority'] = 'High'
task.save()

"""
### Linking Entities

**Process:**

1. **Preparation:**
   - Add any required link data to the linked entity.

2. **API Request:**
   - The link method constructs a payload containing the source entity UUID and the linked entity data.
   - A POST request is sent to `/api/<entity>/link/<linked_entity>/add`.

3. **Server Response:**
   - The server processes the link and returns a success status.

4. **State Update:**
   - The source entity's linked list (e.g., `staffList`) is updated to include the new link.
   - The entity's `__old` state is updated accordingly.

**Example:**
"""

try:
    task.link_staff(staff)
except projectal.errors.ProjectalException as e:
    print('Error:', e)

"""
### Error Handling

**Process:**

- If the server returns an error (non-200 status code), the client library raises a `ProjectalException`.
- Exception messages include details about the error for debugging.

**Example:**
"""

try:
    task.link_staff(staff)
except projectal.errors.ProjectalException as e:
    print('Error:', e)

"""
---
"""

"""
## Best Practices

- **Batch Operations:**
  - Use batch creation or updates to minimize API calls.
  - The `create()` and `update()` methods support lists of entities.

- **Link Data Requirements:**
  - Ensure linked entities include required link data (e.g., `resourceLink`, `skillLink`).
  - Consult the API documentation for required fields.

- **Fetching with Links:**
  - When working with linked entities, fetch the primary entity with the necessary links to reduce API calls.
  - Use the `links` parameter in the `get()` method.

- **Change Tracking:**
  - Use the `changes()` method to inspect changes before saving.
  - This helps in debugging and ensuring only intended changes are saved.

- **Exception Handling:**
  - Wrap API calls in try-except blocks to handle `ProjectalException`.
  - Log or display error messages to assist with troubleshooting.

- **Performance Optimization:**
  - Use the `batch_linking` parameter in `create()` and `update()` to control batching of link updates.
  - For large datasets, adjust `projectal.chunk_size_read` and `projectal.chunk_size_write` to optimize chunk sizes.

- **Data Validation:**
  - Validate entity data before making API calls to prevent server-side errors.
  - Use helper functions to convert dates and times (e.g., `timestamp_from_date()`).

---
"""
