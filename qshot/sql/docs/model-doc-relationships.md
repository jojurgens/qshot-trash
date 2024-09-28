# Model Relationships

## Asset
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `customcolumns` | CustomColumn.asset | *o2m* | Asset.id - CustomColumn.asset_id |  |
| `files` | Assetfile.asset | *o2m* | Asset.id - Assetfile.asset_id |  |
| `notes` | Note.assets | *m2m* | Asset.id - x_Note_Asset.Asset_id | Note.id - x_Note_Asset.Note_id |
| `project` | Project.assets | *m2o* | Asset.project_id - Project.id |  |
| `project_files` | ProjectFile.assets | *m2m* | Asset.id - x_Asset_ProjectFile.Asset_id | ProjectFile.id - x_Asset_ProjectFile.ProjectFile_id |
| `publish_events` | PublishEvent.assets | *m2m* | Asset.id - x_Asset_PublishEvent.Asset_id | PublishEvent.id - x_Asset_PublishEvent.PublishEvent_id |
| `scenes` | Scene.assets | *m2m* | Asset.id - x_Scene_Asset.Asset_id | Scene.id - x_Scene_Asset.Scene_id |
| `sequences` | Sequence.assets | *m2m* | Asset.id - x_Sequence_Asset.Asset_id | Sequence.id - x_Sequence_Asset.Sequence_id |
| `shots` | Shot.assets | *m2m* | Asset.id - x_Shot_Asset.Asset_id | Shot.id - x_Shot_Asset.Shot_id |
| `slates` | Slate.assets | *m2m* | Asset.id - x_Slate_Asset.Asset_id | Slate.id - x_Slate_Asset.Slate_id |
| `tasks` | Task.asset | *o2m* | Asset.id - Task.asset_id |  |

## Assetfile
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `asset` | Asset.files | *m2o* | Assetfile.asset_id - Asset.id |  |
| `candidate` | Candidate.files | *m2o* | Assetfile.candidate_id - Candidate.id |  |
| `lightsetup` | SmLightSetup.files | *m2o* | Assetfile.smlightsetup_id - SmLightSetup.id |  |
| `notes` | Note.assetfiles | *m2m* | Assetfile.id - x_Note_Assetfile.Assetfile_id | Note.id - x_Note_Assetfile.Note_id |
| `project` | Project.assetfiles | *m2o* | Assetfile.project_id - Project.id |  |
| `sequence` | Sequence.files | *m2o* | Assetfile.sequence_id - Sequence.id |  |
| `shot` | Shot.files | *m2o* | Assetfile.shot_id - Shot.id |  |
| `slate` | Slate.files | *m2o* | Assetfile.slate_id - Slate.id |  |
| `take` | Take.files | *m2o* | Assetfile.take_id - Take.id |  |
| `task` | Task.files | *m2o* | Assetfile.task_id - Task.id |  |

## ColumnSchema
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `customcolumns` | CustomColumn.schema | *o2m* | ColumnSchema.id - CustomColumn.schema_id |  |
| `project` | Project.columnschemas | *m2o* | ColumnSchema.project_id - Project.id |  |

## Computer
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `user` | User.computers | *m2o* | Computer.user_id - User.id |  |

## CustomColumn
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `asset` | Asset.customcolumns | *m2o* | CustomColumn.asset_id - Asset.id |  |
| `project` | Project.customcolumns | *m2o* | CustomColumn.project_id - Project.id |  |
| `schema` | ColumnSchema.customcolumns | *m2o* | CustomColumn.schema_id - ColumnSchema.id |  |
| `sequence` | Sequence.customcolumns | *m2o* | CustomColumn.sequence_id - Sequence.id |  |
| `shot` | Shot.customcolumns | *m2o* | CustomColumn.shot_id - Shot.id |  |
| `take` | Take.customcolumns | *m2o* | CustomColumn.take_id - Take.id |  |
| `version` | Version.customcolumns | *m2o* | CustomColumn.version_id - Version.id |  |

