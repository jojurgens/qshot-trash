

The `Base` class serves as the foundational class for all SQLAlchemy
models in the system. It provides core functionality for object creation,
database interaction, and serialization, abstracting common patterns used
throughout the system.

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


## Relationships

| This Side | Other Side | Type | Primary Join |
| ------------ | ---------- | ----------------- | ----------- |
| **Asset** |  |  |  |
| `Asset.customcolumns` | `CustomColumn.asset` | *o2m* | `Asset.id`, `CustomColumn.asset_id` |
| `Asset.files` | `Assetfile.asset` | *o2m* | `Asset.id`, `Assetfile.asset_id` |
| `Asset.notes` | `Note.assets` | *m2m* | `Asset.id`, `x_Note_Asset.Asset_id` |
| `Asset.project` | `Project.assets` | *m2o* | `Asset.project_id`, `Project.id` |
| `Asset.project_files` | `ProjectFile.assets` | *m2m* | `Asset.id`, `x_Asset_ProjectFile.Asset_id` |
| `Asset.publish_events` | `PublishEvent.assets` | *m2m* | `Asset.id`, `x_Asset_PublishEvent.Asset_id` |
| `Asset.scenes` | `Scene.assets` | *m2m* | `Asset.id`, `x_Scene_Asset.Asset_id` |
| `Asset.sequences` | `Sequence.assets` | *m2m* | `Asset.id`, `x_Sequence_Asset.Asset_id` |
| `Asset.shots` | `Shot.assets` | *m2m* | `Asset.id`, `x_Shot_Asset.Asset_id` |
| `Asset.slates` | `Slate.assets` | *m2m* | `Asset.id`, `x_Slate_Asset.Asset_id` |
| `Asset.tasks` | `Task.asset` | *o2m* | `Asset.id`, `Task.asset_id` |
| **Assetfile** |  |  |  |
| `Assetfile.asset` | `Asset.files` | *m2o* | `Assetfile.asset_id`, `Asset.id` |
| `Assetfile.candidate` | `Candidate.files` | *m2o* | `Assetfile.candidate_id`, `Candidate.id` |
| `Assetfile.lightsetup` | `SmLightSetup.files` | *m2o* | `Assetfile.smlightsetup_id`, `SmLightSetup.id` |
| `Assetfile.notes` | `Note.assetfiles` | *m2m* | `Assetfile.id`, `x_Note_Assetfile.Assetfile_id` |
| `Assetfile.project` | `Project.assetfiles` | *m2o* | `Assetfile.project_id`, `Project.id` |
| `Assetfile.sequence` | `Sequence.files` | *m2o* | `Assetfile.sequence_id`, `Sequence.id` |
| `Assetfile.shot` | `Shot.files` | *m2o* | `Assetfile.shot_id`, `Shot.id` |
| `Assetfile.slate` | `Slate.files` | *m2o* | `Assetfile.slate_id`, `Slate.id` |
| `Assetfile.take` | `Take.files` | *m2o* | `Assetfile.take_id`, `Take.id` |
| `Assetfile.task` | `Task.files` | *m2o* | `Assetfile.task_id`, `Task.id` |
| **Audiofile** |  |  |  |
| `Audiofile.shot` | `Shot.audio_file` | *o2o* | `Audiofile.shot_id`, `Shot.id` |
| `Audiofile.take` | `Take.audio_file` | *o2o* | `Audiofile.take_id`, `Take.id` |
| **Candidate** |  |  |  |
| `Candidate.files` | `Assetfile.candidate` | *o2m* | `Candidate.id`, `Assetfile.candidate_id` |
| **ColumnSchema** |  |  |  |
| `ColumnSchema.customcolumns` | `CustomColumn.schema` | *o2m* | `ColumnSchema.id`, `CustomColumn.schema_id` |
| `ColumnSchema.project` | `Project.columnschemas` | *m2o* | `ColumnSchema.project_id`, `Project.id` |
| **Computer** |  |  |  |
| `Computer.user` | `User.computers` | *m2o* | `Computer.user_id`, `User.id` |
| **Config** |  |  |  |
| `Config.project` | `Project.dconfig` | *m2o* | `Config.project_id`, `Project.id` |
| `Config.user` | `User.dconfig` | *m2o* | `Config.user_id`, `User.id` |
| **CustomColumn** |  |  |  |
| `CustomColumn.asset` | `Asset.customcolumns` | *m2o* | `CustomColumn.asset_id`, `Asset.id` |
| `CustomColumn.project` | `Project.customcolumns` | *m2o* | `CustomColumn.project_id`, `Project.id` |
| `CustomColumn.schema` | `ColumnSchema.customcolumns` | *m2o* | `CustomColumn.schema_id`, `ColumnSchema.id` |
| `CustomColumn.sequence` | `Sequence.customcolumns` | *m2o* | `CustomColumn.sequence_id`, `Sequence.id` |
| `CustomColumn.shot` | `Shot.customcolumns` | *m2o* | `CustomColumn.shot_id`, `Shot.id` |
| `CustomColumn.take` | `Take.customcolumns` | *m2o* | `CustomColumn.take_id`, `Take.id` |
| `CustomColumn.version` | `Version.customcolumns` | *m2o* | `CustomColumn.version_id`, `Version.id` |
| **CutItem** |  |  |  |
| `CutItem.cutlist` | `Cutlist.cut_items` | *m2o* | `CutItem.cutlist_id`, `Cutlist.id` |
| `CutItem.play_item` | `PlayItem.cut` | *o2o* | `CutItem.playitem_id`, `PlayItem.id` |
| `CutItem.playlist` | `Playlist.cut_items` | *m2o* | `CutItem.playlist_id`, `Playlist.id` |
| `CutItem.project` | `Project.cutitems` | *m2o* | `CutItem.project_id`, `Project.id` |
| `CutItem.sequence` | `Sequence.cutitems` | *m2o* | `CutItem.sequence_id`, `Sequence.id` |
| `CutItem.shot` | `Shot.cutitems` | *m2o* | `CutItem.shot_id`, `Shot.id` |
| `CutItem.version` | `Version.cut_items` | *m2o* | `CutItem.version_id`, `Version.id` |
| **Cutlist** |  |  |  |
| `Cutlist.cut_items` | `CutItem.cutlist` | *o2m* | `Cutlist.id`, `CutItem.cutlist_id` |
| `Cutlist.play_items` | `PlayItem.cutlist` | *o2m* | `Cutlist.id`, `PlayItem.cutlist_id` |
| `Cutlist.playlist` | `Playlist.cutlist` | *o2o* | `Cutlist.playlist_id`, `Playlist.id` |
| `Cutlist.project` | `Project.cutlists` | *m2o* | `Cutlist.project_id`, `Project.id` |
| `Cutlist.sequences` | `Sequence.cutlists` | *m2m* | `Cutlist.id`, `x_Sequence_Cutlist.Cutlist_id` |
| `Cutlist.shots` | `Shot.cutlists` | *m2m* | `Cutlist.id`, `x_Shot_Cutlist.Cutlist_id` |
| `Cutlist.versions` | `Version.cutlists` | *m2m* | `Cutlist.id`, `x_Version_Cutlist.Cutlist_id` |
| **Department** |  |  |  |
| `Department.positions` | `Position.department` | *o2m* | `Department.id`, `Position.department_id` |
| `Department.roles` | `Role.department` | *o2m* | `Department.id`, `Role.department_id` |
| **Movie** |  |  |  |
| `Movie.notes` | `Note.movies` | *m2m* | `Movie.id`, `x_Note_Movie.Movie_id` |
| `Movie.project` | `Project.movies` | *m2o* | `Movie.project_id`, `Project.id` |
| `Movie.sequence` | `Sequence.movies` | *m2o* | `Movie.sequence_id`, `Sequence.id` |
| `Movie.shot` | `Shot.movies` | *m2o* | `Movie.shot_id`, `Shot.id` |
| `Movie.version` | `Version.movie` | *o2o* | `Movie.version_id`, `Version.id` |
| **Note** |  |  |  |
| `Note.assetfiles` | `Assetfile.notes` | *m2m* | `Note.id`, `x_Note_Assetfile.Note_id` |
| `Note.assets` | `Asset.notes` | *m2m* | `Note.id`, `x_Note_Asset.Note_id` |
| `Note.movies` | `Movie.notes` | *m2m* | `Note.id`, `x_Note_Movie.Note_id` |
| `Note.project` | `Project.notes` | *m2o* | `Note.project_id`, `Project.id` |
| `Note.replies` | `Reply.note` | *o2m* | `Note.id`, `Reply.note_id` |
| `Note.scenes` | `Scene.notes` | *m2m* | `Note.id`, `x_Note_Scene.Note_id` |
| `Note.sequences` | `Sequence.notes` | *m2m* | `Note.id`, `x_Note_Sequence.Note_id` |
| `Note.shots` | `Shot.notes` | *m2m* | `Note.id`, `x_Note_Shot.Note_id` |
| `Note.slates` | `Slate.notes` | *m2m* | `Note.id`, `x_Slate_Note.Note_id` |
| `Note.takes` | `Take.notes` | *m2m* | `Note.id`, `x_Note_Take.Note_id` |
| `Note.tasks` | `Task.notes` | *m2m* | `Note.id`, `x_Note_Task.Note_id` |
| `Note.versions` | `Version.notes` | *m2m* | `Note.id`, `x_Note_Version.Note_id` |
| **PlayItem** |  |  |  |
| `PlayItem.cut` | `CutItem.play_item` | *o2o* | `PlayItem.id`, `CutItem.playitem_id` |
| `PlayItem.cutlist` | `Cutlist.play_items` | *m2o* | `PlayItem.cutlist_id`, `Cutlist.id` |
| `PlayItem.playlist` | `Playlist.play_items` | *m2o* | `PlayItem.playlist_id`, `Playlist.id` |
| `PlayItem.project` | `Project.playitems` | *m2o* | `PlayItem.project_id`, `Project.id` |
| `PlayItem.sequence` | `Sequence.playitems` | *m2o* | `PlayItem.sequence_id`, `Sequence.id` |
| `PlayItem.shot` | `Shot.playitems` | *m2o* | `PlayItem.shot_id`, `Shot.id` |
| `PlayItem.version` | `Version.play_items` | *m2o* | `PlayItem.version_id`, `Version.id` |
| **Playlist** |  |  |  |
| `Playlist.cut_items` | `CutItem.playlist` | *o2m* | `Playlist.id`, `CutItem.playlist_id` |
| `Playlist.cutlist` | `Cutlist.playlist` | *o2o* | `Playlist.id`, `Cutlist.playlist_id` |
| `Playlist.play_items` | `PlayItem.playlist` | *o2m* | `Playlist.id`, `PlayItem.playlist_id` |
| `Playlist.project` | `Project.playlists` | *m2o* | `Playlist.project_id`, `Project.id` |
| `Playlist.sequences` | `Sequence.playlists` | *m2m* | `Playlist.id`, `x_Sequence_Playlist.Playlist_id` |
| `Playlist.shots` | `Shot.playlists` | *m2m* | `Playlist.id`, `x_Shot_Playlist.Playlist_id` |
| `Playlist.versions` | `Version.playlists` | *m2m* | `Playlist.id`, `x_Version_Playlist.Playlist_id` |
| **Position** |  |  |  |
| `Position.department` | `Department.positions` | *m2o* | `Position.department_id`, `Department.id` |
| `Position.project` | `Project.positions` | *m2o* | `Position.project_id`, `Project.id` |
| `Position.role` | `Role.positions` | *m2o* | `Position.role_id`, `Role.id` |
| `Position.user` | `User.positions` | *m2o* | `Position.user_id`, `User.id` |
| **Project** |  |  |  |
| `Project.assetfiles` | `Assetfile.project` | *o2m* | `Project.id`, `Assetfile.project_id` |
| `Project.assets` | `Asset.project` | *o2m* | `Project.id`, `Asset.project_id` |
| `Project.columnschemas` | `ColumnSchema.project` | *o2m* | `Project.id`, `ColumnSchema.project_id` |
| `Project.customcolumns` | `CustomColumn.project` | *o2m* | `Project.id`, `CustomColumn.project_id` |
| `Project.cutitems` | `CutItem.project` | *o2m* | `Project.id`, `CutItem.project_id` |
| `Project.cutlists` | `Cutlist.project` | *o2m* | `Project.id`, `Cutlist.project_id` |
| `Project.dconfig` | `Config.project` | *o2m* | `Project.id`, `Config.project_id` |
| `Project.movies` | `Movie.project` | *o2m* | `Project.id`, `Movie.project_id` |
| `Project.notes` | `Note.project` | *o2m* | `Project.id`, `Note.project_id` |
| `Project.playitems` | `PlayItem.project` | *o2m* | `Project.id`, `PlayItem.project_id` |
| `Project.playlists` | `Playlist.project` | *o2m* | `Project.id`, `Playlist.project_id` |
| `Project.positions` | `Position.project` | *o2m* | `Project.id`, `Position.project_id` |
| `Project.project_costs` | `ProjectCost.project` | *o2m* | `Project.id`, `ProjectCost.project_id` |
| `Project.projectfiles` | `ProjectFile.project` | *o2m* | `Project.id`, `ProjectFile.project_id` |
| `Project.publishevents` | `PublishEvent.project` | *o2m* | `Project.id`, `PublishEvent.project_id` |
| `Project.scenes` | `Scene.project` | *o2m* | `Project.id`, `Scene.project_id` |
| `Project.schemacolumndefaults` | `SchemaColumnDefault.project` | *o2m* | `Project.id`, `SchemaColumnDefault.project_id` |
| `Project.sequences` | `Sequence.project` | *o2m* | `Project.id`, `Sequence.project_id` |
| `Project.services` | `ProjectService.project` | *o2m* | `Project.id`, `ProjectService.project_id` |
| `Project.shotgroups` | `Shotgroup.project` | *o2m* | `Project.id`, `Shotgroup.project_id` |
| `Project.shots` | `Shot.project` | *o2m* | `Project.id`, `Shot.project_id` |
| `Project.slates` | `Slate.project` | *o2m* | `Project.id`, `Slate.project_id` |
| `Project.smlightsetups` | `SmLightSetup.project` | *o2m* | `Project.id`, `SmLightSetup.project_id` |
| `Project.stuffs` | `Stuff.project` | *o2m* | `Project.id`, `Stuff.project_id` |
| `Project.takes` | `Take.project` | *o2m* | `Project.id`, `Take.project_id` |
| `Project.taskgroups` | `TaskGroup.project` | *o2m* | `Project.id`, `TaskGroup.project_id` |
| `Project.tasks` | `Task.project` | *o2m* | `Project.id`, `Task.project_id` |
| `Project.taskworks` | `TaskWork.project` | *o2m* | `Project.id`, `TaskWork.project_id` |
| `Project.versions` | `Version.project` | *o2m* | `Project.id`, `Version.project_id` |
| **ProjectCost** |  |  |  |
| `ProjectCost.project` | `Project.project_costs` | *m2o* | `ProjectCost.project_id`, `Project.id` |
| **ProjectFile** |  |  |  |
| `ProjectFile.assets` | `Asset.project_files` | *m2m* | `ProjectFile.id`, `x_Asset_ProjectFile.ProjectFile_id` |
| `ProjectFile.children` | `ProjectFile.parents` | *m2m* | `ProjectFile.id`, `x_projectfile_self.parent_id` |
| `ProjectFile.parents` | `ProjectFile.children` | *m2m* | `ProjectFile.id`, `x_projectfile_self.child_id` |
| `ProjectFile.project` | `Project.projectfiles` | *m2o* | `ProjectFile.project_id`, `Project.id` |
| `ProjectFile.publish_events` | `PublishEvent.files` | *m2m* | `ProjectFile.id`, `x_PublishEvent_ProjectFile.ProjectFile_id` |
| `ProjectFile.scenes` | `Scene.project_files` | *m2m* | `ProjectFile.id`, `x_Scene_ProjectFile.ProjectFile_id` |
| `ProjectFile.sequences` | `Sequence.project_files` | *m2m* | `ProjectFile.id`, `x_Sequence_ProjectFile.ProjectFile_id` |
| `ProjectFile.shots` | `Shot.project_files` | *m2m* | `ProjectFile.id`, `x_Shot_ProjectFile.ProjectFile_id` |
| **ProjectService** |  |  |  |
| `ProjectService.project` | `Project.services` | *m2o* | `ProjectService.project_id`, `Project.id` |
| `ProjectService.service` | `Service.prject_service` | *m2o* | `ProjectService.service_id`, `Service.id` |
| **PublishEvent** |  |  |  |
| `PublishEvent.assets` | `Asset.publish_events` | *m2m* | `PublishEvent.id`, `x_Asset_PublishEvent.PublishEvent_id` |
| `PublishEvent.files` | `ProjectFile.publish_events` | *m2m* | `PublishEvent.id`, `x_PublishEvent_ProjectFile.PublishEvent_id` |
| `PublishEvent.project` | `Project.publishevents` | *m2o* | `PublishEvent.project_id`, `Project.id` |
| `PublishEvent.scenes` | `Scene.publish_events` | *m2m* | `PublishEvent.id`, `x_Scene_PublishEvent.PublishEvent_id` |
| `PublishEvent.sequences` | `Sequence.publish_events` | *m2m* | `PublishEvent.id`, `x_Sequence_PublishEvent.PublishEvent_id` |
| `PublishEvent.shots` | `Shot.publish_events` | *m2m* | `PublishEvent.id`, `x_Shot_PublishEvent.PublishEvent_id` |
| **Renderjob** |  |  |  |
| `Renderjob.shot` | `Shot.renderjobs` | *m2o* | `Renderjob.shot_id`, `Shot.id` |
| `Renderjob.version` | `Version.renderjobs` | *m2o* | `Renderjob.version_id`, `Version.id` |
| **Reply** |  |  |  |
| `Reply.note` | `Note.replies` | *m2o* | `Reply.note_id`, `Note.id` |
| **Role** |  |  |  |
| `Role.department` | `Department.roles` | *m2o* | `Role.department_id`, `Department.id` |
| `Role.positions` | `Position.role` | *o2m* | `Role.id`, `Position.role_id` |
| **Scene** |  |  |  |
| `Scene.assets` | `Asset.scenes` | *m2m* | `Scene.id`, `x_Scene_Asset.Scene_id` |
| `Scene.notes` | `Note.scenes` | *m2m* | `Scene.id`, `x_Note_Scene.Scene_id` |
| `Scene.project` | `Project.scenes` | *m2o* | `Scene.project_id`, `Project.id` |
| `Scene.project_files` | `ProjectFile.scenes` | *m2m* | `Scene.id`, `x_Scene_ProjectFile.Scene_id` |
| `Scene.publish_events` | `PublishEvent.scenes` | *m2m* | `Scene.id`, `x_Scene_PublishEvent.Scene_id` |
| `Scene.sequence` | `Sequence.scenes` | *m2o* | `Scene.sequence_id`, `Sequence.id` |
| `Scene.shots` | `Shot.scene` | *o2m* | `Scene.id`, `Shot.scene_id` |
| `Scene.tasks` | `Task.scene` | *o2m* | `Scene.id`, `Task.scene_id` |
| **SchemaColumnDefault** |  |  |  |
| `SchemaColumnDefault.project` | `Project.schemacolumndefaults` | *m2o* | `SchemaColumnDefault.project_id`, `Project.id` |
| **Sequence** |  |  |  |
| `Sequence.assets` | `Asset.sequences` | *m2m* | `Sequence.id`, `x_Sequence_Asset.Sequence_id` |
| `Sequence.customcolumns` | `CustomColumn.sequence` | *o2m* | `Sequence.id`, `CustomColumn.sequence_id` |
| `Sequence.cutitems` | `CutItem.sequence` | *o2m* | `Sequence.id`, `CutItem.sequence_id` |
| `Sequence.cutlists` | `Cutlist.sequences` | *m2m* | `Sequence.id`, `x_Sequence_Cutlist.Sequence_id` |
| `Sequence.files` | `Assetfile.sequence` | *o2m* | `Sequence.id`, `Assetfile.sequence_id` |
| `Sequence.movies` | `Movie.sequence` | *o2m* | `Sequence.id`, `Movie.sequence_id` |
| `Sequence.notes` | `Note.sequences` | *m2m* | `Sequence.id`, `x_Note_Sequence.Sequence_id` |
| `Sequence.playitems` | `PlayItem.sequence` | *o2m* | `Sequence.id`, `PlayItem.sequence_id` |
| `Sequence.playlists` | `Playlist.sequences` | *m2m* | `Sequence.id`, `x_Sequence_Playlist.Sequence_id` |
| `Sequence.project` | `Project.sequences` | *m2o* | `Sequence.project_id`, `Project.id` |
| `Sequence.project_files` | `ProjectFile.sequences` | *m2m* | `Sequence.id`, `x_Sequence_ProjectFile.Sequence_id` |
| `Sequence.publish_events` | `PublishEvent.sequences` | *m2m* | `Sequence.id`, `x_Sequence_PublishEvent.Sequence_id` |
| `Sequence.scenes` | `Scene.sequence` | *o2m* | `Sequence.id`, `Scene.sequence_id` |
| `Sequence.shots` | `Shot.sequence` | *o2m* | `Sequence.id`, `Shot.sequence_id` |
| `Sequence.slates` | `Slate.sequences` | *m2m* | `Sequence.id`, `x_Slate_Sequence.Sequence_id` |
| `Sequence.takes` | `Take.sequence` | *o2m* | `Sequence.id`, `Take.sequence_id` |
| `Sequence.tasks` | `Task.sequence` | *o2m* | `Sequence.id`, `Task.sequence_id` |
| `Sequence.versions` | `Version.sequence` | *o2m* | `Sequence.id`, `Version.sequence_id` |
| **Service** |  |  |  |
| `Service.prject_service` | `ProjectService.service` | *o2m* | `Service.id`, `ProjectService.service_id` |
| `Service.user_service` | `UserService.service` | *o2m* | `Service.id`, `UserService.service_id` |
| **Shot** |  |  |  |
| `Shot.assets` | `Asset.shots` | *m2m* | `Shot.id`, `x_Shot_Asset.Shot_id` |
| `Shot.audio_file` | `Audiofile.shot` | *o2o* | `Shot.id`, `Audiofile.shot_id` |
| `Shot.customcolumns` | `CustomColumn.shot` | *o2m* | `Shot.id`, `CustomColumn.shot_id` |
| `Shot.cutitems` | `CutItem.shot` | *o2m* | `Shot.id`, `CutItem.shot_id` |
| `Shot.cutlists` | `Cutlist.shots` | *m2m* | `Shot.id`, `x_Shot_Cutlist.Shot_id` |
| `Shot.files` | `Assetfile.shot` | *o2m* | `Shot.id`, `Assetfile.shot_id` |
| `Shot.movies` | `Movie.shot` | *o2m* | `Shot.id`, `Movie.shot_id` |
| `Shot.notes` | `Note.shots` | *m2m* | `Shot.id`, `x_Note_Shot.Shot_id` |
| `Shot.playitems` | `PlayItem.shot` | *o2m* | `Shot.id`, `PlayItem.shot_id` |
| `Shot.playlists` | `Playlist.shots` | *m2m* | `Shot.id`, `x_Shot_Playlist.Shot_id` |
| `Shot.project` | `Project.shots` | *m2o* | `Shot.project_id`, `Project.id` |
| `Shot.project_files` | `ProjectFile.shots` | *m2m* | `Shot.id`, `x_Shot_ProjectFile.Shot_id` |
| `Shot.publish_events` | `PublishEvent.shots` | *m2m* | `Shot.id`, `x_Shot_PublishEvent.Shot_id` |
| `Shot.renderjobs` | `Renderjob.shot` | *o2m* | `Shot.id`, `Renderjob.shot_id` |
| `Shot.scene` | `Scene.shots` | *m2o* | `Shot.scene_id`, `Scene.id` |
| `Shot.sequence` | `Sequence.shots` | *m2o* | `Shot.sequence_id`, `Sequence.id` |
| `Shot.shotgroup` | `Shotgroup.shots` | *m2o* | `Shot.shotgroup_id`, `Shotgroup.id` |
| `Shot.slates` | `Slate.shots` | *m2m* | `Shot.id`, `x_Slate_Shot.Shot_id` |
| `Shot.takes` | `Take.shots` | *m2m* | `Shot.id`, `x_Shot_Take.Shot_id` |
| `Shot.tasks` | `Task.shot` | *o2m* | `Shot.id`, `Task.shot_id` |
| `Shot.versions` | `Version.shot` | *o2m* | `Shot.id`, `Version.shot_id` |
| **Shotgroup** |  |  |  |
| `Shotgroup.project` | `Project.shotgroups` | *m2o* | `Shotgroup.project_id`, `Project.id` |
| `Shotgroup.shots` | `Shot.shotgroup` | *o2m* | `Shotgroup.id`, `Shot.shotgroup_id` |
| **Slate** |  |  |  |
| `Slate.assets` | `Asset.slates` | *m2m* | `Slate.id`, `x_Slate_Asset.Slate_id` |
| `Slate.files` | `Assetfile.slate` | *o2m* | `Slate.id`, `Assetfile.slate_id` |
| `Slate.notes` | `Note.slates` | *m2m* | `Slate.id`, `x_Slate_Note.Slate_id` |
| `Slate.project` | `Project.slates` | *m2o* | `Slate.project_id`, `Project.id` |
| `Slate.sequences` | `Sequence.slates` | *m2m* | `Slate.id`, `x_Slate_Sequence.Slate_id` |
| `Slate.shots` | `Shot.slates` | *m2m* | `Slate.id`, `x_Slate_Shot.Slate_id` |
| `Slate.smlightsetup` | `SmLightSetup.slates` | *m2o* | `Slate.smlightsetup_id`, `SmLightSetup.id` |
| `Slate.takes` | `Take.slate` | *o2m* | `Slate.id`, `Take.slate_id` |
| `Slate.tasks` | `Task.slate` | *o2m* | `Slate.id`, `Task.slate_id` |
| **Software** |  |  |  |
| `Software.software` | `SoftwareAssignment.software` | *o2m* | `Software.id`, `SoftwareAssignment.software_id` |
| **SoftwareAssignment** |  |  |  |
| `SoftwareAssignment.software` | `Software.software` | *m2o* | `SoftwareAssignment.software_id`, `Software.id` |
| `SoftwareAssignment.user` | `User.software` | *m2o* | `SoftwareAssignment.user_id`, `User.id` |
| **Take** |  |  |  |
| `Take.audio_file` | `Audiofile.take` | *o2o* | `Take.id`, `Audiofile.take_id` |
| `Take.customcolumns` | `CustomColumn.take` | *o2m* | `Take.id`, `CustomColumn.take_id` |
| `Take.files` | `Assetfile.take` | *o2m* | `Take.id`, `Assetfile.take_id` |
| `Take.notes` | `Note.takes` | *m2m* | `Take.id`, `x_Note_Take.Take_id` |
| `Take.project` | `Project.takes` | *m2o* | `Take.project_id`, `Project.id` |
| `Take.sequence` | `Sequence.takes` | *m2o* | `Take.sequence_id`, `Sequence.id` |
| `Take.shots` | `Shot.takes` | *m2m* | `Take.id`, `x_Shot_Take.Take_id` |
| `Take.slate` | `Slate.takes` | *m2o* | `Take.slate_id`, `Slate.id` |
| `Take.versions` | `Version.take` | *o2m* | `Take.id`, `Version.take_id` |
| **Task** |  |  |  |
| `Task.asset` | `Asset.tasks` | *m2o* | `Task.asset_id`, `Asset.id` |
| `Task.files` | `Assetfile.task` | *o2m* | `Task.id`, `Assetfile.task_id` |
| `Task.notes` | `Note.tasks` | *m2m* | `Task.id`, `x_Note_Task.Task_id` |
| `Task.project` | `Project.tasks` | *m2o* | `Task.project_id`, `Project.id` |
| `Task.scene` | `Scene.tasks` | *m2o* | `Task.scene_id`, `Scene.id` |
| `Task.sequence` | `Sequence.tasks` | *m2o* | `Task.sequence_id`, `Sequence.id` |
| `Task.shot` | `Shot.tasks` | *m2o* | `Task.shot_id`, `Shot.id` |
| `Task.slate` | `Slate.tasks` | *m2o* | `Task.slate_id`, `Slate.id` |
| `Task.taskgroup` | `TaskGroup.tasks` | *m2o* | `Task.taskgroup_id`, `TaskGroup.id` |
| `Task.taskwork` | `TaskWork.task` | *o2m* | `Task.id`, `TaskWork.task_id` |
| `Task.users` | `User.tasks` | *m2m* | `Task.id`, `x_Task_User.Task_id` |
| **TaskGroup** |  |  |  |
| `TaskGroup.project` | `Project.taskgroups` | *m2o* | `TaskGroup.project_id`, `Project.id` |
| `TaskGroup.taskgroupdefault` | `TaskGroupDefault.taskgroups` | *m2o* | `TaskGroup.taskgroupdefault_id`, `TaskGroupDefault.id` |
| `TaskGroup.tasks` | `Task.taskgroup` | *o2m* | `TaskGroup.id`, `Task.taskgroup_id` |
| `TaskGroup.taskwork` | `TaskWork.taskgroup` | *o2m* | `TaskGroup.id`, `TaskWork.taskgroup_id` |
| **TaskGroupDefault** |  |  |  |
| `TaskGroupDefault.taskgroups` | `TaskGroup.taskgroupdefault` | *o2m* | `TaskGroupDefault.id`, `TaskGroup.taskgroupdefault_id` |
| **TaskWork** |  |  |  |
| `TaskWork.project` | `Project.taskworks` | *m2o* | `TaskWork.project_id`, `Project.id` |
| `TaskWork.task` | `Task.taskwork` | *m2o* | `TaskWork.task_id`, `Task.id` |
| `TaskWork.taskgroup` | `TaskGroup.taskwork` | *m2o* | `TaskWork.taskgroup_id`, `TaskGroup.id` |
| `TaskWork.taskwork` | `TidsBiffen.taskwork` | *o2m* | `TaskWork.id`, `TidsBiffen.taskwork_id` |
| `TaskWork.user` | `User.taskwork` | *m2o* | `TaskWork.user_id`, `User.id` |
| **TidsBiffen** |  |  |  |
| `TidsBiffen.taskwork` | `TaskWork.taskwork` | *m2o* | `TidsBiffen.taskwork_id`, `TaskWork.id` |
| **User** |  |  |  |
| `User.computers` | `Computer.user` | *o2m* | `User.id`, `Computer.user_id` |
| `User.dconfig` | `Config.user` | *o2m* | `User.id`, `Config.user_id` |
| `User.positions` | `Position.user` | *o2m* | `User.id`, `Position.user_id` |
| `User.services` | `UserService.user` | *o2m* | `User.id`, `UserService.user_id` |
| `User.software` | `SoftwareAssignment.user` | *o2m* | `User.id`, `SoftwareAssignment.user_id` |
| `User.tasks` | `Task.users` | *m2m* | `User.id`, `x_Task_User.User_id` |
| `User.taskwork` | `TaskWork.user` | *o2m* | `User.id`, `TaskWork.user_id` |
| **UserService** |  |  |  |
| `UserService.service` | `Service.user_service` | *m2o* | `UserService.service_id`, `Service.id` |
| `UserService.user` | `User.services` | *m2o* | `UserService.user_id`, `User.id` |
| **Version** |  |  |  |
| `Version.customcolumns` | `CustomColumn.version` | *o2m* | `Version.id`, `CustomColumn.version_id` |
| `Version.cut_items` | `CutItem.version` | *o2m* | `Version.id`, `CutItem.version_id` |
| `Version.cutlists` | `Cutlist.versions` | *m2m* | `Version.id`, `x_Version_Cutlist.Version_id` |
| `Version.movie` | `Movie.version` | *o2o* | `Version.id`, `Movie.version_id` |
| `Version.notes` | `Note.versions` | *m2m* | `Version.id`, `x_Note_Version.Version_id` |
| `Version.play_items` | `PlayItem.version` | *o2m* | `Version.id`, `PlayItem.version_id` |
| `Version.playlists` | `Playlist.versions` | *m2m* | `Version.id`, `x_Version_Playlist.Version_id` |
| `Version.project` | `Project.versions` | *m2o* | `Version.project_id`, `Project.id` |
| `Version.renderjobs` | `Renderjob.version` | *o2m* | `Version.id`, `Renderjob.version_id` |
| `Version.sequence` | `Sequence.versions` | *m2o* | `Version.sequence_id`, `Sequence.id` |
| `Version.shot` | `Shot.versions` | *m2o* | `Version.shot_id`, `Shot.id` |
| `Version.take` | `Take.versions` | *m2o* | `Version.take_id`, `Take.id` |

