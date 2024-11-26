***
"""
Simplified Classes for somne Projectal data types. The original
classes have so much noise it's hard to read the contenst of eachinstance.
- Adds datetime versions of timestamp columns

- **Linked Entities**:
  - **Staff**: Processes `staffList` from the data.
    - Checks if the staff member already exists in `AllBoogers`.
    - If not, creates a new `PoStaff` instance and adds it to `AllBoogers`.
    - Adds the staff instance to `self.staffList`.
  - **Predecessor Tasks** (`taskList`):
    - Similar to staff processing.
    - Recursively processes linked tasks, ensuring no duplication.
- **Repr Method**: Provides a readable string representation for debugging.


### AllBoogers Class

- **Purpose**: Stores all instances of tasks, staff, and projects, keyed by their `uuId`.
- **Methods**:
  - `add_task()`, `add_staff()`, `add_project()`: Add entities to the respective dictionaries.
  - `task()`, `staff()`, `project()`: Retrieve entities by `uuId`.
  - `filter_tasks()`: Filters tasks based on provided keyword arguments.
    - Iterates over all tasks and checks if they match all provided criteria.
- **Repr Method**: Provides a summary of the stored entities for debugging.

### Processing Task Query Results

- **Function**: `process_task_query_result(task_query_result)`
  - **Purpose**: Processes a list of task data dictionaries and populates the `AllBoogers` instance.
  - **Logic**:
    - Iterates over each task data in the query result.
    - Checks if the task already exists in `AllBoogers` to avoid duplication.
    - Creates a new `PoTask` instance and adds it to `AllBoogers`.
    - The `PoTask` initialization handles linked staff and tasks.


## Handling Duplicates and Reusing Instances

- **Avoiding Duplicates**: Before creating a new instance of `PoTask`
   or `PoStaff`, the code checks if an instance with the same `uuId`
  already exists in `AllBoogers`.
- **Reusing Instances**: If an instance already exists, it is reused, ensuring that
   entities like staff members linked to multiple tasks are represented by the same object.
- **Recursion and Cyclic Dependencies**: The code handles recursive relationships
   by checking for existing instances before creating new ones. This prevents
  infinite recursion in the case of cyclic dependencies.

## Converting Timestamps to Datetime

- **Conversion**: The `startTime` and `closeTime` fields are converted from milliseconds since epoch to `datetime` objects for easier handling.
- **Optional Fields**: The conversion is conditional, checking if the timestamps are present.

## Filtering Tasks

- **Method**: `filter_tasks(**kwargs)`
- **Usage**:
  - Accepts keyword arguments corresponding to task attributes.
  - Returns a list of tasks that match all provided criteria.
- **Example**:
  ```python
  tasks_with_name = all_boogers.filter_tasks(name='Lighting')
  ```

## Important Considerations

- **Data Integrity**: The code assumes that the input data is well-formed.
  Additional validation can be added as needed.
- **Performance**: For large datasets, consider optimizing the code
  (e.g., using more efficient data structures or algorithms).
- **Extensibility**: Additional fields and methods can be added
   to the classes to suit specific requirements.

"""
from __future__ import annotations

from datetime import datetime
from typing import List, Dict, Any, Optional
from projectal import Project, Task, Staff, Stage

class PoStaff(object):
    """Simplified Staff class containing relevant staff data. """

    def __init__(self, data: Dict[str, Any]):
        """ sample data:
        {'uuId': 'bd8d7c9f-47ac-4e95-8865-4246dbec4bf8', 'name': 'David Beer', 'email': 'david.beer@qvisten.no',
        'firstName': 'David', 'lastName': 'Beer', 'staffType': 'Full Time', 'position': 'Animator',
        'payFrequency': 'Monthly', 'payAmount': 0.0, 'payCurrency': 'NOK',
        'startDate': '1970-01-01', 'endDate': '2050-12-31', 'genericStaff': False, 'resourceQuota': 1, 'resourceLink': {}, 'phones': [], 'websites': [], 'socials': [], 'identifier': '913', '_unknown': {'color': '#fff45d'}}

        """
        self.sourcedata: Staff = data
        data = data.copy()
        self.uuId: str = data.pop('uuId', '')
        self.name: str = data.pop('name', '')
        self.email: str = data.pop('email', '')
        self.firstName: str = data.pop('firstName', '')
        self.lastName: str = data.pop('lastName', '')
        self.avatarRef: str = data.pop('avatarRef', '')
        self.bannerRef: str = data.pop('bannerRef', '')
        self.staffType: str = data.pop('staffType', '')
        self.position: str = data.pop('position', '')
        self.payFrequency: str = data.pop('payFrequency', '')
        self.payAmount: float = data.pop('payAmount', 0.0)
        self.payCurrency: str = data.pop('payCurrency', '')
        self.startDate: str = data.pop('startDate', '')
        self.endDate: str = data.pop('endDate', '')
        self.genericStaff: bool = data.pop('genericStaff', False)
        self.resourceQuota: int = data.pop('resourceQuota', 0)
        self.resourceLink: Dict[str, Any] = data.pop('resourceLink', {})
        self.phones: List[Dict[str, Any]] = data.pop('phones', [])
        self.websites: List[Any] = data.pop('websites', [])
        self.socials: List[Any] = data.pop('socials', [])
        self.identifier: str = data.pop('identifier', '')

        self._unknown = data
        # Additional fields can be added as needed

    def __repr__(self):
        return f"PoStaff('{self.name}' {self.identifier})"

    @classmethod
    def get_all(cls):
        entities = Staff.get(Staff.list())
        entities = sorted(entities, key=lambda x: x['name'])
        return list(map(cls, entities))