## CutItem
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `cutlist` | Cutlist.cut_items | *m2o* | CutItem.cutlist_id - Cutlist.id |  |
| `play_item` | PlayItem.cut | *o2o* | CutItem.playitem_id - PlayItem.id |  |
| `playlist` | Playlist.cut_items | *m2o* | CutItem.playlist_id - Playlist.id |  |
| `project` | Project.cutitems | *m2o* | CutItem.project_id - Project.id |  |
| `sequence` | Sequence.cutitems | *m2o* | CutItem.sequence_id - Sequence.id |  |
| `shot` | Shot.cutitems | *m2o* | CutItem.shot_id - Shot.id |  |
| `version` | Version.cut_items | *m2o* | CutItem.version_id - Version.id |  |

## Cutlist
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `cut_items` | CutItem.cutlist | *o2m* | Cutlist.id - CutItem.cutlist_id |  |
| `play_items` | PlayItem.cutlist | *o2m* | Cutlist.id - PlayItem.cutlist_id |  |
| `playlist` | Playlist.cutlist | *o2o* | Cutlist.playlist_id - Playlist.id |  |
| `project` | Project.cutlists | *m2o* | Cutlist.project_id - Project.id |  |
| `sequences` | Sequence.cutlists | *m2m* | Cutlist.id - x_Sequence_Cutlist.Cutlist_id | Sequence.id - x_Sequence_Cutlist.Sequence_id |
| `shots` | Shot.cutlists | *m2m* | Cutlist.id - x_Shot_Cutlist.Cutlist_id | Shot.id - x_Shot_Cutlist.Shot_id |
| `versions` | Version.cutlists | *m2m* | Cutlist.id - x_Version_Cutlist.Cutlist_id | Version.id - x_Version_Cutlist.Version_id |

## Note
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `assetfiles` | Assetfile.notes | *m2m* | Note.id - x_Note_Assetfile.Note_id | Assetfile.id - x_Note_Assetfile.Assetfile_id |
| `assets` | Asset.notes | *m2m* | Note.id - x_Note_Asset.Note_id | Asset.id - x_Note_Asset.Asset_id |
| `movies` | Movie.notes | *m2m* | Note.id - x_Note_Movie.Note_id | Movie.id - x_Note_Movie.Movie_id |
| `project` | Project.notes | *m2o* | Note.project_id - Project.id |  |
| `replies` | Reply.note | *o2m* | Note.id - Reply.note_id |  |
| `scenes` | Scene.notes | *m2m* | Note.id - x_Note_Scene.Note_id | Scene.id - x_Note_Scene.Scene_id |
| `sequences` | Sequence.notes | *m2m* | Note.id - x_Note_Sequence.Note_id | Sequence.id - x_Note_Sequence.Sequence_id |
| `shots` | Shot.notes | *m2m* | Note.id - x_Note_Shot.Note_id | Shot.id - x_Note_Shot.Shot_id |
| `slates` | Slate.notes | *m2m* | Note.id - x_Slate_Note.Note_id | Slate.id - x_Slate_Note.Slate_id |
| `takes` | Take.notes | *m2m* | Note.id - x_Note_Take.Note_id | Take.id - x_Note_Take.Take_id |
| `tasks` | Task.notes | *m2m* | Note.id - x_Note_Task.Note_id | Task.id - x_Note_Task.Task_id |
| `versions` | Version.notes | *m2m* | Note.id - x_Note_Version.Note_id | Version.id - x_Note_Version.Version_id |

## PlayItem
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `cut` | CutItem.play_item | *o2o* | PlayItem.id - CutItem.playitem_id |  |
| `cutlist` | Cutlist.play_items | *m2o* | PlayItem.cutlist_id - Cutlist.id |  |
| `playlist` | Playlist.play_items | *m2o* | PlayItem.playlist_id - Playlist.id |  |
| `project` | Project.playitems | *m2o* | PlayItem.project_id - Project.id |  |
| `sequence` | Sequence.playitems | *m2o* | PlayItem.sequence_id - Sequence.id |  |
| `shot` | Shot.playitems | *m2o* | PlayItem.shot_id - Shot.id |  |
| `version` | Version.play_items | *m2o* | PlayItem.version_id - Version.id |  |

