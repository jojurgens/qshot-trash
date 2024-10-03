# Api Entities

This documentation provides a detailed overview of the `Entity` and `EntityList` classes in the Qshot API. It is intended for experienced Python programmers who need to write integrations using the Qshot system. The focus is on usage, with multiple examples, explanations of the main methods, the life cycle of entities, and advanced topics such as relationships.

---

## Table of Contents

- [Api Entities](#api-entities)
  - [Table of Contents](#table-of-contents)
  - [Introduction](#introduction)
  - [Entity Class](#entity-class)
    - [Overview](#overview)
    - [Initialization](#initialization)
    - [Accessing Data](#accessing-data)
    - [Updating Data](#updating-data)
    - [Committing Changes](#committing-changes)
    - [Thumbnails](#thumbnails)
  - [EntityList Class](#entitylist-class)
    - [Overview](#overview-1)
    - [Initialization](#initialization-1)
    - [Executing Queries](#executing-queries)
    - [Iteration and Access](#iteration-and-access)
    - [Fetching Custom Columns](#fetching-custom-columns)
  - [Advanced Topics](#advanced-topics)
    - [Relationships](#relationships)
      - [One-to-Many](#one-to-many)
      - [Many-to-Many](#many-to-many)
      - [Fetching Related Entities](#fetching-related-entities)
      - [Setting Relationships](#setting-relationships)
    - [Caching](#caching)
    - [Performance Considerations](#performance-considerations)
  - [Examples](#examples)
    - [Example 1: Fetching Shots in a Project](#example-1-fetching-shots-in-a-project)
    - [Example 2: Updating an Entity and Committing Changes](#example-2-updating-an-entity-and-committing-changes)
    - [Example 3: Fetching Related Entities (One-to-Many)](#example-3-fetching-related-entities-one-to-many)
    - [Example 4: Fetching Related Entities (Many-to-Many)](#example-4-fetching-related-entities-many-to-many)

---

## Introduction

In Qshot, data is organized into enity types such as Shots, Assets, Tasks, etc. Each entity type exists as a separate table in the database. Each entity represents a row (record) in the database. While you can interact with Qshot's entities using raw SQL queries that simpoly return dicts, or full blown SqlAlchemy objects, you may find it easier to use the Entity objects used (for the most part) by Qshot's api.

However, some API areas are incomplete, particularly when linking entities (e.g., linking an asset to a shot or a shot to a sequence), which still requires SQLAlchemy. This is possible because the Qshot database server is in-house. If Qshot were to be used outside the studio, this kind of direct database access wouldn’t be possible for a number of security reasons (google 'Little Bobby Tables')).

---

## Entity Class

### Overview

The `Entity` class represents a single record in the Qshot system. It encapsulates the data and provides methods to access and manipulate the record.

### Initialization

Entities are usually not instantiated directly by users. Instead, they are returned by query methods such as `find()` and `find_one()`. 

```python 
>>> from qshot.api2 import find, find_one 
>>> projects = find('Project', year=1997)
>>> projects
<ProjectList (2 items) at 0x940D908L:  'gay_films_princesses_kiss', 'litago878'>
>>> projects[0]
ProjectEntity(id=1265)
>>> projects[0].code
u'gay_films_princesses_kiss'

>>> find_one('Project', code='big_buck_bunny')
ProjectEntity(id=98)
```
However, you can create an entity manually if needed.

```python
from qshot.api import Entity

# Create a new entity with data
data = {'id': 1, 'code': 'SHOT_001', 'project_id': 100}
entity = Entity(data)
```

### Accessing Data

You can access entity data using attribute access or dict-like access.

```python
# Attribute access
print(entity.code)      # Output: 'SHOT_001'

# Dict-like access
print(entity['code'])   # Output: 'SHOT_001'
```

### Updating Data

**QSHOT 4/API2**. To update an entity's data, you just change the values on it.

```python
# Update the 'code' attribute
entity.code = 'foo'

# Access the updated value
print(entity.code)          # Output: 'foo'
```

Note that this is NOT supported on relational attributes yet - although for one-to-many relationships, you can edit the id column of the relationship.


```python
asset = find('Asset', code='bunny')
# This won't work:
task.asset = asset
# whereas this will:
task.asset_id = asset.id

# Access the updated value
print(entity.code)          # Output: 'foo'
```


**QSHOT 3**: To update an entity's data, use the `setattr` method. Changes are staged locally and not immediately committed to the database.



```python
# Update the 'code' attribute
entity.setattr('code', 'SHOT_002')

# Access the updated value
print(entity.code)          # Output: 'SHOT_002'
```

**Note:** The `setattr` method does not immediately save changes to the database. You must call `commit()` to persist changes.

### Committing Changes

To save changes made to one or more entities, use the `commit()` class method.

```python
# Commit changes to the database
Entity.commit()
```

The `commit()` method will save all pending changes for all entities that have been modified using `setattr`.

### Thumbnails

Entities may have associated thumbnails. You can access and manipulate thumbnails using the `thumbnail` property.

```python
# Access thumbnail data
thumbnail_data = entity.thumbnail

# Get the path to the thumbnail image
thumbnail_path = entity.thumbnail_path()
```

---

## EntityList Class

### Overview

The `EntityList` class represents a collection of entities. It provides methods to execute queries, iterate over results, and fetch additional data.

### Initialization

`EntityList` instances are usually obtained by performing queries using the `find()` function.

```python
from qshot.api import find

# Find all shots in a project
shots = find('Shot', project='my_project')
```

You can also create an empty `EntityList` if needed.

```python
from qshot.api import EntityList

# Create an empty ShotList
shots = EntityList(empty=True)
```

### Executing Queries

When you perform a query using `find()`, it returns an `EntityList`. Queries are lazily executed, meaning they only run when necessary.

```python
# The query is not executed until you access the data
print(len(shots))           # Executes the query and prints the number of shots
```

You can manually execute the query using the `execute()` method.

```python
# Manually execute the query
shots.execute()
```

### Iteration and Access

You can iterate over an `EntityList` or access individual entities by index.

```python
# Iterate over shots
for shot in shots:
    print(shot.code)

# Access by index
first_shot = shots[0]
```

### Fetching Custom Columns

If entities have custom columns, you can fetch them using the `fetch_custom_columns()` method.

```python
# Fetch custom columns for all entities in the list
shots.fetch_custom_columns()
```

---

---

## Advanced Topics

### Relationships

Entities in the Qshot system can have relationships with other entities.

#### One-to-Many

An example of a one-to-many relationship is a `Sequence` having multiple `Shots`.

```python
# Fetch shots related to a sequence
sequence = find_one('Sequence', id=10)
shots = sequence._fetch_one_to_many('Shot')
```

#### Many-to-Many

An example of a many-to-many relationship is `Tasks` assigned to multiple `Users`.

```python
# Fetch users related to a task
task = find_one('Task', id=20)
users = task._fetch_many_to_many('User')
```

#### Fetching Related Entities

Use the `_fetch_one_to_many` and `_fetch_many_to_many` methods to fetch related entities.

```python
# One-to-many
related_entities = entity._fetch_one_to_many(link_type='Shot')

# Many-to-many
related_entities = entity._fetch_many_to_many(other_type='User')
```

#### Setting Relationships

You can set relationships manually using the `set_relationship_attr` method.

```python
# Set the 'shots' attribute on a sequence
sequence.set_relationship_attr('shots', shots_list, use_list=True)
```

### Caching

Entities may cache related data to avoid redundant database queries. Use the `use_cache` parameter to control caching behavior.

```python
# Fetch parent entity without using cache
parent = entity.fetch_m2o_single('Project', use_cache=False)
```

### Performance Considerations

- **Lazy Execution:** Queries are lazily executed. Accessing the length or iterating over an `EntityList` triggers execution.
- **Batch Updates:** Use `Entity.commit()` to batch multiple updates in a single transaction.
- **Custom Columns:** Fetching custom columns may incur additional database queries.

---

## Examples

### Example 1: Fetching Shots in a Project

```python
from qshot.api import find

# Find all shots in a specific project
shots = find('Shot', project='my_project')

# Iterate over the shots
for shot in shots:
    print(f"Shot ID: {shot.id}, Code: {shot.code}")
```

### Example 2: Updating an Entity and Committing Changes

```python
from qshot.api import find_one, Entity

# Fetch a shot
shot = find_one('Shot', id=123)

# Update the status
shot.setattr('status', 'Completed')

# Commit changes
Entity.commit()
```

### Example 3: Fetching Related Entities (One-to-Many)

```python
from qshot.api import find_one

# Fetch a sequence
sequence = find_one('Sequence', id=10)

# Fetch related shots
shots = sequence._fetch_one_to_many('Shot')

# Access shots
for shot in shots:
    print(shot.code)
```

### Example 4: Fetching Related Entities (Many-to-Many)

```python
from qshot.api import find_one

# Fetch a task
task = find_one('Task', id=20)

# Fetch assigned users
users = task._fetch_many_to_many('User')

# Access users
for user in users:
    print(user.name)
```