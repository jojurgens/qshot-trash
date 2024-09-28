# SQL Model

* The `Base` and `EntityBase`classes are the foundation for all SQLAlchemy
models in Qshot. It provides core functionality for object creation and
querying. The `qshot.sql.base` module also provides mixins for connecting
tables to projects, tasks, sequences, etc - as well as for thumbnail
columns


Key Features:

- **Custom Initialization**: The class overrides the default object
instantiation to allow fetching existing records when an `id` is passed to
the constructor, avoiding redundant object creation. This also ensures
auditing fields (e.g., `created_at`, `updated_at`) are automatically
populated on new instances.

- **Session Management**: The class manages interactions with the
SQLAlchemy session, allowing models to be added to the session and
committed. It also handles session replacement in case of errors or
timeouts, ensuring that operations can recover gracefully in case of
database connection issues.

- **Dynamic Attribute Handling**: The class allows dynamic setting and
fetching of attributes using dict-like syntax (`__getitem__`,
`__setitem__`), and supports handling of relationships between models.

- **Serialization & Extraction**: Objects can be serialized into
dictionaries that remove any SQLAlchemy-specific context, making them safe
for pickling, deep copying, or transmitting through APIs. This includes
handling relationships and simplifying complex attribute structures.

- **Error Handling & Validation**: The class includes built-in error
handling for session commits and attribute validation (such as converting
values to the correct type), providing robustness during database
interactions.

- **Querying**: The class provides methods to query the database, allowing
for complex filters, ordering, and handling of relationships, with
additional logic for handling "retired" records and enforcing session
consistency.


- **EntityBase**:
  Provides basic entity columns such as `id`, `code`, datetimes for when
  each row was created and last updated, and relationships with users
  for creation and updates.
- **ProjectLink_mixin**:
  Adds columns to link an entity to a project, including `projectname` and a foreign key relationship with the `Project` table.
- **SequenceLink_mixin**:
  Adds columns to link an entity to a sequence, including `seqname`
  and a foreign key relationship with the `Sequence` table.
- **ShotLink_mixin**:
  Adds columns to link an entity to a shot, including `shotname`
  and a foreign key relationship with the `Shot` table.
- **Thumbnail_mixin**:
  Adds columns related to thumbnails, handling JSON encoding and
  validation of thumbnail data.


And again:
- `RequiredFieldMissing` - Exception raised when a required field is missing.
- `Base` - Base class for all ORM models, providing common methods and properties.
- `EntityBase` - Inherits from `Base`; includes standard columns like `code`, `created_by`, `retired`, etc.
- `ProjectLink_mixin` - Mixin for entities linked to projects, adding `project_id` and `project` attributes.
- `SequenceLink_mixin` - Mixin for entities linked to sequences, adding `sequence_id` and `sequence` attributes.
- `ShotLink_mixin` - Mixin for entities linked to shots, adding `shot_id` and `shot` attributes.
- `Thumbnail_mixin` - Mixin for entities with thumbnails, handling JSON fields for thumbnails.



| Class               | Column           | Data Type  |
|---------------------|------------------|------------|
| **EntityBase**       | `id`             | int        |
|                     | `code`           | str        |
|                     | `created_by_str` | str        |
|                     | `updated_by_str` | str        |
|                     | `created_at`     | datetime   |
|                     | `updated_at`     | datetime   |
|                     | `retired`        | bool       |
|                     | `created_by_id`  | int        |
|                     | `created_by`     | Relationship |
|                     | `updated_by_id`  | int        |
|                     | `updated_by`     | Relationship |
| **ProjectLink_mixin**| `projectname`    | str        |
|                     | `project_id`     | int        |
|                     | `project`        | Relationship |
| **SequenceLink_mixin**| `seqname`       | str        |
|                     | `sequence_id`    | int        |
|                     | `sequence`       | Relationship |
| **ShotLink_mixin**   | `shotname`       | str        |
|                     | `shot_id`        | int        |
|                     | `shot`           | Relationship |
| **Thumbnail_mixin**  | `_thumbnail`     | str        |
|                     | `_thumbnail2`    | str        |


Usage
-----

The module defines base classes and mixins that are used to build SQLAlchemy models for the QShot system. Here are some sample classes that use these base classes:

.. code-block:: python

    class User(DeclarativeBase):
        __tablename__ = 'User'
        # ... fields and relationships ...

    class Project(EntityBase, DeclarativeBase, Thumbnail_mixin):
        __tablename__ = 'Project'
        # ... fields and relationships ...

    class Task(EntityBase, DeclarativeBase, ProjectLink_mixin, Thumbnail_mixin):
        __tablename__ = 'Task'
        # ... fields and relationships ...

    class Asset(DeclarativeBase):
        __tablename__ = 'Asset'
        # ... fields and relationships ...

    class Sequence(DeclarativeBase):
        __tablename__ = 'Sequence'
        # ... fields and relationships ...

    class Shot(DeclarativeBase):
        __tablename__ = 'Shot'
        # ... fields and relationships ...



## Tables

### **User & Access Management**

- **User**: Represents a system user, storing personal details such as
`firstname`, `lastname`, `login`, and `email`. It includes metadata such
as `active` status and `retired` flags. It has relationships to
`positions`, `computers`, and the `department_assignments` proxy that
links users to departments through their positions.

- **Position**: Connects users to positions in departments or projects.
Each position has a user and references the specific department or project
it is related to.

