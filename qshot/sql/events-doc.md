# Events

Module handling SQLAlchemy events for logging and tracking database changes.

Installs event listeners for various SQLAlchemy ORM events, such as
``before_insert``, ``before_update``, and ``after_commit``. The events trigger
operations such as data validation, logging, and project ID tracking.

* ``before_insert``         Handles operations before an INSERT statement is executed.
                          Installed at the end of this module.

* ``before_update``         Handles operations before an UPDATE statement is executed.
                          Installed at the end of this module.

* ``after_commit``          Executes post-commit activities, mainly for finalizing logs.
                          Installed by ``session.init()``.

* ``set``                   Handles changes in attribute values within ORM-mapped objects.
                          Installed at the end of ``model``.


Usage Notes:
- The module makes extensive use of SQLAlchemy's event system to intercept and act upon certain
  database operations.
- Deprecated/unused events are still in the code for legacy reasons but are marked as dead.


See http://docs.sqlalchemy.org/en/latest/orm/events.html for details about SqlAlchemy events.


 ``before_flush`` is curently not in use.

 Additionally, ``ChildrenAttributeExtension`` is added by ``qshot.sql.helpers.setup_one_to_many()``,
 and ``AttributeExtension_ManyToMany`` is SUPPOSED to be added by  by ``qshot.sql.helpers.setup_many_to_many``.
 These two are deader than Jimmy Hoffa and will be replaced with `event.listen()` API.

    # Edit 2015-01-12: Now we have almost 4 million records.
    # Edit 2016-11-30: 8 million
    # Edit 2020-12-05: All time total 113 million, though deleted most so real number
                       at the moment is 37 million
    # Edit 2023-09-13: All time total 155, current number 36 million
    # Edit 2024-09-19: All time total 160 million, current number 4 million rows

## TODO
Reimplement event logging for relationships:
   - `AttributeExtension_ManyToMany` and `ChildrenAttributeExtension` both use `AttributeExtension`,
     which is deprecated in SQLAlchemy.
   - Transition to the `event.listen()` API for managing relationship event logging.
   - Ensure that relationship event logging covers both additions and removals.
   - Each side of a relationship change (add/remove) must log separate entries in the eventlog table.


Possibly replace `before_update` with `before_flush`
   - Evaluate if using `before_flush` will provide better control for capturing multiple object
     updates in a session.
   - If `before_flush` is required for batch updates, implement, but do not replace unless absolutely necessary.


3. Reimplement Note Count and some Task functionality:
   - Refactor the `set_count_notes` method to work with the current ORM structure.
   - Ensure note counting for Tasks is accurate and optimized.
   - Revise other Task-related functionality that may depend on outdated logic or dead code.

Optimize performance of event logging:
   - Large volumes of events are generated (up to millions of records). Optimize the performance
     of logging large sets of events, especially for bulk inserts and updates.
   - Investigate batch logging or deferred writes for cases where multiple events are triggered in
     a single flush.

6. Add error handling for event logging failures:
   - Ensure that the failure to create an `EventLog` entry does not prevent the transaction from
     completing.
   - Implement fallback mechanisms, such as logging to a file or external system, in case event logging fails.

7. Unit tests for event listeners:
   - Add comprehensive unit tests for event listeners (`before_insert`, `before_update`, and potential `before_flush`).
   - Ensure all event listeners properly log events and handle different edge cases, such as missing fields, invalid relationships, etc.


## get users and stuff

### def get_user():
Retrieves the current user for logging purposes.

If the `_FUCKING_USERNAME_HACKSHIT` global is set, it returns that as the username.
Otherwise, retrieves the currently logged-in user from `qshot.LoggedInUser`.

Returns tuple: `(username, user object or None)`

### def get_user2():
Retrieves the current user, with fallback logic for special cases.

If the system environment variable 'USER' is 'root' or the REST API is used,
it defaults the username to 'qapi'. Otherwise, it retrieves the currently logged-in user.

Returns str: `username`

### def _is_admin(username):
Checks whether the provided username belongs to an admin
(name starts with 'qshot' or 'qclean').



## before_update

Event listener for the 'before_update' SQLAlchemy event.

This function is triggered before an UPDATE statement is executed for a given ORM-mapped
object. It performs various operations to ensure the object is updated correctly, including
updating user fields, setting timestamps, and handling custom logic for `Task` objects.

**Responsibilities**:

1. **Task-specific logic**:
	- If the target is a `Task`, calls `_set_usernames` to ensure the usernames
	  are properly set before the update.

2. **User and Timestamp Management**:
	- Sets the current user and updates the `updated_at` and `updated_by_str`
	  fields on the target.