## Playlist
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `cut_items` | CutItem.playlist | *o2m* | Playlist.id - CutItem.playlist_id |  |
| `cutlist` | Cutlist.playlist | *o2o* | Playlist.id - Cutlist.playlist_id |  |
| `play_items` | PlayItem.playlist | *o2m* | Playlist.id - PlayItem.playlist_id |  |
| `project` | Project.playlists | *m2o* | Playlist.project_id - Project.id |  |
| `sequences` | Sequence.playlists | *m2m* | Playlist.id - x_Sequence_Playlist.Playlist_id | Sequence.id - x_Sequence_Playlist.Sequence_id |
| `shots` | Shot.playlists | *m2m* | Playlist.id - x_Shot_Playlist.Playlist_id | Shot.id - x_Shot_Playlist.Shot_id |
| `versions` | Version.playlists | *m2m* | Playlist.id - x_Version_Playlist.Playlist_id | Version.id - x_Version_Playlist.Version_id |

## Project
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `assetfiles` | Assetfile.project | *o2m* | Project.id - Assetfile.project_id |  |
| `assets` | Asset.project | *o2m* | Project.id - Asset.project_id |  |
| `columnschemas` | ColumnSchema.project | *o2m* | Project.id - ColumnSchema.project_id |  |
| `customcolumns` | CustomColumn.project | *o2m* | Project.id - CustomColumn.project_id |  |
| `cutitems` | CutItem.project | *o2m* | Project.id - CutItem.project_id |  |
| `cutlists` | Cutlist.project | *o2m* | Project.id - Cutlist.project_id |  |
| `dconfig` | Config.project | *o2m* | Project.id - Config.project_id |  |
| `movies` | Movie.project | *o2m* | Project.id - Movie.project_id |  |
| `notes` | Note.project | *o2m* | Project.id - Note.project_id |  |
| `playitems` | PlayItem.project | *o2m* | Project.id - PlayItem.project_id |  |
| `playlists` | Playlist.project | *o2m* | Project.id - Playlist.project_id |  |
| `positions` | Position.project | *o2m* | Project.id - Position.project_id |  |
| `project_costs` | ProjectCost.project | *o2m* | Project.id - ProjectCost.project_id |  |
| `projectfiles` | ProjectFile.project | *o2m* | Project.id - ProjectFile.project_id |  |
| `publishevents` | PublishEvent.project | *o2m* | Project.id - PublishEvent.project_id |  |
| `scenes` | Scene.project | *o2m* | Project.id - Scene.project_id |  |
| `schemacolumndefaults` | SchemaColumnDefault.project | *o2m* | Project.id - SchemaColumnDefault.project_id |  |
| `sequences` | Sequence.project | *o2m* | Project.id - Sequence.project_id |  |
| `services` | ProjectService.project | *o2m* | Project.id - ProjectService.project_id |  |
| `shotgroups` | Shotgroup.project | *o2m* | Project.id - Shotgroup.project_id |  |
| `shots` | Shot.project | *o2m* | Project.id - Shot.project_id |  |
| `slates` | Slate.project | *o2m* | Project.id - Slate.project_id |  |
| `smlightsetups` | SmLightSetup.project | *o2m* | Project.id - SmLightSetup.project_id |  |
| `stuffs` | Stuff.project | *o2m* | Project.id - Stuff.project_id |  |
| `takes` | Take.project | *o2m* | Project.id - Take.project_id |  |
| `taskgroups` | TaskGroup.project | *o2m* | Project.id - TaskGroup.project_id |  |
| `tasks` | Task.project | *o2m* | Project.id - Task.project_id |  |
| `taskworks` | TaskWork.project | *o2m* | Project.id - TaskWork.project_id |  |
| `versions` | Version.project | *o2m* | Project.id - Version.project_id |  |