### **Projects & Tasks**

- **Project**: Stores key information about projects, such as `name`,
`status`, `resolution`, `fps`, `project_type`, and production dates like
`start_date` and `due_date`. It includes file paths (`path_root`,
`path_unc`), storage information, and links to project files.

- **Task**: Represents individual tasks within a project. A task includes
fields like `code`, `step`, `status`, `start_date`, `due_date`, and
work-related metrics such as `bid_days`, `worked`, `remaining`, and
`priority`. It supports complex relations with other entities like users
and task groups.

- **TaskGroup**: Groups tasks within a project. Contains fields such as
`code`, `category`, and `label`. It’s also tied to a specific
`start_date` and `end_date` and can track work logs via relationships with
`TaskWork`.

- **TaskWork**: Logs time and work done on tasks. Attributes include
`hours`, `comment`, `status`, `username`, and the date the work was done.
It links back to tasks and task groups for comprehensive work tracking.

### **Assets**

- **Asset**: Represents a project asset, storing metadata like
`shortname`, `type`, `subtype`, `technique`, and `description`. It tracks
assets across different projects using the `projectname` field. Assets can
be linked to various files and project data.

- **Assetfile**: Stores metadata about files associated with an asset,
including `name`, `type`, `status`, `path`, `file_created`, and
`file_size`. It links to the asset it belongs to and can be organized into
project galleries.

- **ProjectFile**: Similar to `Assetfile`, but for files directly linked
to a project. It stores project-specific paths and metadata such as
`file_size`, `file_modified`, and flags like `published` and `master`.

### **Sequences, Shots, and Takes**

- **Sequence**: Represents a sequence of shots in a project. It includes
fields like `title`, `status`, `description`, `shot_count`,
`cut_duration`, and technical details like `audio`, `time_of_day`, and
`production_order`.

- **Shot**: Represents individual shots within a sequence. Fields include
`title`, `cut_in`, `cut_out`, `edit_in`, `edit_out`, `description`, and
`priority`. Shots track various metadata related to the production phase,
such as dialogue, audio, and screen time.

- **Take**: Usually stop motion take, which is part of a `Slate`, storing
details like `started`, `finished`, `cut_in`, `cut_out`, `status`, and
technical information about the filming setup such as `camera`, `lens`,
`aperture`, and `focus_dist`.

### **Notes & Annotations**

- **Note**: Represents a note or comment attached to an entity (e.g.,
project, asset, shot). Fields include `author`, `status`, `subject`,
`content`, and linked files (`attachment`). Notes track feedback and
issues across the project workflow.

- **Reply**: Replies to notes. Contains fields such as `author`,
`content`, `status`, and whether an email was sent (`mail_sent`).

### **Publishing & Versions**

- **PublishEvent**: Tracks the publishing of files or versions in a
project. Includes metadata such as `path`, `filename`, `variation`,
`version`, `publish` status, and `snapshot` details. Also tracks the
specific software used for publishing and other versioning details.

- **Version**: Represents a version of an asset, sequence, or shot,
tracking information such as `status`, `step`, `usernames`, and technical
fields like `cut_in`, `cut_out`, and `audio`. Each version is tied to its
respective entity (e.g., shot, sequence) and supports multiple versions
over time.

### **Playlists & Cutlists**

- **Playlist**: Stores a list of media items (e.g., shots, sequences) that
are grouped together for review. Fields include `name`, `playlist_type`,
`status`, `description`, and `duration`.

- **Cutlist**: Represents a specific cut of media, storing information
like `name`, `revision_number`, `status`, and associated files such as
`edl`, `xml`, `movie`, and `audio`. Cutlists are tied to the playlist and
track revisions and related media.

- **PlayItem**: Represents an individual item within a playlist. Fields
include `cut_in`, `cut_out`, `source_in`, `source_out`, and `comment`.
Each item links to its respective sequence or shot.

- **CutItem**: Similar to `PlayItem`, but used within a cutlist. Tracks
detailed editing information such as `cut_in`, `cut_out`, `edit_in`, and
`edit_out`, as well as metadata about the source material.

### **Configuration & Schema**

- **Config**: Stores configuration settings for projects or system-wide
settings. Fields include `projectname`, `category`, `key`, `code`,
`value`, `datatype`, and flags like `qshot` (for internal settings) and
`retired`.

- **ColumnSchema**: Defines schema details for columns in the system,
including `name`, `link_type`, `datatype`, `description`, `default_value`,
and whether the column is visible in the UI (`gui_visible`).

- **SchemaColumnDefault**: Stores default values for columns in the
schema. Fields include `entity_type`, `column_name`, `datatype`, and
values for that column.

- **CustomColumn**: Represents user-defined columns that can be added to
entities like `Project`, `Asset`, `Sequence`, and `Shot`. Stores metadata
like `code`, `value`, and the `retired` status of the custom column.

### **Activity Tracking**

- **Activity**: Tracks actions and events performed on entities like
assets, shots, or sequences. It stores metadata such as `projectname`,
`entity_type`, `entity_code`, and relationships to specific entities
(e.g., `shot_id`, `take_id`). It also tracks activity-related data like
`group`, `text`, and `data`.

### **Retired Entities**

- **Retired**: Stores information about retired or archived entities. This
includes `entity_type`, `projectname`, `code`, and whether the entity was
`restored`. It tracks the entity’s `entity_id` and additional archived
data in the `data` field.
