# Api Find

- [Api Find](#api-find)
  - [Using Test Database](#using-test-database)
  - [Finding stuff](#finding-stuff)
    - [find()](#find)
    - [find\_one()](#find_one)
    - [Filters](#filters)
    - [Filter examples](#filter-examples)
    - [Conditions dicts](#conditions-dicts)
  - [Example](#example)
  - [SqlAlchemy](#sqlalchemy)
  - [Raw SQL queries](#raw-sql-queries)
  - [Examples](#examples)
  - [Condensed Summary](#condensed-summary)
    - [Api summary](#api-summary)
    - [Schema](#schema)
    - [SqlAlchemy Summary](#sqlalchemy-summary)


**Note**

  - Qshot 3 (the one everytone is using these days) has two versions of the `api` - `qshot.api` and `qshot.api2`
  - Qshot 4 only has `qshot.api`, which is equivalent to `api2` in Qshot 3
  - All the `api.find()` stuff described here should work in either version - only relational queries are different in `api2`.

All examples here use `qshot.api` - replace with `qshot.api2` if needed in Qshot 3

## Using Test Database
Before trying out the examples in this tutorial, use either the test database or an in-memory SQLite session to avoid saving changes to the real database.

```python
import sys
sys.argv.append('-sqlite')
# or
sys.argv.append('-testdb')
```
Or simply:
```python
>>> from _qshot_bootstrap import setup_test_environment
>>> setup_test_environment(username='booboo')
Using test database -  sqlite:///:memory:
<User('booboo', id=1)
```
Which will set up an in-memory SqLite session and create a default user

More here: [Qshot Credentials Management](./balle.md)



## Finding stuff

### find()
`qshot.api.find()` is the main entry point for searching for stuff with Qshot's api. The api is a relatively user-friendly frontend to the database that hides most of the complexity of the database, and lets you search for data using a simple syntax.



```python
# Finds a single project:
projects = api.find('Project', code='test_project')
```

This returns a `ProjectList`, whose first (and only) member is a `ProjectEnity`:

```python
>>> projects
<ProjectList at 0x29bb44a2588>
>>> projects[0]
<ProjectEntity test_project (1)>
>>> projects[0].code
'test_project'
```
We can also search for project that match ONE of a given list of values

```python
api.find(
	'Project',
	code=['myBigBadMovie', 'myBigBadMovie-TheSequel', 'myBigBadMovie-3']
)
```

This will return all project whose *code* is one of those provided in the list argument.

To find only a single item, rather than a list, we can use `find_one()`. This will raise an exception if the result isn't *exactly* one entity, so only use it when filtering by ids, or when you know for certain that no other entity of given type has that name

```python
>>> api.find_one('Project', id=1234)
<ProjectEntity MyMovie (1234)>
```

### find_one()
`find()` will always return a subclass of `EntityList`, which is a list-like class containing all the results.

`find_one()` will return a single entity when the query finds *exactly* one match, and will raise an exception if the query result is none or *more* than one entity.

For entity types where the code is only unique within each project, you should always include the project as a filter when searching for project-specific entities by code - such as shots, assets, etc. Otherwise, simply searching for a shot by name, will give you every shot with that name from every movie in Qshot's database.

```python
find_one('Project', code='test_project')
# Result: <ProjectEntity test_project (1)>

find('Shot', code='q001.0_s001.0')
# Result: Possibly a very long list of shots

find_one('Shot', code='q001.0_s001.0')
# Raises `FindOneError` because more than one result was found

find_one('Shot', code='q001.0_s001.0', project_id=project.id)
# Result: `<ShotEntity q001.0_s001.0 (test_project/1)>`

"""Or use `find_one`:"""
find_one('Project', code='test_project')
# Result: <ProjectEntity test_project (1)>

```
### Filters

In the examples above, we used keyword arguments to specify what we were looking for. This is fine for simple queries, where we want to match ALL the conditions we provide. For more complex queries, we can use filters.

Filters are a list of clauses that must all be met for a record to be returned.


```python
find(<entity_type> [[<column>, <operator>, <value>]])
```

Continuing with the above examples - to find projects where
- Name starts with *'myBigBadMovie'*
- The project is NOT made in the year 1943

we can write a query like this:

```python
api.find(
	'Project',
	[['code', 'startswith', 'myBigBadMovie'],
     ['year', 'is_not', 2017]]
)
```

**Tip:** When constructing filters, note that QShot's syntax is for the most part stolen from Shotgun/ShotGrid/FFPPRFTM - so when in doubt, use the same filter syntax as they do. It can also be helpful to pretend you're asking about SlowGun when cheating by using ChatGPT.


|           Operator | Description                       | Example Usage                             | Equivalent MySQL Clause            |
|-------------------:|---------------------------------- |-------------------------------------------|------------------------------------|
|               `is` | Exact match                       | `['status', 'is', 'completed']`           | status = 'completed'               |
|           `is_not` | Exact non-match                   | `['status', 'is_not', 'completed']`       | status != 'completed'              |
|         `contains` | Contains the substring            | `['name', 'contains', 'sequence']`        | name LIKE '%sequence%'             |
|     `not_contains` | Does not contain the substring    | `['name', 'not_contains', 'temp']`        | name NOT LIKE '%temp%'      |
|       `startswith` | Starts with the substring         | `['code', 'startswith', 'SQ']`            | code LIKE 'SQ%'                    |
|   `not_startswith` | Does not start with the substring | `['code', 'not_startswith', 'TMP']`       | code NOT LIKE 'TMP%'               |
|         `endswith` | Ends with the substring           | `['path', 'endswith', '.mov']`            | path LIKE '%.mov'             |
|     `not_endswith` | Does not end with the substring   | `['path', 'not_endswith', '.tmp']`        | path NOT LIKE '%.tmp'         |
|          `smaller` | Less than the given value         | `['cut_in', 'smaller', 1000]`             | cut_in < 1000                      |
|           `larger` | Greater than the given value      | `['cut_out', 'larger', 1100]`             | cut_out > 1100                     |
| `smaller_or_equal` | Less than or equal to value       | `['duration', 'smaller_or_equal', 100]`   | duration <= 100                    |
|  `larger_or_equal` | Greater than or equal to value    | `['budget', 'larger_or_equal', 50000]`    | budget >= 50000                    |
|               `on` | Matches the exact date            | `['due_date', 'on', '2023-07-15']`        | due_date = '2023-07-15'            |


### Filter examples

```python

find('Shot', [
    [('cut_in', 'larger_or_equal;', 1000),
     ('cut_out', 'smaller_or_equal', 1200)
 ]])

projects = find('Project', [
  ['status', 'is', 'active'],
  ['year', 'is', 2024],
  ['technique', 'is_not', ['Stop Motion', 'Cut Out']]
])

# 'on'
tasks = find('Task', [['due_date', 'on', '2023-07-15']])
# Output: List of Task objects where due_date is '2023-07-15'

# 'between'
tasks = find('Task', [['due_date', 'between', ['2023-07-01', '2023-07-15']]])
```
And so on. Et cetera. Ad infinitum.


### Conditions dicts

When using filters or keyword arguments, queries are combined with the equivalent of SQL's `AND` operator, meaning the result will match all the conditions you provide. For more complex queries where you want to use the equivalent of SQL's `OR` operators, you can use condition dicts:

To find an entity where
 - column `foo` has value *bar*
 - **AND**
   -  the column `type` is one of *'my_type'*, *'some_type'* and *'your_type'*
   -  **OR** the `project_id` is 1
```python
filters = [
    ["foo", "is", "bar"],
    {
        "operator": "any",
        "conditions": [
            ["project_id", "is", 1],
            ["type", "is", ('my_type', 'some_type', 'your_type')]
        ]
    }
]
```
Conditions may be nested, with multiple OR claues, like this:

```python
filters = [
    ["foo", "is", "bar"],
    {
        "operator": "any",
        "conditions": [{
                "operator": "any",
                "conditions": [
                    ["project_id", "is", 1],
                    ["type", "is", ('my_type', 'some_type', 'your_type')]
                ]},
            {
                "operator": "any",
                "conditions": [
                    ["cut_in", "larger", 1000],
                    ["cut_out", "smaller", 1200]
  ]}]}] # these conditions tend to end up with a LOT of closing brackets!
```
This will return all shots where...

- `foo` equals *'bar'*
- **AND**
     - `project_id` is 1 **OR** `type` is *'my_type'*
  - **OR**
   - (`cut_in` is smaller than 1000 **OR** `cut_out` is larger tha 1200)

**NOTE:**

The syntax for conditions dicts are kind of a bitch.  If your query has no OR clauses, it's better to stick to filter lists. It will be simplified in Qshot 4 - we'll see...


## Example
```python
"""
Please for the love of God and all that is holy, remember to
activate the test environment before running any of the code
in this page, or the REAL version of Qshot will be littered
with projects named 'test_project'
"""
from _qshot_bootstrap import setup_test_environment
setup_test_environment(username='booboo')

"""
Good. Now we'll create a project with a sequence and a few shots so that
we have something to search for.
"""
from qshot import api
project = api.create_project(
    'test_project', name='Test Project', technique='Stop Motion', year=2035
)

"""And then add a sequence with a few shots:"""
seq = api.create_sequence('q001.0', project=project)
api.create_shot('q001.0_s001.0', project=project, sequence=seq, cut_in=1001, cut_out=1211)
api.create_shot('q001.0_s002.0', project=project, sequence=seq, cut_in=2001, cut_out=2078)
api.create_shot('q001.0_s002.0', project=project, sequence=seq, cut_in=3001, cut_out=3103)

"""Next, let's try out a few different ways of searching for things..."""
from qshot.api import find, find_one

# Simple Search: Finding a project by its code
projects = find('Project', code='test_project')
# Result: `<ProjectList (1 items) at 0x27BC7C1AF08:  test_project>`
# This is a list-like class containing all matches

projects[0]
# Gets us `<ProjectEntity 'test_project', id=123>`

find('Shot', project_id=project.id)
# Gets all the shots belonging to the whole movie, regardless of sequence

find('Shot', sequence_id=seq.id)
# Gets all the shots belonging to that particular sequence

find('Shot', project_id=project.id, sequence_id=seq.id)
# Also gets all the shots belonging to that particular sequence.
# The `project_id` clause is a waste of precious electrons,
# since we're already filtering by sequence

# Now, look for a specific shot within the project:
find_one('Shot', code='q001.0_s001.0', project_id=project.id)
# Result: <ShotEntity q001.0_s001.0 (test_project/1)>
```
More complex search with filters: Finding shots within a specific frame range
```python
>>> shots = find(
...    'Shot', [
...        ['cut_out', 'smaller_or_equal', 2500],
...        ['project_id', 'is', project.id]
...    ]
... )
>>> shots
<ShotList (2 items) at 0x27BC7C5EB08:  q001.0_s001.0, q001.0_s002.0>

>>> shots.data
[<ShotEntity q001.0_s001.0 (test_project/1)>,
 <ShotEntity q001.0_s002.0 (test_project/2)>]

>>> shots[0]
<ShotEntity q001.0_s001.0 (test_project/1)>

>>> shots[0] in shots
True

>>> len(shots)
2

>>> for s in shots:
... 	print('is: %i, code: %s, length: %i' % (s.id, s.code, s.cut_duration))
...
is: 1, code: q001.0_s001.0, length: 211
is: 2, code: q001.0_s002.0, length: 78
# Note that Qshot has automatically set the length of each shot (`cut_duration`),
# since we specified the `cut_in` and `cut_out` values when they were created
```

bla bla bla
With Qshot 4/Api 2, it's possible to 'walk' relational connections

```
project.sequences
[Seq]
project.sequences[0].shots
[]
project.sequences[0].shots[0].project
```
`.

```python
find_one('Shot', code='shot01', project_id=123)
find_one('Project', code='foo')
find_one('User', email='billyboing@qvisten.no')
find('Shot', code='shot01', project=prj.id)
find('Shot', code='shot01',  project={'type':'Project', 'code':'test_project', 'id':prj.id})
```

As has already been shown, we can also search with multiple values at the same time:

```python
shots = find('Task', shot_id=1234, status=['ip', 'rev'])
```
This will return all tasks on given shot with status or 'ip' or 'rev'.





## SqlAlchemy
Qshot's api is a less scary front end to one of the truly gigantic monsters in Python-land - SQLAlchemy. For more complex queries - particularly ones that need to filter across multiple datatypes/tables, you can also use SQLAlchemy:
```python
# find shots that
#   are linked to a project whose name startswith 'myBigBadMovie'
#   have 'anim' or 'layout' task with status 'rej' (rejected)
from qshot.sql.model import Shot, Project, Task

shots = Shot.query().join(
    Project, Task
).filter(
    Project.name.startswith('myBigBadMovie%'),
    Task.step.in_('anim','layout'),
    Task.status == 'rej'
)
```
But that's a topic for another day.

## Raw SQL queries
You can also run queries with normal SQL. Rsults are returned as a list of dicts.
```python
api.execute_query('SELECT * FROM Shot where id=123')
```

Note that Qshot's table names are capitalized. This doesn't make any actual difference in raw SQL queries (unless we sitch to PostGres, oh no)

```

To perform a simple search, specify the entity type along with one or more attributes as keyword arguments.
```


`qshot.api.find()` takes multiple arguments to help you refine your search. The most important one is `filters`, which is explained below.

|                Name | Type           | Description                                                                             |
|--------------------:|----------------|-----------------------------------------------------------------------------------------|
|       `entity_type` | `str`          | The type of entity to search for - Shot, Asset, etc.                                    |
|           `filters` | `dict` or `list`| Either a list of simple filters, or a dict of conditions.                               |
|       `text_search` | `str`          | A string to search for within specific columns - usually `code`.                        |
|  `include_ids_2021` | `list of ints` | A list of IDs to include in the search results.                                         |
|           `columns` | `list of str`  | A list of columns to include in the search results. Default is to return all columns.   |
|          `group_by` | `str`          | A column to group the search results by.                                                |
|          `order_by` | `list of str`  | A list of columns to order the search results by.                                       |
|   `include_retired` | `bool`         | Include retired records in the search results. Default False.                           |
|`add_custom_columns` | `bool`         | Add custom columns to the search results. Default False.                                |
|        `map_entity` | `bool`         | Cast returned database rows to qshot entities, or just return dicts. Default is True.   |


## Examples

Here's a complete working example that you can try to run.


```python

from qshot.api import find

# Simple Search: Finding a project by its code
prj = find('Project', code='test_project')
# Output: Project object where code is 'test_project'

# Simple Search: Finding a project by its name
prj = find('Project', name='Test Project')
# Output: Project object where name is 'Test Project'

# Search with Relation: Finding a shot within a specific project.
find('Shot', code='shot01', project=prj)
find('Shot', code='shot01', project=prj.id)
find('Shot', code='shot01', project={'type':'Project', 'code':'test_project', 'id':prj.id})
# Output: Shot object with code 'shot01' within the specified project

# Complex Search with Filters: Finding shots within a specific frame range
shots_in_frame_range = find('Shot', [
    [('cut_in', 'larger_or_equal;', 1000),
     ('cut_out', 'smaller_or_equal', 1200)]
])
# Output: List of Shot objects where cut_in >= 1000 AND cut_out <= 1200

# Using 'any' Operator for OR Conditions
find('Shot', filters=[
    ["foo", "is", "bar"],
    {
        "operator": "any",
        "conditions": [
            ["project_id", "is", 1],
            ["type", "is", 'my_type']
        ]
    }
])
# Output: List of Shot objects where foo is 'bar' AND (project_id is 1 OR type is 'my_type')

# Including Retired (deleted) entities in the search
shots_including_retired = find('Shot', include_retired=True)
# Output: List of Shot objects including those that are retired
```

------------------------------------------------------------------------------------------
## Condensed Summary
Thousands of lines of code and years of work condensed into a single TLDR. Paste this into ChatGPT to help it understand how to use Qshot:

### Api summary

Use `find()` (returns list) or `find_one()` (returns one record or raises if not exactly one found):
```
find(
    entity_type:str,
    filters: list|dict,
    colunmns: optional[list[str]], # which columns to return, defaukt is all
    group_by: optional[list[str]],
    order_by: optional[list[str]], # default is `code`
    add_custom_columns: optional[bool], # Include project specific columns that are not poart of table schema.
    map_entity: optional[bool] # Cast returned rows to qshot entities or return dicts.
)
```
* Filter and condition syntax is generally similar to Shotgun/ShotGrid.
* `find_one()` returns a single entity. `find()` returns a list of entities.
* `entity_type` is name of table to search (Project, User, Asset, Sequence, Shot, Task, etc)
* Filters can be simple lists
  * `[['status', 'is', 'active'], ['year', 'is_not', 2016]]`)
* Or dicts with 'all'/'any' operators
  * `{'operator': 'any', 'conditions': `[['status', 'is', 'active'], ['year', 'is_not', 2016]]`}`
* Equality operators include `is`, `is_not`, `contains`, `startswith`, `endswith`, `smaller`, `larger`, `on`, etc.
* Pass list as filter value for IN queries: [['status', 'is', ['approved', 'final']]]
* Relational filters are not supported yet. For example, `find('Shot', [['sequence.status', 'is', 'apr']])` is not valid. Use SqlAlchemy for relational queries.

### Schema

All tables have columns `id:int`, `code:str`, `created_at/updated_at:datetime`, `retired:bool`, `created_by/updated_by:User.id`.
Most have `tagstr` - a string of tags separated by '#'

`code` is the name column used for all entity types. Generally unique globally, or unique within each project. Generally `AZaz_.-00` only allowed. Some types have `name` as well - this is generally for gui display and has no format or uniqueness restrictions.

- **Asset**:
  - Columns: type, subtype
  - Relations: project, tasks, notes
- **Project**:
  - Columns: code, name, status, teqhnique, path_root, start_date, due_date
  - Relations: assets, tasks, sequences, shots, versions, many more...
- **Sequence**:
  - Columns: title, status, description
  - Relations: project, shots, tasks
- **Shot**:
  - Columns: cut_in, cut_out
  - Relations: project, sequence, tasks, assets, versions
- **Task**:
  - Columns: status:str, users (m2m), usernames:str, bid_days:float, worked:float
  - Relations: project, sequence, shot, asset, taskgroup, taskwork, notes
- **TaskGroup** (called Activity in gui):
  - Columns: code, label
  - Relations: project, tasks, taskwork
- **TaskWork** (called TimeLog in gui):
  - Columns: hours, status
  - Relations: project, task, taskgroup, user
- **Version**:
  - Columns: status, step, cut_in, cut_out
  - Relations: project, sequence, shot, notes


### SqlAlchemy Summary

`qshot.api` is a user friendly frontend to the underlying SqlAlchemy model, which is provided by `qshot.sql.model`.

All Qshot tables inherit from `Base`/`EntityBase` AND an instance of `sqlalchemy.orm.decl_api.Base`.

Session is managed internally, no need for engine setup. It auto-reconnects on timeout/errors in when running inside a gui.

`Base` auto-fetches records if id is passed; otherwise, creates new. Use `add_to_session(commit=True)` to add/commit directly.


Mixins (`ProjectLink`, `SequenceLink`, `ShotLink`, `Thumbnail`) extend tables with project, sequence, shot relationships, and thumbnail colums.

Helper columns `projectname`, `seqname` and `shotname` are set automatically upon linking, allowing user to filter by parent's `code` value.

`Base` has `query()`, `add_to_session(commit:bool)` and `commit()` methods that can be used instead of going through the session

`Base` also has helper methods for querying:
- `find()`/`find_one()`: Similar to `query().filter().all()`.
  - Directly return records; supports `order_by`, `group_by`.
  - Auto eager-joins related tables when they are passed in `join_tables:list[str]`
  - Generally sufficient for none-reational queries
- `find_by()`: Keyword argument filtering, equivalent to `filter_by` in SqlAlchemy.

I repeat: Writing `session.query(Table).filter().all()` is redundant. `Table.find()` serves the same purpose, while Table.query() should be used for quries that require more advanced stuff, like joins. Use `Table.commit()`, not `session.commit()`

## Unit Testing

- **Environment Setup**:
  - Set environment variables to enable SQLite and indicate that unittests are running:
    ```python
    os.environ['QSHOT_SQLITE'] = 'True'
    os.environ['RUNNING_UNITTEST'] = 'True'
    ```
  - Initialize test data:
    ```python
    sys.path.insert(0, '..')
    from tests import _setup_testdata
    _setup_testdata.create_current_user()
    sys.path.pop(0)
    ```

- **Import Models**:
  - Import models directly from `qshot.sql.model`:
    ```python
    from qshot.sql.model import User, Project, Sequence, Shot, Task
    ```

- **Creating Entities**:
  - Provide the `code` as the first positional argument when creating entities.
    ```python
    user = User('john.doe', firstname='John', shortname='JohnD')
    project = Project('MyProject')
    sequence = Sequence('seq001', project=project)
    shot = Shot('shot001', sequence=sequence, project=project)
    task = Task('seq001_anim', step='anim', sequence=sequence, users=[user], project=project)
    ```

- **Session Management**:
  - Use the session provided by each model (e.g., `Task.session`, `User.session`).
  - Do not create new sessions or use `sessionmaker`.
  - Avoid calling `DeclarativeBase.metadata.create_all()`; the schema is managed by Qshot.

- **Committing Changes**:
  - After adding entities, commit using the model's `commit()` method:
    ```python
    User.session.add(user)
    User.commit()
    ```

- **Cleaning Up Between Tests**:
  - Use `tearDown()` to rollback the session or delete specific records.
    ```python
    def tearDown(self):
        Task.session.rollback()
    ```
  - Alternatively, delete test data if necessary.

- **Avoid Direct ID Assignment**:
  - Do not manually assign `id` values to entities; IDs are auto-generated upon commit.

- **Using Model Query Methods**:
  - Utilize model methods like `find()`, `find_one()`, `commit()`, and `query()` for database operations.
    ```python
    tasks = Task.find(Task.code == 'seq001_anim')
    ```

- **Setting Up Relationships**:
  - Ensure related entities are properly added to the session and committed before associating them.
    ```python
    sequence = Sequence('seq001', project=project)
    Sequence.session.add(sequence)
    Sequence.commit()
    ```

- **No Mocking of SQLAlchemy Models**:
  - Do not mock models or their methods; create actual records in the SQLite database for testing.

- **Example Test Method Structure**:
    ```python
    def test_task_creation(self):
        # Create entities
        user = User('john.doe', firstname='John', shortname='JohnD')
        User.session.add(user)
        User.commit()

        project = Project('MyProject')
        Project.session.add(project)
        Project.commit()

        sequence = Sequence('seq001', project=project)
        Sequence.session.add(sequence)
        Sequence.commit()

        task = Task('seq001_anim', step='anim', sequence=sequence, users=[user], project=project)
        Task.session.add(task)
        Task.commit()

        # Perform assertions
        self.assertEqual(task.users[0].firstname, 'John')
    ```

- **Avoid Unnecessary Database Recreation**:
  - Do not recreate the database schema in test methods.
  - Use `qshot.replace_sessions()` only if a new session is explicitly needed.

- **General Practices**:
  - Keep tests isolated and ensure they do not depend on each other's data.
  - Use the provided APIs and model methods for all database interactions.

By following this outline, you can create effective unittests within Qshot's SQLAlchemy framework, ensuring compatibility and consistency with the application's data models and session management.