from qshot.apps.qrectal.cache import STAGES, PoStage

class PoTask:
    """Simplified Task class containing relevant task data."""

    def __init__(self, data: Dict[str, Any], all_boogers: 'AllBoogers'):
        self.uuId: str = data.get('uuId', '')
        self.name: str =data.get('name', '')
        self.color: str = data.get('color', '')
        self.startTime: Optional[int] = data.get('startTime')
        self.closeTime: Optional[int] = data.get('closeTime')
        self.duration: int = data.get('duration', 0)
        self.durationAUM: str = data.get('durationAUM', '')
        self.progress: float = data.get('progress', 0.0)
        self.taskType: str = data.get('taskType', '')
        self.templateRef: str = data.get('templateRef', '')
        self.estimatedTimeToComplete: int = data.get('estimatedTimeToComplete', 0)
        self.fixedDuration: int = data.get('fixedDuration', 0)
        self.estimatedDuration: int = data.get('estimatedDuration', 0)
        self.actualDuration: int = data.get('actualDuration', 0)
        self.plannedProgress: float = data.get('plannedProgress', 0.0)

        self.fullPath: str = data.get('fullPath', '')
        self.fullPathStr: str = self.fullPath.replace('\n', '--')

        self.autoScheduling: bool = data.get('autoScheduling', False)
        self.lockDuration: bool = data.get('lockDuration', False)
        self.order: int = data.get('order', 0)
        self.constraint: str = data.get('constraintType', '')
        self.projectRef: str = data.get('projectRef', '')
        self.parent: str = data.get('parent', '')
        self.totalFixedDuration: int = data.get('totalFixedDuration', 0)
        if data.get('stage'):
            self.stage: PoStage = STAGES.get(data['stage']['uuId'], data['stage'])
        else:
            self.stage = ''
        self.childTasks: List[PoTask] = []
##        if data.get('stage'):
##            self.stage:PoStage = STAGES.get(data['stage']['uuId'], data['stage'])
##        else:PoStage
##            self.stage = ''
##        data.get('stage', None)
        self._sourceData = data

        # Convert timestamps to datetime objects if present
        self.startDateTime: Optional[datetime] = (
            datetime.fromtimestamp(self.startTime / 1000) if self.startTime else None
        )
        self.closeDateTime: Optional[datetime] = (
            datetime.fromtimestamp(self.closeTime / 1000) if self.closeTime else None
        )

        self.staffList: List[PoStaff] = []
        staff_data_list = data.get('staffList', [])
        for staff_data in staff_data_list:
            staff_uuId = staff_data.get('uuId')
            if staff_uuId in all_boogers.staffs:
                staff = all_boogers.staffs[staff_uuId]
            else:
                staff = PoStaff(staff_data)
                all_boogers.add_staff(staff)
            self.staffList.append(staff)

        self.taskList: List['PoTask'] = []
        task_data_list = data.get('taskList', [])
        for task_data in task_data_list:
            task_uuId = task_data.get('uuId')
            if task_uuId in all_boogers.tasks:
                task = all_boogers.tasks[task_uuId]
            else:
                task = PoTask(task_data, all_boogers)
                all_boogers.add_task(task)
            self.taskList.append(task)

    def __repr__(self):
        return (
            f"PoTask({self.fullPathStr},"
            f" name: {self.name},"
            f" stage: {self.stage.name if self.stage else ''},"
            f" staff: {[st.name for st in self.staffList]})"
            f" children: {[t.name for t in self.childTasks]})"
        )

    def print_children(self):
        # print childTasks recursively
        for t in self.childTasks:
            print(t)
            t.print_children()