**References**:
For more information on the SQLAlchemy `before_update` event, see:
http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.MapperEvents.before_update

Args:
	mapper: The SQLAlchemy mapper handling the object.
	connection: SQLAlchemy connection object.
	target: The target object being updated (a `qshot.sql.model` ORM-mapped instance).


## before_insert
Receive an object instance before an INSERT statement is emitted.

This function is triggered by SQLAlchemy before an INSERT statement is issued
for the target object. The `before_insert` event occurs *before* the actual database
commit but *after* all field validations have been performed.

**Responsibilities:**

1. **EventLog Bypass**:
   Returns immediately if the target object is an `EventLog` object.
2. **Target Type Check**:
   Returns immediately if the target object is not an instance of `qshot.sql.base.Base`.
3. **Required Fields**:
    - If the `code` field is present in the model but not set on the target,
      a `RequiredFieldMissing` exception is raised.
    - If `project_id` is required but not set on the target (for entities where
      a project is mandatory), a `RequiredFieldMissing` exception is raised.
    - If the target is a `Task` object:
      * `_set_usernames` is called to set the usernames.
      * If `status` is not defined, it raises an exception or defaults to an empty string.
4. **Timestamps**:
    - If the `created_at` field exists but is not set, an error is raised.
      This usually occurs when the `__init__` method of the class hasn't
      been properly called.
5. **Event Logging**:
    - If event logging is enabled, an entry in the `EventLog` table is created
      for the insert event. The log records the entity, the event type (`create`),
      and marks the old and new values as `None`.

**Raises:**
    - `RequiredFieldMissing`: If critical fields like `code` or `project_id` are not set.

For more information, see:
http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.MapperEvents.before_insert

Args:
    mapper: The SQLAlchemy mapper that is managing the target object.
    connection: The SQLAlchemy connection used to communicate with the database.
    target: The object being inserted into the database (instance of a mapped class).

## set_
Called immediately when any attribute is set on a record, but after any validators have been called.
It creates an EventLog entry for the attribute change.

Args:
    target (table object): The target ORM object whose attribute is being set.
    new_value (mixed): The new value being set.
    old_value (mixed): The previous value being replaced.
    initiator (object): The event initiator (contains information about the column being modified).

Returns: The new value (or a modified version of it, if applicable).

----------------------------------------------------------------------------
Example: ::

       shot = Shot('test')
       shot.add_to_session()
       shot.commit()

 In the above example, the following values will be passed to ``set``
