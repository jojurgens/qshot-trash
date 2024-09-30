# API - Custom Columns


Custom columns allow you to store additional information that isn't part of the standard data model.

They can be attached to entities like projects, shots, or assets, and have different data types like `string`, `integer`, `boolean` and `date`.

* **ColumnSchema**:
   - Defines the blueprint of a custom column, including its `name`, `type`, `default value`, and gui visibility settings.
   - Ususally linked to a single project
* **CustomColumn**:
   - Holds the actual data of a custom column for a specific entity.
   - All CustomColumn records must be linked to a ColumnSchema.
   - When updating  or creating a new CustomColumn, the data is checked against what the column's schema allows.
* **ColumnSchemaCache**:
   Manages the retrieval and caching of column schema from the database. Only used by the api, I think.

## Schema model

| Column Name     | Type             | Description                                                                                                                                                              |
|-----------------|------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `code`          | `String`         | Internal name. Usually projectname/entitytype/columnname - eg 'kutoppen/Shot/framing'.                                                                                    |
| `name`          | `String`         | Pretty GUI display name. Not the same as `code`.                                                                                                                         |
| `link_type`     | `String`         | The entity type or table that the custom column is linked to, e.g., 'Shot' or 'Asset'.                                                                                    |
| `datatype`      | `String`         | The type of data stored in the column: 'str', 'int', 'float', 'bool' - or 'list' (unsupported).                                                                           |
| `description`   | `Unicode`        | Explanation of what the column is for. Primarily for display in the Custom Column editor GUI.                                                                             |
| `tagstr`        | `Unicode`        | A list of tags separated by `#`. Not currently in use in the GUI.                                                                                                         |
| `category`      | `Unicode`        | Optional. Mainly for grouping columns into submenus in the QGrid column menus.                                                                                            |
| `default_value` | `Unicode`        | The value used as default for entities that don't have an actual `CustomColumn` record for this schema. Can be an empty string or a preset default.                       |
| `default_visible` | `Boolean`      | Make column visible by default in relevant Qshot GUI.                                                                                                                    |
| `gui_visible`   | `Boolean`        | If set to False, the column is hidden in the GUI but still exists in the database.                                                                                        |
| `editable`      | `Boolean`        | Whether the column value can be modified through the GUI. It is always editable with the API.                                                                             |
| `list_values`   | `Text`           | For use with columns with datatype `list`. Contains the possible list values as a comma-separated string. Not sure if this is supported...                                |


## Creating a Schema

Create a few entities for testing. We set up a test environment first, which will make use of SqlLite so that no changes are saved to the reakk database.

Actually the following code for creating a project and some shots looks like it's very outdated. Will fix later

```python
>>> # Set up a test environment with SqLite first,
... # so that no changes are saved to the real
...
>>> import _qshot_bootstrap
>>> _qshot_bootstrap.setup_test_environment()
...
>>> # Import the rest of Qshot AAFTER choosing SqlLite
>>> import qshot.api as api
>>> import qshot.api.properties as col
...
>>> PROJECT = api.create_project('my_movie', status='active')
>>> PROJECT
Project(name='my_movie', code='my_movie', id=2)
...
>>> SEQ = api.create_sequence('seq1', PROJECT)
>>> SHOTS = [
...     api.create_shot('shot1', PROJECT, SEQ),
...     api.create_shot('shot2', PROJECT, SEQ),
...     api.create_shot('shot3', PROJECT, SEQ)
... ]
>>> SHOTS
[Shot(code='shot1', id=4), Shot(code='shot2', id=5), Shot(code='shot3', id=6)]
```


`api.get_custom_column_schema()` will CREATE any requested column if `create_missing` is True.
If it is False, it will return the existing schema if it does exist, or raise an exception otherwise.

Here, we'll create a custom column schema named *'shading_look'*.
The default value is *'default_look'*, which will be used on all entities that don't have an actual `CustomCOlumn` entry for this schema.

```python
>>> #
>>> SCHEMA = api.get_custom_column_schema(
...    link_type = 'Shot',
...    project = PROJECT,
...    code = 'shading_look',
...    datatype = 'str',
...    name = 'Shading Look',
...    default_value = 'default_look',
...    create_missing = True
... )
>>> SCHEMA
<CachedEntity (ColumnSchema/my_movie/Shot/shading_look/12345) at 0x6213da0>
>>> SCHEMA.id
12345
```
The next time we call `get_custom_column_schema()` with the same values, we'll get the existing schema in return.

```python
>>> #
>>> SCHEMA = api.get_custom_column_schema(
...    link_type = 'Shot',
...    # and so on...

>>> SCHEMA
<CachedEntity (ColumnSchema/my_movie/Shot/shading_look/12345) at 0x3481da0>
>>> SCHEMA.id
12345
```
Yes, combining create and find in this way is a bit strange. Might change it in the future...

Setting column values (api)
----------------------------------

Once we've created a schema, it will act just like any other database
column when we use the api.

First, fetch the shots we created above. Since no custom column values
have been set yet, we just get the default value when accessing them:

```python
>>> shotlist = api.find('Shot', projectname='my_movie')
>>> shotlist[0].shading_look
u'default_look'
```

Set custom column values on the first two shots.

```python
>>> shotlist[0].setattr('shading_look', 'dirty')
>>> shotlist[1].setattr('shading_look', 'wet')
```

Make sure you call `commit` on any of the shot entities (doesn't matter
which one), so that your changes are saved to the database.

```python
>>> shotlist[0].commit()
{'changed': [ ... long list of stuff ... ],
 'unchanged': []}
```