class PoProject:
    """Simplified Project class containing relevant project data."""

    def __init__(self, data: Dict[str, Any]):
        self.uuId: str = data.pop('uuId', '')
        self.name: str = data.pop('name', '')
        self.durationUnit: str = data.pop('durationUnit', '')
        self.duration: int = data.pop('duration', 0)
        self.durationAUM: str = data.pop('durationAUM', '')
        self.progress: float = data.pop('progress', 0.0)
        self.taskType: str = data.pop('taskType', '')
        self.description: str = data.pop('description', '')
        self.currencyCode: str = data.pop('currencyCode', '')
        self.actualCost: float = data.pop('actualCost', 0.0)
        self.actualCostNet: float = data.pop('actualCostNet', 0.0)
        self.estimatedCost: float = data.pop('estimatedCost', 0.0)
        self.estimatedCostNet: float = data.pop('estimatedCostNet', 0.0)
        self.estimatedTimeToComplete: int = data.pop('estimatedTimeToComplete', 0)
        self.plannedCost: float = data.pop('plannedCost', 0.0)
        self.plannedCostNet: float = data.pop('plannedCostNet', 0.0)
        self.fixedDuration: int = data.pop('fixedDuration', 0)
        self.estimatedDuration: int = data.pop('estimatedDuration', 0)
        self.actualDuration: int = data.pop('actualDuration', 0)
        self.plannedProgress: float = data.pop('plannedProgress', 0.0)
        self.scheduleMode: str = data.pop('scheduleMode', '')
        self.autoScheduling: bool = data.pop('autoScheduling', False)
        self.totalFixedDuration: int = data.pop('totalFixedDuration', 0)
        self.identifier: str = data.pop('identifier', '')
        self._unknown = data
        # Additional fields can be added as needed

    def __repr__(self):
        return f"PoProject(uuId='{self.uuId}', name='{self.name}')"

class AllBoogers:
    """Class containing all instances of tasks, staff, and projects, keyed by uuId."""

    def __init__(self):
        self.tasks: Dict[str, PoTask] = {}
        self.tasks_by_fullpath: Dict[str, 'PoTask'] = {}
        self.staffs: Dict[str, PoStaff] = {}
        self.staffs_by_name: Dict[str, PoStaff] = {}
        self.projects: Dict[str, PoProject] = {}


    def add_task(self, task: PoTask):
        self.tasks[task.uuId] = task
        assert task.fullPath not in self.tasks_by_fullpath
        self.tasks_by_fullpath[task.fullPath] = task

    def add_staff(self, staff: PoStaff):
        self.staffs[staff.uuId] = staff
        assert staff.name not in self.staffs_by_name

    def add_project(self, project: PoProject):
        self.projects[project.uuId] = project

    def filter_tasks(self, **kwargs) -> List[PoTask]:
        """
        Filter tasks based on provided keyword arguments.
        Returns a list of tasks matching all criteria.
        """
        result = []
        for task in self.tasks.values():
            match = True
            for key, value in kwargs.items():
                if hasattr(task, key):
                    if getattr(task, key) != value:
                        match = False
                        break
                else:
                    match = False
                    break
            if match:
                result.append(task)
        return result

    def task(self, uuId: str) -> Optional[PoTask]:
        """Get a task by its uuId."""
        return self.tasks.get(uuId)

    def staff(self, uuId: str) -> Optional[PoStaff]:
        """Get a staff member by their uuId."""
        return self.staffs.get(uuId)

    def project(self, uuId: str) -> Optional[PoProject]:
        """Get a project by its uuId."""
        return self.projects.get(uuId)

    def print_task_hierarchy(self):
        for task in sorted(self.tasks.values(), key=lambda t: t.fullPath):  # Assuming `self.tasks` is a list of all tasks
            print(f'{task.fullPathStr} ({task.name}) {task.stage}')
            #print('    parents:')
            #for parent in task.parents:  # Assuming `task.parents` is a list of parent tasks
            #    print(f'        {parent.name}  ({parent.fullPath})')
            #print('    children:')
            #for child in task.childTasks:  # Assuming `task.children` is a list of child tasks
            #    print(f'        {child.name}  ({child.fullPath})')
            #print('    staffList:')
            for staff_member in task.staffList:  # Assuming `task.staff` is a list of staff objects with a name attribute
                print(f'        {staff_member.name}')


    def __repr__(self):
        return f"AllBoogers(tasks={len(self.tasks)}, staffs={len(self.staffs)}, projects={len(self.projects)})"