* **target** = ``Shot(code='None', id=None``
* **new_value** = *'test'*
* **old_value** = ``None``
* **initiator** - ``initiator.key`` = *'code'*

https://docs.sqlalchemy.org/en/20/orm/events.html#sqlalchemy.orm.AttributeEvents.set


## after_commit
Executes after a commit has occurred.
	Note that this may not be per-flush if a longer running transaction is ongoing.

For newly created records, we modify the existing EventLog entry's text
so that we get the correct record id and code - this won't be set properly
until the new record has been committed. We then commit the EventLog entries.

http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.SessionEvents.after_commit

## write_cache(events):
Fucking ugly hack that updates the studio project cache file in a separate process."""



## eventlog_entry
Creates an EventLog entry for a given entity change.

* Args:
    - `entity`: The entity being changed (ORM-mapped instance).
    - `attribute_name`: Name of the attribute being changed.
    - `event_type`: Type of event (e.g., 'create', 'update').
    - `old_value`: The old value of the attribute.
    - `new_value`: The new value of the attribute.
    - 
## ChildrenAttributeExtension(AttributeExtension):
This class extended the now-deprecated AttributeExtension to manage and
	log changes in one-to-many relationships. It specifically handled the
	addition, removal, or setting of child objects in a parent-child
	relationship.

The `make_event` method in this class was responsible for creating
`EventLog` records whenever a child entity in a one-to-many relationship
was appended, removed, or replaced. The method captured detailed data
about the parent-child relationship change and stored it in the
`EventLog`.

#### Data Logged in `EventLog`:

1.  **Event Type**:

    -   Logged as `'set_one2many'` when a new child was set in place of an old child.
    -   Logged as `'append_one2many'` when a child was added to the parent.
    -   Logged as `'remove_one2many'` when a child was removed from the parent.
2.  **Parent Entity Details**:
    -   **`parent`**: The parent object whose relationship to the child was being modified.
    -   **`parent.__tablename__`**: The name of the table representing the parent entity.
    -   **`back_populates`**: The reverse attribute on the child entity that referred back to the parent.
3.  **Child Entity Details**:
    -   **`child`**: The new child object being appended, set, or removed.
    -   **`oldchild`**: The previous child object being replaced (if applicable).
    -   **`child.__tablename__`**: The table name of the child entity being added or removed.
4.  **User Information**:
    -   **`user`**: The username of the user responsible for the change.
    -   **`get_user()`**: This function was used to retrieve the current user.
          If a global override (`_FUCKING_USERNAME_HACKSHIT`) was set, it returned that;
          otherwise, it fetched the currently logged-in user from `qshot.LoggedInUser`.
5.  **Description** (Partial):
    - Ignore. Even more deprecated than the rest of this piss
6.  **Custom Fields in `EventLog`**:
    -   **`created_at`**: Timestamp of when the event was created.
    -   **`user`**: Username responsible for the action.
    -   **`entity_type`**: The type of the entity being modified (e.g., the parent entity).
    -   **`entity_id`**: The ID of the parent entity (if available at this stage).
    -   **`entity_name`**: A shortened name of the entity (usually the `code` field if available).
    -   **`attribute_name`**: The name of the relationship being modified.
    -   **`old_value`**: The old child entity, when replacing one child with another.
    -   **`new_value`**: The new child entity, when appending or setting a child.
    -   **`PARENT_ENTITY`**: The parent entity object itself.
    -   **`CHILD_ENTITY`**: The child entity object itself (both old and new).

The events logged here were used to track relationship changes between a
parent and its children and ensure that any modifications in these
relationships were logged with specific details about both the parent
and child. 

## AttributeExtension_ManyToMany
**DEPRECATED LIKE FUCK**

This class extended AttributeExtension to manage events related to
many-to-many relationships between entities. It handled cases where an
entity had multiple relationships with another entity type, such as
linking tasks to multiple notes or other entities.

The `make_event` method in this class was used to create `EventLog`
entries whenever an entity was appended, removed, or set in a
many-to-many relationship. This was particularly important for logging
changes between entities like `Task` and `Note`, which could have
many-to-many relationships with other entities.

#### Data Logged in `EventLog`:

1.  **Event Type**:
-   Logged as `'append_many2many'` when an entity was added to a many-to-many collection.
-   Logged as `'remove_many2many'` when an entity was removed from the collection.
-   Logged as `'set_many2many'` when an existing entity was replaced in the relationship.
2.  **Parent and Child Entity Details**:
-   **`parent`**: The parent entity whose many-to-many relationship was being modified (e.g., a `Task`).
-   **`child`**: The entity being added or removed from the many-to-many collection (e.g., a `Note`).
-   **`oldchild`**: The old entity being replaced (if applicable).
-   **`parent.__tablename__`**: The table name of the parent entity.
-   **`child.__tablename__`**: The table name of the child entity.
3.  **User Information**:
-   **`user`**: The username of the user responsible for the change.
-   **`get_user()`**: As with the one-to-many case, this function retrieved the current user.
4.  **Description**:
-   Ignore. Really realy deprecated as FUCK
5.  **Custom Fields in `EventLog`**:
-   **`created_at`**: Timestamp of when the event was created.
-   **`user`**: Username responsible for the action.
-   **`entity_type`**: The type of the entity being modified (e.g., the parent entity).
-   **`attribute_name`**: The relationship being modified.
-   **`PARENT_ENTITY`**: The parent entity object.
-   **`CHILD_ENTITY`**: The child entity object.

#### Special Cases for `Task` and `Note`:

-   **Handling of `Task` and `Note`**:
-   When a `Task` was the parent entity and a `Note` was the child entity,
the `__TASK__CHANGED_NOTES__` flag was set on the `Task`. This was a signal
indicating that the task’s notes had changed and that subsequent processes
(like note counting) should be triggered.
-   If the parent was a `Note`, the specific `key` (relationship attribute)
like `'tasks'`, `'shots'`, or `'assets'` was used to trigger additional
logic. However, this handling was largely incomplete or dead. 
- 
## set_count_notes
This function recalculated the number of notes linked to a task. It
was triggered after changes to a task’s notes, typically as part of a
maintenance process that updated the task’s note count.

-   **Details**:

    -   It called a maintenance script (`task_set_notecount`) to recalculate the number of notes.
    -   After the count was updated, the `__TASK__CHANGED_NOTES__` flag was removed from the task, signaling that the note count was now up-to-date.
	 

## _install_table_events
Installs event listeners for table-level events.

This function sets up attribute event listeners for every column of the tables
in the database, allowing for real-time tracking of changes in ORM-mapped objects.

Args:
    TABLES (dict): A dictionary of table classes from the ORM mapping.
