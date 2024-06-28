import sys
sys.argv.append('-sqlite')

"""
# Creating stuff



### Create a project

The following values are required when creating a project:

* `code` - The project code - equivalent to the `PROJECTDIR` env var, and
the project root folder on disk. This can only contain lowercase letters,
numbers, and underscores. Once the code has been set on a project, it
should NOT be changed unless you really know what you're doing

* `name` - The project name - the pretty name for gui display. Can contain spaces, ÆØÅ. etc.
   If not provided the code will be used. Unlike code, the name value can be changed at any point.

* `department` - The department the project belongs to:
   - **1** = Drift
   - **2** = Drama
   - **3** = Xtnd
   - **4** = Games (sic)
- `status` - The project status:
   - Active
   - On Hold
   - Done
   - a few others but this needs to be standardized.
* project_type: The project type:
  * Commercial
  * Feature Film
  * Short Film
  * Admin
  * Qvisten

Also, a bunch of other random types exist: Pitch/Development, Design, Illustration, Misc,
Music Video, Promotion, Reversioning, Stills, Tv Series, Web/App, Qore
"""

if 1:
    from qshot.api import create_project
    prj = create_project(
        code='test_project',
        name='Test Project',
        department=2,
        status='active',
        project_type='Feature Film',
        commit=True, # Commit the project to the database right away
        return_type='entity'
    )

"""
All the `create` functions take any column from the database table as a keyword argument.
This means you can set any column value when creating a project, shot, asset, etc.

`return_type` can be *'record'* (default - an SqlAlchemy object), *'entity'* (a `qshot.api.Entity` object),
 *'dict'* or  *'id'*.


 `commit` can be set to `False` if you want to do more stuff before committing the object to the database. Read the SqlAlchemy documentation for more info on this.

"""
# Create a sequence with a couple of shots
if 1:
    from qshot.api import create_sequence, create_shot
    seq = create_sequence(
        code = 'seq01', project=prj, title='My first sequence'
    )
    shot01 = create_shot(code = 'shot01', sequence=seq, cut_in=1001, cut_out=1100)
    shot02 = create_shot(code = 'shot02', sequence=seq, cut_in=1101, cut_out=1270)
    shot03 = create_shot(code = 'shot03', sequence=seq, cut_in=1271, cut_out=1335)

"""
## Searching
Now that we have a few records in the database, we can search for them...

For example, we can simply search for a project by its name or code:
"""

if 1:
    from qshot.api import find
    prj = find('Project', code='test_project')
    prj = find('Project', name='Test Project')

"""
When searching for entities that belong to a project, such as shots, assets, etc,
you should alway include the project in the search. Otherwise, you might
get every shot named s001 from every movie in Qshot's database.:
"""

find('Shot', code='shot01', project=prj)
find('Shot', code='shot01', project=prj.id)
find('Shot', code='shot01',  project={'type':'Project', 'code':'test_project', 'id':prj.id})
    )
"""
## Filter syntax
The simplest way of searching is by passing filter values as keyword arguments to the `find` function, as we did above.
For more complex searches, you can pass a list of filter values:

"""

find('Shot', [
    [('cut_in', 'larger_or_equal;', 1000),
     ('cut_out', 'smaller_or_equal', 1200)
 ]])

"""QShot's filters are for the most part stolen from, Shotgun/ShotGrid, so when in doubt, use use the same filter syntax as the do.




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



When using filters or keyword arguments, queries are combined with the equivalent of SQL's `AND` operator,
meaning the result will match all the conditions you provide. For more complex queries where you want to
use the equivalent of SQL's `OR` operators, you can use Shotgun style condition dicts:


```python
filters = [
    ["foo", "is", "bar"],
    {
        "operator": "any",
        "conditions": [
            ["project_id", "is", 1],
            ["type", "is", 'my_type']
        ]
    }
]
```
This is equivalemnt to a SQL query like this:
```sql
    SELECT * FROM table WHERE foo = 'bar' AND (project_id = 1 OR type = 'my_type')
```
The syntax for conditions dicts are kind of a bitch. This will be improved in Qshot 4.

## api.find() in depth

`qshot.api.find()` is the main entry point for searchhing for stuff with Qshot's api.

|                Name | Type           | Description                                                                             |
|--------------------:|----------------|-----------------------------------------------------------------------------------------|
|       `entity_type` | `str`          | The type of entity to search for - Shot, Asset, etc.                                    |
|           `filters` | `dict` or `list`| Either a list of simple filters, or a dict of conditions.                               |
|       `text_search` | `str`          | A string to search for within specific columns - usually `code`.                        |
|            `linked` | `dict`         | A dict representing relational search conditions. Deprecating...                        |
|       `expressions` | `list`         | A list of SqlAlchemy expressions to use as search conditions.                           |
|  `include_ids_2021` | `list of ints` | A list of IDs to include in the search results.                                         |
|           `columns` | `list of str`  | A list of columns to include in the search results. Default is to return all columns.   |
|          `group_by` | `str`          | A column to group the search results by.                                                |
|          `order_by` | `list of str`  | A list of columns to order the search results by.                                       |
|           `project` | `str` or `Project` | The project to which the entities being searched belong. Probably deprecating.      |
|   `include_retired` | `bool`         | Include retired records in the search results. Default False.                           |
|`add_custom_columns` | `bool`         | Add custom columns to the search results. Default False.                                |
|            `caller` | `str`          | The name of the function calling this method. Used for debugging purposes.              |
|        `query_name` | `str`          | The name of the search query. Used for debugging purposes.                              |
|            `secret` | `str`          | Used for debugging purposes.                                                            |
|        `map_entity` | `bool`         | Cast returned database rows to qshot entities, or just return dicts. Default is True.   |

The most common way of searching is by passing a list of filters to the `find()` function, or using keyword arguments.
Keyword arguments are converted to filters, and can be used in combination with filters, so all of the following queries are valid:

```python
find('Shot', code='shot01')
find('Shot', [['code', 'is', 'shot01']])
find('Shot', [['cut_in', 'larger', 1000]], code='shot01')
```
A few more examples:

"""
# Importing the necessary function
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