def process_task_query_result(task_query_result: List[Dict[str, Any]]) -> AllBoogers:
    """
    Process the task query result and populate the AllBoogers instance.
    """
    all_boogers = AllBoogers()
    for task_data in task_query_result:
        task_uuId = task_data.get('uuId')
        if task_uuId in all_boogers.tasks:
            # Task already exists; skip to avoid duplication
            continue
        task = PoTask(task_data, all_boogers)
        all_boogers.add_task(task)

    # do a final pass where for all StaffList, we add the tasks they have to the staff object
    """for staff in all_boogers.staffs.values():
        staff.tasks = [
            all_boogers.tasks[task['uuId']]
            for task in task_query_result
            if staff.uuId in [staff['uuId'] for staff in task['staffList']]
        ]"""
    for staff in all_boogers.staffs.values():
        assigned_tasks = []

        for i, task in enumerate(task_query_result):
            task_staff_ids = []
            for staff_member in task['staffList']:
                try:
                    if staff_member:
                        task_staff_ids.append(staff_member['uuId'])
                except:
                    # whatev
                    pass
            if staff.uuId in task_staff_ids:
                task_obj = all_boogers.tasks[task['uuId']]
                assigned_tasks.append(task_obj)

        staff.tasks = assigned_tasks
##    for staff in all_boogers.staffs.values():
##        assigned_tasks = []
##
##        for task in task_query_result:
##            task_staff_ids = [staff_member['uuId'] for staff_member in task['staffList']]
##
##            if staff.uuId in task_staff_ids:
##                task_obj = all_boogers.tasks[task['uuId']]
##                assigned_tasks.append(task_obj)
##
##        staff.tasks = assigned_tasks

    # and the same with tasks - whenever a task has a taskList,
    # add the current task to the childTasks list of all members children in each task.taskList
    for task in all_boogers.tasks.values():
        for child_task in task.taskList:
            child_task.childTasks.append(task)
    return all_boogers



from qshot import Path
import pprint
class Cache(object):
    @classmethod
    def staff(cls, refresh=False) ->  list[PoStaff]:
        if refresh:
            from projectal import Staff
            entities = Staff.get(Staff.list())
            entities = sorted(entities, key=lambda x: x['name'])
            cachefile = Path(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\apps\projectal\cache\staff.py')
            cachefile.write('DATA = {\n%s\n}' % pprint.pformat(entities[1:-1]))
        from qshot.apps.qrectal.cache.staff import DATA
        return sorted(
            map(PoStaff, DATA), key=lambda x: x.name
        )



# Example usage:
if __name__ == "__main__":
    # Sample task data (simplified for demonstration)
    task_query_result = [
        {
            'uuId': 'task-1',
            'name': 'Task 1',
            'staffList': [
                {
                    'uuId': 'staff-1',
                    'name': 'John Doe',
                    'email': 'john.doe@example.com',
                    'firstName': 'John',
                    'lastName': 'Doe',
                }
            ],
            'taskList': [
                {
                    'uuId': 'task-2',
                    'name': 'Task 2',
                    'staffList': [],
                    'taskList': [],
                }
            ],
        },
        {
            'uuId': 'task-2',
            'name': 'Task 2',
            'staffList': [
                {
                    'uuId': 'staff-1',
                    'name': 'John Doe',
                    'email': 'john.doe@example.com',
                    'firstName': 'John',
                    'lastName': 'Doe',
                },
                {
                    'uuId': 'staff-2',
                    'name': 'Jane Smith',
                    'email': 'jane.smith@example.com',
                    'firstName': 'Jane',
                    'lastName': 'Smith',
                }
            ],
            'taskList': [],
        },
    ]

    # Process the task query result
    all_boogers = process_task_query_result(task_query_result)

    # Access tasks
    task1 = all_boogers.task('task-1')
    task2 = all_boogers.task('task-2')

    print(f"Task 1: {task1}")
    print(f"Task 1 Staff: {task1.staffList}")
    print(f"Task 1 Predecessors: {task1.taskList}")

    print(f"Task 2: {task2}")
    print(f"Task 2 Staff: {task2.staffList}")
    print(f"Task 2 Predecessors: {task2.taskList}")

    # Access staff
    staff1 = all_boogers.staff('staff-1')
    staff2 = all_boogers.staff('staff-2')

    print(f"Staff 1: {staff1}")
    print(f"Staff 2: {staff2}")

    # Filter tasks by name
    tasks_named_task2 = all_boogers.filter_tasks(name='Task 2')
    print(f"Tasks named 'Task 2': {tasks_named_task2}")