## ProjectCost
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `project` | Project.project_costs | *m2o* | ProjectCost.project_id - Project.id |  |

## ProjectFile
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `assets` | Asset.project_files | *m2m* | ProjectFile.id - x_Asset_ProjectFile.ProjectFile_id | Asset.id - x_Asset_ProjectFile.Asset_id |
| `children` | ProjectFile.parents | *m2m* | ProjectFile.id - x_projectfile_self.parent_id | ProjectFile.id - x_projectfile_self.parent_id |
| `parents` | ProjectFile.children | *m2m* | ProjectFile.id - x_projectfile_self.child_id | ProjectFile.id - x_projectfile_self.parent_id |
| `project` | Project.projectfiles | *m2o* | ProjectFile.project_id - Project.id |  |
| `publish_events` | PublishEvent.files | *m2m* | ProjectFile.id - x_PublishEvent_ProjectFile.ProjectFile_id | PublishEvent.id - x_PublishEvent_ProjectFile.PublishEvent_id |
| `scenes` | Scene.project_files | *m2m* | ProjectFile.id - x_Scene_ProjectFile.ProjectFile_id | Scene.id - x_Scene_ProjectFile.Scene_id |
| `sequences` | Sequence.project_files | *m2m* | ProjectFile.id - x_Sequence_ProjectFile.ProjectFile_id | Sequence.id - x_Sequence_ProjectFile.Sequence_id |
| `shots` | Shot.project_files | *m2m* | ProjectFile.id - x_Shot_ProjectFile.ProjectFile_id | Shot.id - x_Shot_ProjectFile.Shot_id |

## PublishEvent
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `assets` | Asset.publish_events | *m2m* | PublishEvent.id - x_Asset_PublishEvent.PublishEvent_id | Asset.id - x_Asset_PublishEvent.Asset_id |
| `files` | ProjectFile.publish_events | *m2m* | PublishEvent.id - x_PublishEvent_ProjectFile.PublishEvent_id | ProjectFile.id - x_PublishEvent_ProjectFile.ProjectFile_id |
| `project` | Project.publishevents | *m2o* | PublishEvent.project_id - Project.id |  |
| `scenes` | Scene.publish_events | *m2m* | PublishEvent.id - x_Scene_PublishEvent.PublishEvent_id | Scene.id - x_Scene_PublishEvent.Scene_id |
| `sequences` | Sequence.publish_events | *m2m* | PublishEvent.id - x_Sequence_PublishEvent.PublishEvent_id | Sequence.id - x_Sequence_PublishEvent.Sequence_id |
| `shots` | Shot.publish_events | *m2m* | PublishEvent.id - x_Shot_PublishEvent.PublishEvent_id | Shot.id - x_Shot_PublishEvent.Shot_id |

## Reply
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `note` | Note.replies | *m2o* | Reply.note_id - Note.id |  |

## Role
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `department` | Department.roles | *m2o* | Role.department_id - Department.id |  |
| `positions` | Position.role | *o2m* | Role.id - Position.role_id |  |

## SchemaColumnDefault
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `project` | Project.schemacolumndefaults | *m2o* | SchemaColumnDefault.project_id - Project.id |  |