That's pretty much it. To sum it all up:

- Create a `CustomColumnSchema` using `api.get_custom_column_schema()`.
- Fetch entities from the database using `api.find()`.
- Set custom column values using `ShotEntity.setattr()` (Qshot 3) or `ShotEntity.<custom_column_name>` with Qshot 4, or api2.
- Commit the changes.
- Go have a beer.

Complete Example
----------------------------------

Here's the above code as a single script:

```python
import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment()

import qshot.api as api
import qshot.sql.model as m
import qshot.api.properties as custcol

# Create a few entities for testing
PROJECT = api.create_project('my_movie', status='active')
SEQ = api.create_sequence('seq1', PROJECT)
SHOTS = [
    api.create_shot('shot1', PROJECT, SEQ),
    api.create_shot('shot2', PROJECT, SEQ),
    api.create_shot('shot3', PROJECT, SEQ)
]

# Create a custom column schema named shading_look
SCHEMA = api.get_custom_column_schema(
    link_type = 'Shot',
    project = PROJECT,
    code = 'shading_look',
    datatype = 'str',
    name = 'Shading Look',
    default_value = 'default_look',
    create_missing = True
)

# Fetch the shots we created above as api.entities.
shotlist = api.find('Shot', projectname='my_movie')

# Set custom column values on the first two shots
shotlist[0].setattr('shading_look', 'dirty')
shotlist[1].setattr('shading_look', 'wet')

# qshot 4/api 2 version:

shotlist[0].shading_look = 'dirty'
shotlist[1].shading_look = 'wet'

for s in shotlist:
    print "%s - shading_look='%s'" % (s.code, s.shading_look)

# PS - you can also set values directly
custcol.set_data(shotlist[2], SCHEMA, 'slimy')

# Note that values set by `custcol.set_data` don't show up on the
# shotlist entities right away - only after running api.find() again
shotlist = api.find('Shot')
assert shotlist[2].shading_look == 'slimy'
```


## SqlAlchemy use
 Not tested,,,===...

 If the API does more magic than you prefer, you can interact directly with CustomColumns using SQLAlchemy. Here are multiple examples...

First, ensure you have the necessary imports:

```python
from qshot.sql.model import ColumnSchema, CustomColumn, Shot, Asset
```

---

### 1. Create New Schemas

Create a new `ColumnSchema` entry directly using SQLAlchemy.

```python

new_schema = ColumnSchema(
    code='my_project/Shot/custom_status',
    name='Custom Status',
    link_type='Shot',
    datatype='str',
    description='A custom status for shots.',
    default_value='Pending'
)
new_schema.add_to_session(commit=True)
```

---

### 2: Create Custom Column Entries

Create a `CustomColumn` entry for a record that has custom columns (e.g., a `Shot`).

```python

    shot_id=1,
    schema_code='my_project/Shot/custom_status',
    value='In Progress'

    # Retrieve the shot by ID
    Shot.find_one(Shot.id==shot_id)

    # Retrieve the ColumnSchema by code
    schema = ColumnSchema.find_one(
        ColumnSchema.code==schema_code
    )


    # Check if a CustomColumn already exists for this shot and schema
    existing_custom_column = CustomColumn.find(
        CustomColumn.shot_id == shot_id,
        CustomColumn.schema_id == schema.id
    )

    if existing_custom_column:
        # Update the existing value
        existing_custom_column.value = value
    else:
        # Create a new CustomColumn
        new_custom_column = CustomColumn(
            code=schema_code,
            value=value,
            schema=schema,
            shot=shot  # Set the relationship to the shot
        )
        new_custom_column.add_to_session(True)
```

---

### 3: Search for Shots by Custom Column Values

Search for shots where a custom column has a specific value.

```python

    # Alias CustomColumn for clarity
    CC = aliased(CustomColumn)

    # Perform a join between Shot and CustomColumn
    shots = Shot.query().join(CC, Shot.id == CC.shot_id).join(
        ColumnSchema, CC.schema_id == ColumnSchema.id
    ).filter(
        ColumnSchema.code == schema_code,
        CC.value == value
    ).all()

print(f"Found {len(shots)} shots with custom column '{schema_code}' = '{value}':")
for shot in shots:
    print(f" - Shot ID {shot.id}, Code: {shot.code}")

```

---

### 4: Search for All Custom Columns with Specific Value and Entity

Search for all `CustomColumn` entries that have a specific value and are associated with a specific entity.

```python

value='In Progress',
entity_type='Shot',
entity_id=1

# Build the query based on the entity type
if entity_type == 'Shot':
    custom_columns = CustomColumn.find(
        CustomColumn.shot_id == entity_id,
        CustomColumn.value == value
    )
elif entity_type == 'Asset':
    custom_columns = CustomColumn.find(
        CustomColumn.asset_id == entity_id,
        CustomColumn.value == value
    )

print(f"Found {len(custom_columns)} CustomColumns with value '{value}' for {entity_type} ID {entity_id}:")
for cc in custom_columns:
    print(f" - CustomColumn ID {cc.id}, Code: {cc.code}")

```

### 5: Search Shots by Custom Column Value Using Table.find

```python


    # Use the find method with join conditions
    shots = Shot.query().join(CustomColumn).(
        Shot.id == CC.shot_id,
        CustomColumn.value == value,
        CustomColumn.code == schema_code
    )

    print(f"Found {len(shots)} shots with custom column '{schema_code}' = '{value}':")
    for shot in shots:
        print(f" - Shot ID {shot.id}, Code: {shot.code}")

```
