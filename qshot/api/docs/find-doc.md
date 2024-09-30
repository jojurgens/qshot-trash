# Api Find

This tutorial covers QShot 4 alpha - as well as qshot.api2 in Qshot 3. Most, though not all, of this should work with the standard api in Qshot 3.

Use an in memory SQLite database, so we don't mess up the real database.
```python
    import sys
    sys.argv.append('-sqlite')
```


## Searching
`qshot.api.find()` is the main entry point for searching for stuff with Qshot's api. It is a relatively user-friendly frontend to the database that hides most of the complexity of the database, and lets you search for data using a simple syntax. For more complex queries, you can also use the SQLAlchemy expression language or declarative queries, as well as raw SQL query strings, but that's a topic for another day.

To perform a simple search, specify the entity type along with one or more attributes as keyword arguments.

```python
from qshot.api import find

# Finding a project by its code
project = find('Project', code='test_project')

# Finding a project by its name
project = find('Project', name='Test Project')
```

Next, look for a shot within that project:

```python
shot = find('Shot', code='shot01', project=prj)
```

**Note:** Unless you know the specific database id of the object you're searching for, you should always include the project as a filter when searching for entities that belong to a project - such as shots, assets, etc. Otherwise, simply searching for a shot named *shot01* will give you every shot of that name from every movie in Qshot's database.

```python
find('Shot', code='shot01', project=prj)
find('Shot', code='shot01', project=prj.id)
find('Shot', code='shot01',  project={'type':'Project', 'code':'test_project', 'id':prj.id})
```

We can also search with multiple values at the same time:

```python
shots = find('Task', status=['ip', 'rev'])
```
This will return all tasks with status or 'ip' or 'rev'.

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


## Filters

In the examples above, we used keyword arguments to specify what we were looking for. This is fine for simple queries, where we want to match ALL the conditions we provide. For more complex queries, we can use filters. Filters are a list of conditions that must all be met for a record to be returned.

```python
find('Shot', [
    [('cut_in', 'larger_or_equal;', 1000),
     ('cut_out', 'smaller_or_equal', 1200)
 ]])
```

When constructing filters, note that QShot's syntax is for the most part stolen from, Shotgun/ShotGrid, so when in doubt, use the same filter syntax as the do. It can also be helpful to pretend you're asking about ShitGrid when using ChatGPT.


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


### Conditions dicts

When using filters or keyword arguments, queries are combined with the equivalent of SQL's `AND` operator, meaning the result will match all the conditions you provide. For more complex queries where you want to use the equivalent of SQL's `OR` operators, you can use condition dicts:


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
Conditions may be nested, with multiple OR clasues, like this:

```python
filters = [
    ["foo", "is", "bar"],
    {
        "operator": "any",
        "conditions": [{
                "operator": "any",
                "conditions": [
                    ["project_id", "is", 1],
                    ["type", "is", 'my_type']
                ]},
            {
                "operator": "any",
                "conditions": [
                    ["cut_in", "larger", 1000],
                    ["cut_out", "smaller", 1200]
            ]}]}]
```
This will return all shots where...
- `foo` is *'bar'*
- AND
   - (`project_id` is 1 OR `type` is *'my_type'*)
- OR
   - (cut_in > 1000 OR cut_out < 1200)

NOTE: The syntax for conditions dicts are kind of a bitch. This will be improved in Qshot 4. If your query has no OR clauses, it's better to stick to filter lists.

## Examples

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
## Summary
Paste this into ChatGPT to help it learn Qshot's API:

`qshot.api.find()` is a Python function for querying a database.

* It accepts an `entity_type` (str) to specify the type of entity to search for,
  e.g. `find('Shot', <filters>)`, `find('Asset', foo='bar')`.
* It uses `filters` (dict or list) to define search conditions.
* Filters can be simple (e.g., `[['status', 'is', 'active']]`) or complex using condition
  dicts with 'all'/'any' operators for AND/OR logic.
* `text_search` (str) is used for substring search in specific columns.
* `linked` (dict) for relational search conditions.
* `expressions` (list) for SQLAlchemy expressions as search conditions.
* `include_ids_2021` (list of ints) for including specific IDs in the search results.
* `columns` (list of str) to specify returned columns.
* `group_by` (str) for grouping results.
* `order_by` (list of str) for ordering results.
* `project` (str or dict) to specify the project.
* `include_retired` (bool) to include retired records.
* `add_custom_columns` (bool) to add custom columns to results.
* `map_entity` (bool) to cast returned rows to qshot entities or return dicts.
*
```python
from qshot.api import find
find('Shot', [['status', 'is', 'active'], ['priority', 'larger', 3]])
find('Shot', [['cut_in', 'larger', 1000]], title='foo', text_search='bar'
```

The `find` function in QShot's API uses two main types of filters to perform searches: Filter Lists and Condition Dicts.

**Filter List syntax**
- **Structure**: `[['field', 'operator', value], ...]`
- **Operators**: `is`, `is_not`, `contains`, `not_contains`, `startswith`, `not_startswith`, `endswith`, `not_endswith`, `smaller`, `larger`, `smaller_or_equal`, `larger_or_equal`, `on`, `between`, `not_between`.

**Examples**
  ```python
  [['status', 'is', 'active'], ['priority', 'larger', 3]]
  [['due_date', 'between', ['2023-07-01', '2023-07-15']]] # between operator not fulll supported yet
  [['name', 'contains', 'sequence'], ['status', 'is', 'active']]
  [['status', 'is', 'active'], ['priority', 'larger', 3], ['category', 'is', 'urgent']]
  ```

The filter value may be a list of values for IN and NOT IN operators, or a single value for other operators.
Note that there are no separate IN operators; instead, use the `is` operator with a list of values.
```python
[['status', 'is', 'active']] # Equivalent to status = 'active'
[['status', 'is', ['active', 'pending']]] # Equivalent to status IN ('active', 'pending')
[['status', 'is_not', 'active']] # Equivalent to status != 'active'
[['status', 'is_not', ['active', 'pending']]] # Equivalent to status NOT IN ('active', 'pending')
```

**SQL equivalents**
  ```sql
  WHERE status = 'active' AND priority > 3
  WHERE due_date BETWEEN '2023-07-01' AND '2023-07-15'
  WHERE name LIKE '%sequence%' AND status = 'active'
  WHERE status = 'active' AND priority > 3 AND category = 'urgent'
  ```
**Filter Dict syntax**
* Structure: `{ "operator": "all/any", "conditions": [...] }`.
  * The `operator` key specifies the logical operation to be performed: (`all` or `any`) (equivalent to `AND` and `OR` in SQL).
  * The `conditions` key contains a list of filters or nested condition dicts.
* Conditions can be nested. Each item can be a filter list or another condition dict:
```python
{
  "operator": "all",
  "conditions": [
    ["status", "is", "active"],
    {
      "operator": "any",
      "conditions": [
        ["priority", "larger", 3],
        ["category", "is", "urgent"]
      ]}]}
```
This is equivalent to the following SQL WHERE clause:
```sql
WHERE status = 'active' AND (priority > 3 OR category = 'urgent')
```