## Sequence
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `assets` | Asset.sequences | *m2m* | Sequence.id - x_Sequence_Asset.Sequence_id | Asset.id - x_Sequence_Asset.Asset_id |
| `customcolumns` | CustomColumn.sequence | *o2m* | Sequence.id - CustomColumn.sequence_id |  |
| `cutitems` | CutItem.sequence | *o2m* | Sequence.id - CutItem.sequence_id |  |
| `cutlists` | Cutlist.sequences | *m2m* | Sequence.id - x_Sequence_Cutlist.Sequence_id | Cutlist.id - x_Sequence_Cutlist.Cutlist_id |
| `files` | Assetfile.sequence | *o2m* | Sequence.id - Assetfile.sequence_id |  |
| `movies` | Movie.sequence | *o2m* | Sequence.id - Movie.sequence_id |  |
| `notes` | Note.sequences | *m2m* | Sequence.id - x_Note_Sequence.Sequence_id | Note.id - x_Note_Sequence.Note_id |
| `playitems` | PlayItem.sequence | *o2m* | Sequence.id - PlayItem.sequence_id |  |
| `playlists` | Playlist.sequences | *m2m* | Sequence.id - x_Sequence_Playlist.Sequence_id | Playlist.id - x_Sequence_Playlist.Playlist_id |
| `project` | Project.sequences | *m2o* | Sequence.project_id - Project.id |  |
| `project_files` | ProjectFile.sequences | *m2m* | Sequence.id - x_Sequence_ProjectFile.Sequence_id | ProjectFile.id - x_Sequence_ProjectFile.ProjectFile_id |
| `publish_events` | PublishEvent.sequences | *m2m* | Sequence.id - x_Sequence_PublishEvent.Sequence_id | PublishEvent.id - x_Sequence_PublishEvent.PublishEvent_id |
| `scenes` | Scene.sequence | *o2m* | Sequence.id - Scene.sequence_id |  |
| `shots` | Shot.sequence | *o2m* | Sequence.id - Shot.sequence_id |  |
| `slates` | Slate.sequences | *m2m* | Sequence.id - x_Slate_Sequence.Sequence_id | Slate.id - x_Slate_Sequence.Slate_id |
| `takes` | Take.sequence | *o2m* | Sequence.id - Take.sequence_id |  |
| `tasks` | Task.sequence | *o2m* | Sequence.id - Task.sequence_id |  |
| `versions` | Version.sequence | *o2m* | Sequence.id - Version.sequence_id |  |

## Service
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `prject_service` | ProjectService.service | *o2m* | Service.id - ProjectService.service_id |  |
| `user_service` | UserService.service | *o2m* | Service.id - UserService.service_id |  |

## Shot
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `assets` | Asset.shots | *m2m* | Shot.id - x_Shot_Asset.Shot_id | Asset.id - x_Shot_Asset.Asset_id |
| `audio_file` | Audiofile.shot | *o2o* | Shot.id - Audiofile.shot_id |  |
| `customcolumns` | CustomColumn.shot | *o2m* | Shot.id - CustomColumn.shot_id |  |
| `cutitems` | CutItem.shot | *o2m* | Shot.id - CutItem.shot_id |  |
| `cutlists` | Cutlist.shots | *m2m* | Shot.id - x_Shot_Cutlist.Shot_id | Cutlist.id - x_Shot_Cutlist.Cutlist_id |
| `files` | Assetfile.shot | *o2m* | Shot.id - Assetfile.shot_id |  |
| `movies` | Movie.shot | *o2m* | Shot.id - Movie.shot_id |  |
| `notes` | Note.shots | *m2m* | Shot.id - x_Note_Shot.Shot_id | Note.id - x_Note_Shot.Note_id |
| `playitems` | PlayItem.shot | *o2m* | Shot.id - PlayItem.shot_id |  |
| `playlists` | Playlist.shots | *m2m* | Shot.id - x_Shot_Playlist.Shot_id | Playlist.id - x_Shot_Playlist.Playlist_id |
| `project` | Project.shots | *m2o* | Shot.project_id - Project.id |  |
| `project_files` | ProjectFile.shots | *m2m* | Shot.id - x_Shot_ProjectFile.Shot_id | ProjectFile.id - x_Shot_ProjectFile.ProjectFile_id |
| `publish_events` | PublishEvent.shots | *m2m* | Shot.id - x_Shot_PublishEvent.Shot_id | PublishEvent.id - x_Shot_PublishEvent.PublishEvent_id |
| `renderjobs` | Renderjob.shot | *o2m* | Shot.id - Renderjob.shot_id |  |
| `scene` | Scene.shots | *m2o* | Shot.scene_id - Scene.id |  |
| `sequence` | Sequence.shots | *m2o* | Shot.sequence_id - Sequence.id |  |
| `shotgroup` | Shotgroup.shots | *m2o* | Shot.shotgroup_id - Shotgroup.id |  |
| `slates` | Slate.shots | *m2m* | Shot.id - x_Slate_Shot.Shot_id | Slate.id - x_Slate_Shot.Slate_id |
| `takes` | Take.shots | *m2m* | Shot.id - x_Shot_Take.Shot_id | Take.id - x_Shot_Take.Take_id |
| `tasks` | Task.shot | *o2m* | Shot.id - Task.shot_id |  |
| `versions` | Version.shot | *o2m* | Shot.id - Version.shot_id |  |

