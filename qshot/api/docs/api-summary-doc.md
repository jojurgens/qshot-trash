## Qshot Api Summary
Tens of thousands of lines of code and years of work condensed into a single TLDR.
Paste this into ChatGPT to help it understand how to use Qshot:

### Api summary

The api is a frontend to the underkying SqlAlchemy model.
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
* Filter and condition syntax is generally similar to Shotgun/ShotGrid/FPTRPFFFH.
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

### Unit Testing

- **Environment Setup**:
  - Set environment variables to enable SQLite and indicate that unittests are running:
    ```python
    os.environ['QSHOT_SQLITE'] = 'True'
    os.environ['RUNNING_UNITTEST'] = 'True'
    ```
	It is very important that this is done BEFORE importing any part of Qshot!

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
  - After adding entities, commit using the model's `add_to_session()` and `commit()` method:
    ```python
    user.add_to_session(commit=True)
	# or just commit() if it is an existing record:
    user.commit()
    ```

- **Cleaning Up Between Tests**:
  - Use `tearDown()` to rollback the session or delete specific records.
    ```python
    def tearDown(self):
        Task.session.rollback()
    ```
  - Alternatively, delete test data if necessary.

- **Avoid Direct id Assignment**:
  - Do not manually assign `id` values to entities; IDs are auto-generated upon commit.

- **Using Model Query Methods**:
  - Utilize model methods like `find()`, `find_one()`, `commit()`, and `query()` for database operations.
    ```python
    tasks = Task.find(Task.code == 'seq001_anim')
    ```

- **No Mocking of SQLAlchemy Models**:
  - Do not mock models or their methods unless explicitely instrucyted to do so.
    Create actual records in the SQLite database for testing.

- **Example Test Method Structure**:
    ```python

	import os

	# Ensure environment is set up for testing
	os.environ['QSHOT_SQLITE'] = 'True'
	os.environ['RUNNING_UNITTEST'] = 'True'

	from qshot.sql.model import User, Project, Asset, Task, TaskWork, TaskGroup

	user = User('jo.jurgens', firstname='Jo', shortname='Jo')
	project = Project('fullgass', name='Flaklypa - Full Gass', tb=123)
	asset = Asset('bird', type='Char', project=project)

	taskgroup = TaskGroup(
		code='46: Animasjon / Char rig (462035))',
		tb=462035,
		project=project,
		step='rig'
	)

	# Create a task linked to the asset and taskgroup
	task = Task(
		code='bird_rig',
		step='rig',
		project=project,
		asset=asset,
		users=[user],
		taskgroup=taskgroup
	)

	for x in (user, project, asset, taskgroup, task):
		x.add_to_session()
	Project.commit()
    ```

- **Avoid Unnecessary Database Recreation**:
  - Do not recreate the database schema in test methods.
  - Use `qshot.replace_sessions()` only if a new session is explicitly needed.

- **General Practices**:
  - Keep tests isolated and ensure they do not depend on each other's data.
  - Use the provided APIs and model methods for all database interactions.