## Slate
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `assets` | Asset.slates | *m2m* | Slate.id - x_Slate_Asset.Slate_id | Asset.id - x_Slate_Asset.Asset_id |
| `files` | Assetfile.slate | *o2m* | Slate.id - Assetfile.slate_id |  |
| `notes` | Note.slates | *m2m* | Slate.id - x_Slate_Note.Slate_id | Note.id - x_Slate_Note.Note_id |
| `project` | Project.slates | *m2o* | Slate.project_id - Project.id |  |
| `sequences` | Sequence.slates | *m2m* | Slate.id - x_Slate_Sequence.Slate_id | Sequence.id - x_Slate_Sequence.Sequence_id |
| `shots` | Shot.slates | *m2m* | Slate.id - x_Slate_Shot.Slate_id | Shot.id - x_Slate_Shot.Shot_id |
| `smlightsetup` | SmLightSetup.slates | *m2o* | Slate.smlightsetup_id - SmLightSetup.id |  |
| `takes` | Take.slate | *o2m* | Slate.id - Take.slate_id |  |
| `tasks` | Task.slate | *o2m* | Slate.id - Task.slate_id |  |

## Software
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `software` | SoftwareAssignment.software | *o2m* | Software.id - SoftwareAssignment.software_id |  |

## SoftwareAssignment
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `software` | Software.software | *m2o* | SoftwareAssignment.software_id - Software.id |  |
| `user` | User.software | *m2o* | SoftwareAssignment.user_id - User.id |  |

## Take
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `audio_file` | Audiofile.take | *o2o* | Take.id - Audiofile.take_id |  |
| `customcolumns` | CustomColumn.take | *o2m* | Take.id - CustomColumn.take_id |  |
| `files` | Assetfile.take | *o2m* | Take.id - Assetfile.take_id |  |
| `notes` | Note.takes | *m2m* | Take.id - x_Note_Take.Take_id | Note.id - x_Note_Take.Note_id |
| `project` | Project.takes | *m2o* | Take.project_id - Project.id |  |
| `sequence` | Sequence.takes | *m2o* | Take.sequence_id - Sequence.id |  |
| `shots` | Shot.takes | *m2m* | Take.id - x_Shot_Take.Take_id | Shot.id - x_Shot_Take.Shot_id |
| `slate` | Slate.takes | *m2o* | Take.slate_id - Slate.id |  |
| `versions` | Version.take | *o2m* | Take.id - Version.take_id |  |

## Task
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `asset` | Asset.tasks | *m2o* | Task.asset_id - Asset.id |  |
| `files` | Assetfile.task | *o2m* | Task.id - Assetfile.task_id |  |
| `notes` | Note.tasks | *m2m* | Task.id - x_Note_Task.Task_id | Note.id - x_Note_Task.Note_id |
| `project` | Project.tasks | *m2o* | Task.project_id - Project.id |  |
| `scene` | Scene.tasks | *m2o* | Task.scene_id - Scene.id |  |
| `sequence` | Sequence.tasks | *m2o* | Task.sequence_id - Sequence.id |  |
| `shot` | Shot.tasks | *m2o* | Task.shot_id - Shot.id |  |
| `slate` | Slate.tasks | *m2o* | Task.slate_id - Slate.id |  |
| `taskgroup` | TaskGroup.tasks | *m2o* | Task.taskgroup_id - TaskGroup.id |  |
| `taskwork` | TaskWork.task | *o2m* | Task.id - TaskWork.task_id |  |
| `users` | User.tasks | *m2m* | Task.id - x_Task_User.Task_id | User.id - x_Task_User.User_id |

## TaskGroup
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `project` | Project.taskgroups | *m2o* | TaskGroup.project_id - Project.id |  |
| `taskgroupdefault` | TaskGroupDefault.taskgroups | *m2o* | TaskGroup.taskgroupdefault_id - TaskGroupDefault.id |  |
| `tasks` | Task.taskgroup | *o2m* | TaskGroup.id - Task.taskgroup_id |  |
| `taskwork` | TaskWork.taskgroup | *o2m* | TaskGroup.id - TaskWork.taskgroup_id |  |

## TaskGroupDefault
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `taskgroups` | TaskGroup.taskgroupdefault | *o2m* | TaskGroupDefault.id - TaskGroup.taskgroupdefault_id |  |

## TaskWork
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `project` | Project.taskworks | *m2o* | TaskWork.project_id - Project.id |  |
| `task` | Task.taskwork | *m2o* | TaskWork.task_id - Task.id |  |
| `taskgroup` | TaskGroup.taskwork | *m2o* | TaskWork.taskgroup_id - TaskGroup.id |  |
| `taskwork` | TidsBiffen.taskwork | *o2m* | TaskWork.id - TidsBiffen.taskwork_id |  |
| `user` | User.taskwork | *m2o* | TaskWork.user_id - User.id |  |

## TidsBiffen
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `taskwork` | TaskWork.taskwork | *m2o* | TidsBiffen.taskwork_id - TaskWork.id |  |

## User
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `computers` | Computer.user | *o2m* | User.id - Computer.user_id |  |
| `dconfig` | Config.user | *o2m* | User.id - Config.user_id |  |
| `positions` | Position.user | *o2m* | User.id - Position.user_id |  |
| `services` | UserService.user | *o2m* | User.id - UserService.user_id |  |
| `software` | SoftwareAssignment.user | *o2m* | User.id - SoftwareAssignment.user_id |  |
| `tasks` | Task.users | *m2m* | User.id - x_Task_User.User_id | Task.id - x_Task_User.Task_id |
| `taskwork` | TaskWork.user | *o2m* | User.id - TaskWork.user_id |  |

## Version
| This Side | Other Side | Type | Join | Join, other side |
| --------- | ---------- | ---- | ---- | ---------------- |
| `customcolumns` | CustomColumn.version | *o2m* | Version.id - CustomColumn.version_id |  |
| `cut_items` | CutItem.version | *o2m* | Version.id - CutItem.version_id |  |
| `cutlists` | Cutlist.versions | *m2m* | Version.id - x_Version_Cutlist.Version_id | Cutlist.id - x_Version_Cutlist.Cutlist_id |
| `movie` | Movie.version | *o2o* | Version.id - Movie.version_id |  |
| `notes` | Note.versions | *m2m* | Version.id - x_Note_Version.Version_id | Note.id - x_Note_Version.Note_id |
| `play_items` | PlayItem.version | *o2m* | Version.id - PlayItem.version_id |  |
| `playlists` | Playlist.versions | *m2m* | Version.id - x_Version_Playlist.Version_id | Playlist.id - x_Version_Playlist.Playlist_id |
| `project` | Project.versions | *m2o* | Version.project_id - Project.id |  |
| `renderjobs` | Renderjob.version | *o2m* | Version.id - Renderjob.version_id |  |
| `sequence` | Sequence.versions | *m2o* | Version.sequence_id - Sequence.id |  |
| `shot` | Shot.versions | *m2o* | Version.shot_id - Shot.id |  |
| `take` | Take.versions | *m2o* | Version.take_id - Take.id |  |




The following tables are excluded from the relationships table:
- SmLightSetup
- Stuff
- Candidate
- Audiofile
- Config
- Department
- Movie
- Position
- ProjectService
- Renderjob
- Scene
- Shotgroup
- UserService



The following columns are found on pretty much all tables, but have been left out:
- updated_by
- created_by
