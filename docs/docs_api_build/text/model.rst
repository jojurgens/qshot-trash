Database Model Classes
------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

**This page is auto generated**




Activity
====================================================================================================================================================================================


===================  ============  ======
name                 type          info
===================  ============  ======
**_thumbnail**       *VARCHAR*
**_thumbnail2**      *VARCHAR*
**asset_id**         *Integer*
**code**             *Text*
**created_at**       *DateTime*
**created_by**       *one_sided*
**created_by_id**    *Integer*
**created_by_str**   *String*
**cutlist_id**       *Integer*
**data**             *PickleType*
**date1**            *DateTime*
**entity_code**      *String*
**entity_id**        *Integer*
**entity_type**      *String*
**event_id**         *Integer*
**group**            *String*
**id**               *Integer*
**name**             *Text*
**playlist_id**      *Integer*
**project_id**       *Integer*
**projectname**      *String*
**publishevent_id**  *Integer*
**retired**          *Boolean*
**sequence_code**    *String*
**sequence_id**      *Integer*
**shot_code**        *String*
**shot_id**          *Integer*
**shotname**         *String*
**take_code**        *String*
**take_id**          *Integer*
**text**             *Text*
**updated_at**       *DateTime*
**updated_by**       *one_sided*
**updated_by_id**    *Integer*
**updated_by_str**   *String*
**version_code**     *String*
**version_id**       *Integer*
===================  ============  ======


Asset
====================================================================================================================================================================================


===================  ===========  =========================================================================================================================
name                 type         info
===================  ===========  =========================================================================================================================
**_thumbnail**       *VARCHAR*
**_thumbnail2**      *VARCHAR*
**_thumbnail_data**  *o2o*
**code**             *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**       *DateTime*
**created_by**       *one_sided*
**created_by_id**    *Integer*
**created_by_str**   *String*
**customcolumns**    *o2m*
**description**      *Unicode*
**files**            *o2m*        Relationship between Asset.files and Assetfile.asset
**id**               *Integer*
**notes**            *m2m*        Relationship between ``Asset.notes``and ``Note.assets``
**path_ref**         *Unicode*    The path to the main Maya scene that is referenced into animation scenes. This column will be deprecated.
**path_root**        *Unicode*    The path to the main asset folder. This column will be deprecated
**priority**         *Integer*    Deprecated
**project**          *m2o*
**project_files**    *m2m*        Relationship between ``Asset.project_files``and ``ProjectFile.assets``
**project_id**       *Integer*
**projectname**      *Unicode*    Same as project.code
**publish_events**   *m2m*        Relationship between ``Asset.publish_events``and ``PublishEvent.assets``
**retired**          *Boolean*
**rig_default**      *Integer*    Published rig file exists. Deprecated.
**rig_exists**       *Integer*    Rig dev file exists. Deprecated
**root_default**     *Integer*    Asset root folder. Pretty much deprecated
**root_exists**      *Integer*    True if asset root folder exists
**scenes**           *m2m*        Relationship between ``Asset.scenes``and ``Scene.assets``
**sequences**        *m2m*        Relationship between ``Asset.sequences``and ``Sequence.assets``
**shortname**        *String*
**shots**            *m2m*        Relationship between ``Asset.shots``and ``Shot.assets``
**slates**           *m2m*        Relationship between ``Asset.slates``and ``Slate.assets``
**status**           *String*
**subtype**          *Unicode*    This will probably be deprecated in favour of using tags.
**tagstr**           *Unicode*
**tasks**            *o2m*
**technique**        *String*     3d, 3d rig, stop motion, etc
**type**             *Unicode*    Distinguish between diferent asset categories, such as *char, prop, set, vehicle* and *setdress*
**updated_at**       *DateTime*
**updated_by**       *one_sided*
**updated_by_id**    *Integer*
**updated_by_str**   *String*
**url**              *String*     Link to web page.
===================  ===========  =========================================================================================================================


Assetfile
====================================================================================================================================================================================


===========================  ============  =========================================================================================================================
name                         type          info
===========================  ============  =========================================================================================================================
**_thumbnail**               *VARCHAR*
**_thumbnail2**              *VARCHAR*
**asset**                    *m2o*         Relationship between Asset.files and Assetfile.asset
**asset_id**                 *Integer*
**candidate**                *m2o*
**candidate_id**             *Integer*
**code**                     *String*      String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comment**                  *VARCHAR*
**created_at**               *DateTime*
**created_by**               *one_sided*
**created_by_id**            *Integer*
**created_by_str**           *String*
**data**                     *PickleType*
**file_created**             *DateTime*
**file_modified**            *DateTime*
**file_size**                *Integer*
**file_size_pretty**         *Unicode*
**format**                   *Unicode*
**frame**                    *Integer*
**id**                       *Integer*
**lightsetup**               *m2o*
**link_code**                *Unicode*
**link_type**                *Unicode*
**name**                     *Unicode*
**notes**                    *m2m*         Relationship between ``Assetfile.notes``and ``Note.assetfiles``
**path**                     *Unicode*
**path_origin**              *Unicode*
**project**                  *m2o*
**project_id**               *Integer*
**projectname**              *Unicode*
**retired**                  *Boolean*
**sequence**                 *m2o*
**sequence_id**              *Integer*
**shot**                     *m2o*
**shot_id**                  *Integer*
**show_in_project_gallery**  *Boolean*
**slate**                    *m2o*
**slate_id**                 *Integer*
**smlightsetup_id**          *Integer*
**status**                   *Unicode*
**status_changed**           *DateTime*
**status_changed_by**        *Unicode*
**step**                     *Unicode*
**tagstr**                   *Unicode*
**take**                     *m2o*
**take_id**                  *Integer*
**task**                     *m2o*         Relationship between Task.files and Assetfile.task
**task_id**                  *Integer*
**type**                     *Unicode*
**updated_at**               *DateTime*
**updated_by**               *one_sided*
**updated_by_id**            *Integer*
**updated_by_str**           *String*
**version**                  *Unicode*
===========================  ============  =========================================================================================================================


Audiofile
====================================================================================================================================================================================



Represents an audio file connected to a shot


=======================  ============  =========================================================================================================================
name                     type          info
=======================  ============  =========================================================================================================================
**code**                 *String*      String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**           *DateTime*
**created_by**           *one_sided*
**created_by_id**        *Integer*
**created_by_str**       *String*
**data**                 *PickleType*
**file_created**         *DateTime*
**fps**                  *Integer*
**head**                 *Integer*
**id**                   *Integer*
**length**               *Integer*
**offset_microseconds**  *Integer*
**offset_seconds**       *Float*
**path_base**            *String*
**path_root**            *String*
**retired**              *Boolean*
**shot**                 *o2o*
**shot_id**              *Integer*
**sourcefile**           *String*
**tail**                 *Integer*
**take**                 *o2o*
**take_id**              *Integer*
**updated_at**           *DateTime*
**updated_by**           *one_sided*
**updated_by_id**        *Integer*
**updated_by_str**       *String*
=======================  ============  =========================================================================================================================


Candidate
====================================================================================================================================================================================


=====================  ===========  =========================================================================================================================
name                   type         info
=====================  ===========  =========================================================================================================================
**_thumbnail**         *VARCHAR*
**_thumbnail2**        *VARCHAR*
**additional_info**    *Unicode*
**assign_to**          *String*
**category**           *Unicode*
**city**               *Unicode*    City of residence
**code**               *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comment**            *Unicode*
**created_at**         *DateTime*
**created_by**         *one_sided*
**created_by_id**      *Integer*
**created_by_str**     *String*
**email**              *String*
**files**              *o2m*
**from_when**          *DateTime*   From when will you potentially be available?
**hidden**             *Boolean*
**how_find**           *Unicode*    Finally, please tell us how you came across Qvisten and our job openings
**id**                 *Integer*
**imdb**               *String*
**interest**           *Unicode*
**interview**          *DateTime*   Date for job interview
**job_ad**             *Unicode*    We currently have these positions available
**language**           *Unicode*
**main_text**          *Text*       Application text
**name**               *Unicode*
**nationality**        *Unicode*    Paste a separate link to your Show-reel here
**path_cv**            *Unicode*
**path_folder**        *Unicode*
**path_showreel**      *Unicode*
**phone**              *String*
**position**           *Unicode*
**project_id**         *Integer*
**retired**            *Boolean*
**selfie**             *String*
**showreel_password**  *String*     Show-reel password if necessary
**strengths**          *Unicode*    Your key strengths
**submitted**          *DateTime*
**tagstr**             *Unicode*
**updated_at**         *DateTime*
**updated_by**         *one_sided*
**updated_by_id**      *Integer*
**updated_by_str**     *String*
**url_cv**             *String*     Paste a link to your CV or website here
**url_showreel**       *String*     Paste a separate link to your Show-reel here
**work_permit_eu**     *Boolean*
**work_permit_nor**    *Boolean*
**years_experience**   *Integer*
=====================  ===========  =========================================================================================================================


Client
====================================================================================================================================================================================


==================  ===========  ======
name                type         info
==================  ===========  ======
**about**           *Text*
**address**         *String*
**code**            *String*
**contact**         *String*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**fm**              *Integer*
**id**              *Integer*
**mail**            *String*
**phone**           *String*
**retired**         *Boolean*
**sync_date**       *DateTime*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**web**             *String*
==================  ===========  ======


ColumnSchema
====================================================================================================================================================================================


===================  ===========  =========================================================================================================================
name                 type         info
===================  ===========  =========================================================================================================================
**category**         *Unicode*
**code**             *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**       *DateTime*
**created_by**       *one_sided*
**created_by_id**    *Integer*
**created_by_str**   *String*
**customcolumns**    *o2m*
**datatype**         *String*
**default_value**    *Unicode*
**default_visible**  *Boolean*
**description**      *Unicode*
**editable**         *Boolean*
**gui_visible**      *Boolean*
**id**               *Integer*
**link_type**        *String*
**list_values**      *Text*
**name**             *String*
**project**          *m2o*
**project_id**       *Integer*
**projectname**      *Unicode*
**retired**          *Boolean*
**tagstr**           *Unicode*
**updated_at**       *DateTime*
**updated_by**       *one_sided*
**updated_by_id**    *Integer*
**updated_by_str**   *String*
===================  ===========  =========================================================================================================================


Computer
====================================================================================================================================================================================


==============================  ===========  =========================================================================================================================
name                            type         info
==============================  ===========  =========================================================================================================================
**category**                    *String*
**code**                        *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comments**                    *Unicode*
**created_at**                  *DateTime*
**created_by**                  *one_sided*
**created_by_id**               *Integer*
**created_by_str**              *String*
**device_type**                 *String*
**fm**                          *Integer*    ID of corresponding entry in FileNaker
**gpu**                         *String*
**human_readable_memory**       *String*
**id**                          *Integer*
**ip_address**                  *String*
**last_boot_up_time**           *DateTime*
**last_login**                  *String*
**last_login_registered**       *DateTime*
**location**                    *VARCHAR*
**manufacturer**                *String*
**monthly_price**               *Integer*
**name**                        *String*
**number_of_processors**        *Integer*
**os**                          *String*
**processor_type**              *String*
**python**                      *String*
**python_benchmark**            *Float*
**python_deploy**               *String*
**qshot**                       *String*
**qshot_35**                    *String*
**qshot_branch**                *String*
**qshot_last_launch**           *String*
**qshot_last_launch_maya**      *String*
**qshot_last_launchtime**       *String*
**qshot_last_launchtime_maya**  *String*
**qshot_master**                *String*
**raw_model**                   *String*
**retired**                     *Boolean*
**rv**                          *String*
**tagstr**                      *Unicode*
**updated_at**                  *DateTime*
**updated_by**                  *one_sided*
**updated_by_id**               *Integer*
**updated_by_str**              *String*
**user**                        *m2o*
**user_id**                     *Integer*
**username**                    *String*
**workspace_id**                *Integer*
==============================  ===========  =========================================================================================================================


Config
====================================================================================================================================================================================


==================  ============  ======
name                type          info
==================  ============  ======
**category**        *String*
**code**            *String*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**data**            *PickleType*
**datatype**        *Unicode*
**description**     *Unicode*
**environment**     *Boolean*
**id**              *Integer*
**key**             *String*
**project**         *m2o*
**project_config**  *Boolean*
**project_id**      *Integer*
**projectname**     *String*
**protected**       *Boolean*
**qshot**           *Boolean*
**retired**         *Boolean*
**type**            *Unicode*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**user**            *m2o*
**user_id**         *Integer*
**username**        *Unicode*
**value**           *Unicode*
==================  ============  ======


CustomColumn
====================================================================================================================================================================================


================  ==========  ====================================================================================
name              type        info
================  ==========  ====================================================================================
**asset**         *m2o*       One to many: ``Asset.customcolumns`` / ``CustomColumn.asset`` (relationship)
**asset_id**      *Integer*   One to many: ``Asset.customcolumns`` / ``CustomColumn.asset`` (foreign key)
**code**          *String*
**date_value**    *DateTime*
**id**            *Integer*
**number_value**  *Float*
**project**       *m2o*
**project_id**    *Integer*
**projectname**   *Unicode*
**retired**       *Boolean*
**schema**        *m2o*       One to many: ``ColumnSchema.customcolumns`` / ``CustomColumn.schema`` (relationship)
**schema_id**     *Integer*   One to many: ``ColumnSchema.customcolumns`` / ``CustomColumn.schema`` (foreign key)
**sequence**      *m2o*       One to many: ``Sequence.customcolumns`` / ``CustomColumn.sequence`` (relationship)
**sequence_id**   *Integer*   One to many: ``Sequence.customcolumns`` / ``CustomColumn.sequence`` (foreign key)
**shot**          *m2o*       One to many: ``Shot.customcolumns`` / ``CustomColumn.shot`` (relationship)
**shot_id**       *Integer*   One to many: ``Shot.customcolumns`` / ``CustomColumn.shot`` (foreign key)
**take**          *m2o*       One to many: ``Take.customcolumns`` / ``CustomColumn.take`` (relationship)
**take_id**       *Integer*   One to many: ``Take.customcolumns`` / ``CustomColumn.take`` (foreign key)
**value**         *Unicode*
**version**       *m2o*       One to many: ``Version.customcolumns`` / ``CustomColumn.version`` (relationship)
**version_id**    *Integer*   One to many: ``Version.customcolumns`` / ``CustomColumn.version`` (foreign key)
================  ==========  ====================================================================================


CutItem
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**_thumbnail**      *VARCHAR*
**_thumbnail2**     *VARCHAR*
**audio**           *String*
**audio_offset**    *Integer*
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**cut_in**          *Integer*
**cut_out**         *Integer*
**cutlist**         *m2o*        One to many: ``Cutlist.cut_items`` / ``CutItem.cutlist`` (relationship)
**cutlist_id**      *Integer*    One to many: ``Cutlist.cut_items`` / ``CutItem.cutlist`` (foreign key)
**data**            *String*
**duration**        *Integer*
**edit_in**         *Integer*
**edit_out**        *Integer*
**id**              *Integer*
**order**           *Integer*
**play_item**       *o2o*
**playitem_id**     *Integer*
**playlist**        *m2o*        One to many: ``Playlist.cut_items`` / ``CutItem.playlist`` (relationship)
**playlist_id**     *Integer*    One to many: ``Playlist.cut_items`` / ``CutItem.playlist`` (foreign key)
**project**         *m2o*
**project_id**      *Integer*
**projectname**     *Unicode*
**retired**         *Boolean*
**seqname**         *Unicode*
**sequence**        *m2o*
**sequence_id**     *Integer*
**shot**            *m2o*
**shot_id**         *Integer*
**shotname**        *Unicode*
**source_in**       *Integer*
**source_out**      *Integer*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**version**         *m2o*        One to many: ``Version.cut_items`` / ``CutItem.version`` (relationship)
**version_id**      *Integer*    One to many: ``Version.cut_items`` / ``CutItem.version`` (foreign key)
==================  ===========  =========================================================================================================================


Cutlist
====================================================================================================================================================================================


===================  ===========  =========================================================================================================================
name                 type         info
===================  ===========  =========================================================================================================================
**_thumbnail**       *VARCHAR*
**_thumbnail2**      *VARCHAR*
**audio**            *String*
**audio_date**       *DateTime*
**code**             *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**       *DateTime*
**created_by**       *one_sided*
**created_by_id**    *Integer*
**created_by_str**   *String*
**cut_items**        *o2m*
**description**      *Unicode*
**duration**         *Integer*
**edl**              *String*
**edl_date**         *DateTime*
**id**               *Integer*
**movie**            *String*
**movie_date**       *DateTime*
**name**             *Unicode*
**play_items**       *o2m*
**playlist**         *o2o*
**playlist_id**      *Integer*
**project**          *m2o*
**project_id**       *Integer*
**projectname**      *Unicode*
**qshot_version**    *String*
**retired**          *Boolean*
**revision_number**  *Integer*
**sequences**        *m2m*        Relationship between ``Cutlist.sequences``and ``Sequence.cutlists``
**shots**            *m2m*        Relationship between ``Cutlist.shots``and ``Shot.cutlists``
**status**           *String*
**updated_at**       *DateTime*
**updated_by**       *one_sided*
**updated_by_id**    *Integer*
**updated_by_str**   *String*
**versions**         *m2m*        Relationship between ``Cutlist.versions``and ``Version.cutlists``
**xml**              *String*
**xml_date**         *DateTime*
===================  ===========  =========================================================================================================================


Department
====================================================================================================================================================================================


==================  ===========  ======
name                type         info
==================  ===========  ======
**code**            *String*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**fm**              *Integer*
**id**              *Integer*
**order**           *Integer*
**positions**       *o2m*
**retired**         *Boolean*
**roles**           *o2m*
**sync_date**       *DateTime*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
==================  ===========  ======


GitLog
====================================================================================================================================================================================


===========  ==========  ======
name         type        info
===========  ==========  ======
**author**   *String*
**code**     *String*
**date**     *DateTime*
**id**       *Integer*
**message**  *VARCHAR*
**month**    *Integer*
**repo**     *String*
**retired**  *Boolean*
**sha**      *String*
**year**     *Integer*
===========  ==========  ======


Media
====================================================================================================================================================================================


=======================  ===========  =========================================================================================================================
name                     type         info
=======================  ===========  =========================================================================================================================
**_errors**              *Unicode*
**age_difference**       *Integer*
**code**                 *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**           *DateTime*
**created_by**           *one_sided*
**created_by_id**        *Integer*
**created_by_str**       *String*
**end**                  *Integer*
**id**                   *Integer*
**length**               *Integer*
**missing_frameranges**  *String*
**newest**               *DateTime*
**oldest**               *DateTime*
**padding**              *Integer*
**path_base**            *String*
**path_full**            *String*
**path_root**            *String*
**project**              *m2o*
**project_id**           *Integer*
**projectname**          *Unicode*
**retired**              *Boolean*
**shot**                 *m2o*
**shot_id**              *Integer*
**size**                 *Integer*
**start**                *Integer*
**status**               *String*
**type**                 *String*
**updated_at**           *DateTime*
**updated_by**           *one_sided*
**updated_by_id**        *Integer*
**updated_by_str**       *String*
**version**              *m2o*
**version_id**           *Integer*
**workdays**             *Integer*
=======================  ===========  =========================================================================================================================


Movie
====================================================================================================================================================================================


==================  ============  =========================================================================================================================
name                type          info
==================  ============  =========================================================================================================================
**_info**           *Unicode*
**_thumbnail**      *VARCHAR*
**_thumbnail2**     *VARCHAR*
**age**             *Integer*
**code**            *String*      String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**file_date**       *DateTime*    Mov file's modified date
**file_exists**     *Boolean*     File exists on disk. Some movs may have been registered in db but then deleted
**height**          *Integer*
**id**              *Integer*
**info_date**       *DateTime*    When was mediainfo run on mov file (to extract framecount, khz, etc)
**is_master**       *Boolean*
**khz**             *String*
**link_type**       *String*
**notes**           *m2m*         Relationship between ``Movie.notes``and ``Note.movies``
**path_base**       *String*      This is supposed to be relative path, but is usually the full path because Jo is lazy
**path_root**       *String*      projectdir
**project**         *m2o*
**project_id**      *Integer*
**projectname**     *Unicode*
**ratio**           *String*
**retired**         *Boolean*
**seqname**         *Unicode*
**sequence**        *m2o*
**sequence_id**     *Integer*
**shot**            *m2o*
**shot_id**         *Integer*
**shotname**        *Unicode*
**size_bytes**      *BigInteger*
**status**          *String*
**step**            *String*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**version**         *o2o*
**version_id**      *Integer*
**width**           *Integer*
==================  ============  =========================================================================================================================


Note
====================================================================================================================================================================================


======================  ===========  =========================================================================================================================
name                    type         info
======================  ===========  =========================================================================================================================
**_thumbnail**          *VARCHAR*
**_thumbnail2**         *VARCHAR*
**assetfiles**          *m2m*        Relationship between ``Note.assetfiles``and ``Assetfile.notes``
**assets**              *m2m*        Relationship between ``Note.assets``and ``Asset.notes``
**attached_files**      *Text*
**attachment**          *Text*
**author**              *String*
**closed**              *Boolean*
**code**                *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**content**             *String*
**created_at**          *DateTime*
**created_by**          *one_sided*
**created_by_id**       *Integer*
**created_by_str**      *String*
**id**                  *Integer*
**link_code**           *String*
**linked_entity_type**  *String*
**movies**              *m2m*        Relationship between ``Note.movies``and ``Movie.notes``
**project**             *m2o*
**project_id**          *Integer*
**projectname**         *Unicode*
**replies**             *o2m*
**retired**             *Boolean*
**scenes**              *m2m*        Relationship between ``Note.scenes``and ``Scene.notes``
**sequences**           *m2m*        Relationship between ``Note.sequences``and ``Sequence.notes``
**shots**               *m2m*        Relationship between ``Note.shots``and ``Shot.notes``
**slates**              *m2m*        Relationship between ``Note.slates``and ``Slate.notes``
**status**              *String*
**step**                *String*
**subject**             *String*
**takes**               *m2m*        Relationship between ``Note.takes``and ``Take.notes``
**tasks**               *m2m*        Relationship between ``Note.tasks``and ``Task.notes``
**type**                *String*
**updated_at**          *DateTime*
**updated_by**          *one_sided*
**updated_by_id**       *Integer*
**updated_by_str**      *String*
**versions**            *m2m*        Relationship between ``Note.versions``and ``Version.notes``
======================  ===========  =========================================================================================================================


PlayItem
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**_thumbnail**      *VARCHAR*
**_thumbnail2**     *VARCHAR*
**audio**           *String*
**audio_offset**    *Integer*
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comment**         *Text*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**cut**             *o2o*
**cut_in**          *Integer*
**cut_out**         *Integer*
**cutlist**         *m2o*        One to many: ``Cutlist.play_items`` / ``PlayItem.cutlist`` (relationship)
**cutlist_id**      *Integer*    One to many: ``Cutlist.play_items`` / ``PlayItem.cutlist`` (foreign key)
**data**            *String*
**duration**        *Integer*
**edit_in**         *Integer*
**edit_out**        *Integer*
**id**              *Integer*
**link_type**       *String*
**order**           *Integer*
**playlist**        *m2o*        One to many: ``Playlist.play_items`` / ``PlayItem.playlist`` (relationship)
**playlist_id**     *Integer*    One to many: ``Playlist.play_items`` / ``PlayItem.playlist`` (foreign key)
**project**         *m2o*
**project_id**      *Integer*
**projectname**     *Unicode*
**retired**         *Boolean*
**seqname**         *Unicode*
**sequence**        *m2o*
**sequence_id**     *Integer*
**shot**            *m2o*
**shot_id**         *Integer*
**shotname**        *Unicode*
**source_in**       *Integer*
**source_out**      *Integer*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**version**         *m2o*        One to many: ``Version.play_items`` / ``PlayItem.version`` (relationship)
**version_id**      *Integer*    One to many: ``Version.play_items`` / ``PlayItem.version`` (foreign key)
==================  ===========  =========================================================================================================================


Playlist
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**_thumbnail**      *VARCHAR*
**_thumbnail2**     *VARCHAR*
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**cut_items**       *o2m*
**cutlist**         *o2o*
**description**     *Unicode*
**duration**        *Integer*
**id**              *Integer*
**name**            *Unicode*
**play_items**      *o2m*
**playlist_type**   *String*
**project**         *m2o*
**project_id**      *Integer*
**projectname**     *Unicode*
**retired**         *Boolean*
**sequences**       *m2m*        Relationship between ``Playlist.sequences``and ``Sequence.playlists``
**shots**           *m2m*        Relationship between ``Playlist.shots``and ``Shot.playlists``
**status**          *String*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**versions**        *m2m*        Relationship between ``Playlist.versions``and ``Version.playlists``
==================  ===========  =========================================================================================================================


Position
====================================================================================================================================================================================


===========================  ===========  =========================================================================================================================
name                         type         info
===========================  ===========  =========================================================================================================================
**code**                     *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comment**                  *String*     Qore: qa_positions.comment
**created_at**               *DateTime*
**created_by**               *one_sided*
**created_by_id**            *Integer*
**created_by_str**           *String*
**department**               *m2o*
**department_id**            *Integer*
**department_placeholder**   *Boolean*
**departmentname**           *String*
**employment_type**          *String*     Qore: qa_positions.qa_employment_type
**end_date**                 *Date*       Qore: qa_positions.enddate
**fm**                       *Integer*
**id**                       *Integer*
**location_override**        *String*     Position specific override of role.location
**name_cached**              *String*     Inherited from Role.
**name_override**            *Boolean*    Name is DIFFERENT from default name on Role
**order**                    *Integer*    Some Qore column
**primary_position**         *Integer*    Some Qore column - not sure
**project**                  *m2o*
**project_id**               *Integer*
**project_placeholder**      *Boolean*
**projectname**              *String*     Jo is a lazy bastard
**responsibility_override**  *Text*       Position specific override of role.responsibility
**retired**                  *Boolean*
**role**                     *m2o*
**role_id**                  *Integer*
**role_placeholder**         *Boolean*
**rolename**                 *String*
**start_date**               *Date*       Qore: qa_positions.startdate
**status**                   *String*     Qore: qa_positions.status
**sync_date**                *DateTime*   Qore -> Qshot sync status
**sync_status**              *String*     Qore -> Qshot sync status
**tagstr**                   *String*     qshot only
**updated_at**               *DateTime*
**updated_by**               *one_sided*
**updated_by_id**            *Integer*
**updated_by_str**           *String*
**user**                     *m2o*
**user_id**                  *Integer*
**user_placeholder**         *Boolean*
**username**                 *String*     Debug column for user shortname/code. Do not use this in production
**workload**                 *Integer*    Some Qore column - not sure
===========================  ===========  =========================================================================================================================


ProcessedEvent
====================================================================================================================================================================================


==================  ============  =========================================================================================================================
name                type          info
==================  ============  =========================================================================================================================
**action**          *Unicode*
**code**            *String*      String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**data**            *PickleType*
**entity_id**       *Integer*
**entity_type**     *String*
**id**              *Integer*
**project_id**      *Integer*
**reason**          *Unicode*
**retired**         *Boolean*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
==================  ============  =========================================================================================================================


Project
====================================================================================================================================================================================


========================  ===========  ==================================================================================================================================================================================================================
name                      type         info
========================  ===========  ==================================================================================================================================================================================================================
**_thumbnail**            *VARCHAR*
**_thumbnail2**           *VARCHAR*
**agency**                *Unicode*
**assetfiles**            *o2m*
**assets**                *o2m*
**brand**                 *Unicode*
**campaign**              *Unicode*
**code**                  *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**columnschemas**         *o2m*
**created_at**            *DateTime*
**created_by**            *one_sided*
**created_by_id**         *Integer*
**created_by_str**        *String*
**customcolumns**         *o2m*
**cutitems**              *o2m*
**cutlists**              *o2m*
**dconfig**               *o2m*
**department**            *Integer*
**description**           *Unicode*
**due_date**              *Date*
**fm**                    *Integer*    ID of corresponding entry in FileMaker
**fps**                   *Integer*
**has_server_folder**     *Boolean*
**id**                    *Integer*
**medias**                *o2m*
**movies**                *o2m*
**name**                  *Unicode*
**notes**                 *o2m*
**path_movie**            *Unicode*
**path_movie_exists**     *Boolean*
**path_offline**          *Unicode*
**path_online**           *Unicode*
**path_root**             *Unicode*    The project root folder. Equivalent to the PROJECTDIR environment variable. This should be the folder where the asset, footage, output, etc folders are located. This is set as the project's PROJEDTDIR variable.
**path_root_exists**      *Boolean*
**path_template**         *Float*
**path_unc**              *Unicode*    UNC equivalent to path_root. This is set as the projects's PROJECTUNC environment variable
**pitch**                 *Boolean*
**playitems**             *o2m*
**playlists**             *o2m*
**positions**             *o2m*
**project_costs**         *o2m*
**project_type**          *String*
**projectfiles**          *o2m*
**properties**            *Unicode*
**publishevents**         *o2m*
**qshot**                 *Boolean*
**resolution**            *String*
**retired**               *Boolean*
**scenes**                *o2m*
**schemacolumndefaults**  *o2m*
**sequences**             *o2m*
**services**              *o2m*
**shotgroups**            *o2m*
**shots**                 *o2m*
**slates**                *o2m*
**smlightsetups**         *o2m*
**stage**                 *String*
**start_date**            *Date*
**status**                *String*
**storage_tb**            *Float*
**stuffs**                *o2m*
**tag_str**               *Unicode*
**takes**                 *o2m*
**taskgroups**            *o2m*
**tasks**                 *o2m*
**taskworks**             *o2m*
**tb**                    *Integer*    ID of corresponding entry in TidsBanken
**technique**             *String*
**updated_at**            *DateTime*
**updated_by**            *one_sided*
**updated_by_id**         *Integer*
**updated_by_str**        *String*
**url**                   *String*
**versions**              *o2m*
**year**                  *Integer*
========================  ===========  ==================================================================================================================================================================================================================


ProjectCost
====================================================================================================================================================================================


=======================  ===========  ====================
name                     type         info
=======================  ===========  ====================
**code**                 *String*
**cost_per_tb**          *Integer*
**created_at**           *DateTime*
**created_by**           *one_sided*
**created_by_id**        *Integer*
**created_by_str**       *String*
**details**              *String*
**fm**                   *Integer*
**id**                   *Integer*
**project**              *m2o*
**project_id**           *Integer*
**project_placeholder**  *Boolean*
**projectname**          *String*     Jo is a lazy bastard
**retired**              *Boolean*
**storage_tb**           *Integer*
**sync_date**            *DateTime*
**sync_status**          *String*
**total_cost**           *Integer*
**updated_at**           *DateTime*
**updated_by**           *one_sided*
**updated_by_id**        *Integer*
**updated_by_str**       *String*
=======================  ===========  ====================


ProjectFile
====================================================================================================================================================================================


===================  ============  =========================================================================================================================
name                 type          info
===================  ============  =========================================================================================================================
**_thumbnail**       *VARCHAR*
**_thumbnail2**      *VARCHAR*
**assets**           *m2m*         Relationship between ``ProjectFile.assets``and ``Asset.project_files``
**audit**            *String*
**category**         *String*
**children**         *m2m*
**code**             *String*      String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comments**         *Unicode*
**created_at**       *DateTime*
**created_by**       *one_sided*
**created_by_id**    *Integer*
**created_by_str**   *String*
**data**             *PickleType*
**file_created**     *DateTime*
**file_exists**      *Boolean*
**file_ext**         *String*
**file_last_seen**   *DateTime*
**file_modified**    *DateTime*
**file_name**        *Unicode*
**file_size_bytes**  *BigInteger*
**file_size_mb**     *Float*
**id**               *Integer*
**link_code**        *Unicode*     Helper column - this uses actual entity names (at the time theconnection is made). Should not be used in production
**link_type**        *Unicode*
**master**           *Boolean*
**name**             *Unicode*
**parents**          *m2m*
**path_base**        *String*
**project**          *m2o*
**project_id**       *Integer*
**projectname**      *Unicode*
**publish_events**   *m2m*         Relationship between ``ProjectFile.publish_events``and ``PublishEvent.files``
**published**        *Boolean*
**retired**          *Boolean*
**scenes**           *m2m*         Relationship between ``ProjectFile.scenes``and ``Scene.project_files``
**sequences**        *m2m*         Relationship between ``ProjectFile.sequences``and ``Sequence.project_files``
**shots**            *m2m*         Relationship between ``ProjectFile.shots``and ``Shot.project_files``
**step**             *String*
**tagstr**           *String*
**updated_at**       *DateTime*
**updated_by**       *one_sided*
**updated_by_id**    *Integer*
**updated_by_str**   *String*
**variation**        *String*
**version**          *Integer*
===================  ============  =========================================================================================================================


ProjectService
====================================================================================================================================================================================




	CREATE TABLE `qa_projects_join_services` (
	`id` int(11) unsigned NOT NULL AUTO_INCREMENT,
	`created` timestamp NULL DEFAULT current_timestamp(),
	`modified` timestamp NULL DEFAULT NULL ON UPDATE current_timestamp(),
	`services_id` int(11) DEFAULT NULL,
	`projects_id` int(11) DEFAULT NULL,
	`groupname` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`status` varchar(16) COLLATE utf8mb4_danish_ci DEFAULT 'disabled',
	`uuid` varchar(128) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`note` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`supportmail` varchar(48) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`mailbody` varchar(1000) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`mailsubject` varchar(96) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`meta` varchar(128) COLLATE utf8mb4_danish_ci DEFAULT NULL COMMENT 'maildetails',
	`24so_code` int(8) DEFAULT NULL,
	`ccmail` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	


==================  ===========  ======
name                type         info
==================  ===========  ======
**_projectname**    *String*
**_servicename**    *String*
**code**            *String*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**fm**              *Integer*
**groupname**       *String*
**id**              *Integer*
**mail_body**       *Text*
**mail_cc**         *String*
**mail_subject**    *String*
**mail_support**    *String*
**note**            *String*
**project**         *m2o*
**project_fm**      *Integer*
**project_id**      *Integer*
**retired**         *Boolean*
**service**         *m2o*
**service_id**      *Integer*
**status**          *String*
**sync_date**       *DateTime*
**sync_status**     *String*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
==================  ===========  ======


PublishEvent
====================================================================================================================================================================================


===================  ============  =========================================================================================================================
name                 type          info
===================  ============  =========================================================================================================================
**_thumbnail**       *String*
**_thumbnail2**      *VARCHAR*
**assets**           *m2m*         Relationship between ``PublishEvent.assets``and ``Asset.publish_events``
**audit**            *String*
**code**             *String*      String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**       *DateTime*
**created_by**       *one_sided*
**created_by_id**    *Integer*
**created_by_str**   *String*
**data**             *PickleType*
**filename**         *String*
**files**            *m2m*         Relationship between ``PublishEvent.files``and ``ProjectFile.publish_events``
**id**               *Integer*
**link_code**        *Unicode*     Helper column - this uses actual entity names (at the time theconnection is made). Should not be used in production
**link_type**        *Unicode*
**master**           *Boolean*
**message**          *Unicode*
**path_base**        *String*
**path_full**        *String*
**project**          *m2o*
**project_id**       *Integer*
**projectname**      *Unicode*
**public**           *Boolean*
**publish**          *Boolean*
**qshot_version**    *String*
**release**          *Boolean*
**retired**          *Boolean*
**scenes**           *m2m*         Relationship between ``PublishEvent.scenes``and ``Scene.publish_events``
**sequences**        *m2m*         Relationship between ``PublishEvent.sequences``and ``Sequence.publish_events``
**shots**            *m2m*         Relationship between ``PublishEvent.shots``and ``Shot.publish_events``
**snapshot**         *Boolean*
**snapshot_date**    *DateTime*
**snapshot_dir**     *String*
**snapshot_file**    *String*
**software**         *String*
**sourcefile_date**  *DateTime*
**step**             *String*
**tagstr**           *String*
**updated_at**       *DateTime*
**updated_by**       *one_sided*
**updated_by_id**    *Integer*
**updated_by_str**   *String*
**variation**        *String*
**version**          *Integer*
===================  ============  =========================================================================================================================


Renderjob
====================================================================================================================================================================================


=======================  ===========  =========================================================================================================================
name                     type         info
=======================  ===========  =========================================================================================================================
**_thumbnail**           *VARCHAR*
**_thumbnail2**          *VARCHAR*
**api**                  *Integer*
**arnold_log**           *Integer*
**chunks**               *Integer*
**code**                 *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**complete**             *Integer*
**cpu_use**              *Integer*
**created_at**           *DateTime*
**created_by**           *one_sided*
**created_by_id**        *Integer*
**created_by_str**       *String*
**deleted**              *Integer*
**dirty**                *Integer*
**fucked**               *Integer*
**groups**               *Text*
**id**                   *Integer*
**lastupdate**           *Integer*
**name**                 *String*
**peak**                 *Integer*
**priority**             *Integer*
**project_done**         *Integer*
**project_id**           *Integer*
**projectname**          *String*
**rendertype**           *String*
**rendertype_override**  *String*
**retired**              *Boolean*
**running**              *Integer*
**shot**                 *m2o*
**shot_id**              *Integer*
**status**               *String*
**status_override**      *String*
**timecomplete**         *DateTime*
**timestart**            *DateTime*
**timesubmit**           *DateTime*
**tm_timecomplete**      *Integer*
**tm_timestart**         *Integer*
**tm_timesubmit**        *Integer*
**updated_at**           *DateTime*
**updated_by**           *one_sided*
**updated_by_id**        *Integer*
**updated_by_str**       *String*
**user**                 *String*
**version**              *m2o*
**version_id**           *Integer*
**waiting**              *Integer*
=======================  ===========  =========================================================================================================================


Reply
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**author**          *String*
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**content**         *String*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**id**              *Integer*
**mail_sent**       *Boolean*
**note**            *m2o*        One to many: ``Note.replies`` / ``Reply.note`` (relationship)
**note_id**         *Integer*    One to many: ``Note.replies`` / ``Reply.note`` (foreign key)
**retired**         *Boolean*
**status**          *String*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**written_by**      *String*
==================  ===========  =========================================================================================================================


Retired
====================================================================================================================================================================================


==================  ============  ======
name                type          info
==================  ============  ======
**code**            *Unicode*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**data**            *PickleType*
**entity_id**       *Integer*
**entity_type**     *String*
**id**              *Integer*
**projectname**     *String*
**restored**        *Boolean*
**retired**         *Boolean*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
==================  ============  ======


Role
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**bonus**           *Text*
**category**        *String*
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**cost_day**        *Integer*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**department**      *m2o*
**department_id**   *Integer*
**description**     *Text*
**fm**              *Integer*
**id**              *Integer*
**label_en**        *String*
**label_no**        *String*
**location**        *String*
**order**           *Integer*
**positions**       *o2m*
**requirements**    *Text*
**responsibility**  *Text*
**retired**         *Boolean*
**sync_date**       *DateTime*
**sync_status**     *String*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
==================  ===========  =========================================================================================================================


Scene
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**assets**          *m2m*        Relationship between ``Scene.assets``and ``Asset.scenes``
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**description**     *Unicode*
**id**              *Integer*
**notes**           *m2m*        Relationship between ``Scene.notes``and ``Note.scenes``
**path_base**       *String*
**path_root**       *String*
**project**         *m2o*
**project_files**   *m2m*        Relationship between ``Scene.project_files``and ``ProjectFile.scenes``
**project_id**      *Integer*
**projectname**     *String*
**publish_events**  *m2m*        Relationship between ``Scene.publish_events``and ``PublishEvent.scenes``
**retired**         *Boolean*
**seqname**         *String*
**sequence**        *m2o*        One to many: ``Sequence.scenes`` / ``Scene.sequence`` (relationship)
**sequence_id**     *Integer*    One to many: ``Sequence.scenes`` / ``Scene.sequence`` (foreign key)
**shots**           *o2m*
**tasks**           *o2m*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
==================  ===========  =========================================================================================================================


SchemaColumnDefault
====================================================================================================================================================================================


===============  =========  ======
name             type       info
===============  =========  ======
**column_name**  *String*
**datatype**     *String*
**entity_type**  *String*
**id**           *Integer*
**project**      *m2o*
**project_id**   *Integer*
**projectname**  *Unicode*
**retired**      *Boolean*
**values**       *Text*
===============  =========  ======


Sequence
====================================================================================================================================================================================


====================  ===========  =========================================================================================================================
name                  type         info
====================  ===========  =========================================================================================================================
**_note_count**       *String*
**_thumbnail**        *VARCHAR*
**_thumbnail2**       *VARCHAR*
**_thumbnail_data**   *o2o*
**assets**            *m2m*        Relationship between ``Sequence.assets``and ``Asset.sequences``
**audio**             *String*
**char_names**        *String*
**code**              *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**        *DateTime*
**created_by**        *one_sided*
**created_by_id**     *Integer*
**created_by_str**    *String*
**current_step**      *String*
**customcolumns**     *o2m*
**cut_duration**      *Integer*
**cutitems**          *o2m*
**cutlists**          *m2m*        Relationship between ``Sequence.cutlists``and ``Cutlist.sequences``
**description**       *Unicode*
**files**             *o2m*
**id**                *Integer*
**location**          *String*
**movies**            *o2m*
**notes**             *m2m*        Relationship between ``Sequence.notes``and ``Note.sequences``
**playitems**         *o2m*
**playlists**         *m2m*        Relationship between ``Sequence.playlists``and ``Playlist.sequences``
**production_order**  *Integer*
**project**           *m2o*
**project_files**     *m2m*        Relationship between ``Sequence.project_files``and ``ProjectFile.sequences``
**project_id**        *Integer*
**projectname**       *Unicode*
**publish_events**    *m2m*        Relationship between ``Sequence.publish_events``and ``PublishEvent.sequences``
**retired**           *Boolean*
**scenes**            *o2m*
**seconds**           *String*
**seq_grouping**      *String*
**sequence_type**     *String*
**shot_count**        *Integer*
**shots**             *o2m*
**slates**            *m2m*        Relationship between ``Sequence.slates``and ``Slate.sequences``
**status**            *String*
**tagstr**            *Unicode*
**takes**             *o2m*
**tasks**             *o2m*
**time_of_day**       *Unicode*
**title**             *Unicode*
**updated_at**        *DateTime*
**updated_by**        *one_sided*
**updated_by_id**     *Integer*
**updated_by_str**    *String*
**versions**          *o2m*
====================  ===========  =========================================================================================================================


Service
====================================================================================================================================================================================


==================  ===========  ======
name                type         info
==================  ===========  ======
**code**            *String*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**description**     *String*
**fm**              *Integer*
**id**              *Integer*
**mail_cc**         *String*
**mail_subject**    *String*
**mail_support**    *String*
**order**           *Integer*
**prject_service**  *o2m*
**retired**         *Boolean*
**sync_date**       *DateTime*
**sync_status**     *String*
**type**            *String*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**user_service**    *o2m*
==================  ===========  ======


Shot
====================================================================================================================================================================================


=====================  ============  =========================================================================================================================
name                   type          info
=====================  ============  =========================================================================================================================
**_thumbnail**         *VARCHAR*
**_thumbnail2**        *VARCHAR*
**_thumbnail_data**    *o2o*
**assets**             *m2m*         Relationship between ``Shot.assets``and ``Asset.shots``
**audio**              *String*
**audio_file**         *o2o*
**audio_offset**       *Integer*
**code**               *String*      String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**         *DateTime*
**created_by**         *one_sided*
**created_by_id**      *Integer*
**created_by_str**     *String*
**customcolumns**      *o2m*
**cut_data**           *PickleType*
**cut_duration**       *Integer*     The length of the shot in frames, excluding handles.
**cut_in**             *Integer*     The start frame of the shot - relative to the frame numbers in the source footage.
**cut_order**          *Integer*     Not in use
**cut_out**            *Integer*     The end frame of the shot - relative to the frame numbers in the source footage.
**cutitems**           *o2m*
**cutlists**           *m2m*         Relationship between ``Shot.cutlists``and ``Cutlist.shots``
**description**        *Unicode*
**dialogue**           *Unicode*
**dialogue_english**   *Unicode*
**edit_in**            *Integer*     The start frame of the shot, relative to the whole sequence or movie.
**edit_out**           *Integer*     The end frame of the shot, relative to the whole sequence or movie.
**files**              *o2m*
**fps**                *Integer*
**id**                 *Integer*     Primary key
**location**           *String*
**media**              *o2m*
**movies**             *o2m*
**notes**              *m2m*         Relationship between ``Shot.notes``and ``Note.shots``
**playitems**          *o2m*
**playlists**          *m2m*         Relationship between ``Shot.playlists``and ``Playlist.shots``
**priority**           *Integer*
**project**            *m2o*
**project_files**      *m2m*         Relationship between ``Shot.project_files``and ``ProjectFile.shots``
**project_id**         *Integer*
**projectname**        *Unicode*
**publish_events**     *m2m*         Relationship between ``Shot.publish_events``and ``PublishEvent.shots``
**renderjobs**         *o2m*
**retired**            *Boolean*
**rotate**             *Integer*
**scene**              *m2o*         One to many: ``Scene.shots`` / ``Shot.scene`` (relationship)
**scene_id**           *Integer*     One to many: ``Scene.shots`` / ``Shot.scene`` (foreign key)
**scenename**          *String*
**screenplay**         *Text*
**sec_per_day**        *Float*
**seqname**            *String*
**sequence**           *m2o*         One to many: ``Sequence.shots`` / ``Shot.sequence`` (relationship)
**sequence_id**        *Integer*     One to many: ``Sequence.shots`` / ``Shot.sequence`` (foreign key)
**shotgroup**          *m2o*         One to many: ``Shotgroup.shots`` / ``Shot.shotgroup`` (relationship)
**shotgroup_id**       *Integer*     One to many: ``Shotgroup.shots`` / ``Shot.shotgroup`` (foreign key)
**slate_count**        *Integer*
**slatenames**         *Unicode*
**slates**             *m2m*         Relationship between ``Shot.slates``and ``Slate.shots``
**sm_anim**            *Unicode*
**sm_camera**          *Unicode*
**sm_cameradata**      *Text*        Maya camera data as json
**sm_focallength**     *Float*
**sm_focuspull**       *Boolean*
**sm_framing**         *Unicode*
**sm_mattepaint**      *Unicode*
**sm_moco**            *Unicode*
**sm_notes**           *Unicode*
**sm_passes**          *Unicode*
**sm_rig**             *Unicode*
**sm_set**             *Unicode*
**sm_vfx**             *Unicode*
**status**             *String*
**tagstr**             *Unicode*
**takes**              *m2m*         Relationship between ``Shot.takes``and ``Take.shots``
**tasks**              *o2m*
**time_of_day**        *String*
**title**              *String*
**updated_at**         *DateTime*
**updated_by**         *one_sided*
**updated_by_id**      *Integer*
**updated_by_str**     *String*
**var_groom**          *Unicode*
**var_look**           *Unicode*
**versions**           *o2m*
**vfx_chromakey**      *Boolean*
**vfx_mattepainting**  *Boolean*
**vfx_rigremoval**     *Boolean*
**vfx_roto**           *Boolean*
**vfx_setextension**   *Boolean*
**vfx_tracking**       *Boolean*
=====================  ============  =========================================================================================================================


Shotgroup
====================================================================================================================================================================================




	ShotGroups were used a lot on the Grini movies, for the 'same as'
	functionality. They were superseded by slates on Kardemommeby. ShotGroups
	are exclusive groups of shots, where each shot can only belong to a
	single group - with some half assed gui support, automatic naming of
	groups, and so on. They will probably be deprecated, or refactored into
	something more generic, like `ExclusiveGroup`.
	


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**count**           *Integer*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**id**              *Integer*
**name**            *String*
**project**         *m2o*
**project_id**      *Integer*
**projectname**     *Unicode*
**retired**         *Boolean*
**shotnames**       *String*
**shots**           *o2m*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
==================  ===========  =========================================================================================================================


Skattefunn
====================================================================================================================================================================================


==================  =========  ======
name                type       info
==================  =========  ======
**ac_category**     *Unicode*
**ac_id**           *Integer*
**ac_label**        *Unicode*
**ac_name**         *Unicode*
**ac_number**       *Integer*
**code**            *String*
**comment**         *Unicode*
**date**            *Date*
**day**             *Integer*
**fm**              *Integer*
**fm_project_id**   *Integer*
**hours**           *Float*
**hrs_label**       *Unicode*
**hrs_name**        *Unicode*
**id**              *Integer*
**ignore**          *Boolean*
**key**             *String*
**month**           *Integer*
**project_fm**      *Integer*
**project_id**      *Integer*
**projectname**     *Unicode*
**skatteactivity**  *String*
**skattecomment**   *Unicode*
**skattefunny**     *Boolean*
**skattehours**     *Float*
**skatteproject**   *String*
**sourcedata**      *Text*
**tt**              *Integer*
**user_fm**         *Integer*
**user_id**         *Integer*
**username**        *Unicode*
**year**            *Integer*
==================  =========  ======


Slate
====================================================================================================================================================================================


====================  ===========  =================================================================================================================================
name                  type         info
====================  ===========  =================================================================================================================================
**_thumbnail**        *VARCHAR*
**_thumbnail2**       *VARCHAR*
**animator**          *Unicode*
**aperture**          *String*
**assetnames**        *String*
**assets**            *m2m*        Relationship between ``Slate.assets``and ``Asset.slates``
**camera**            *String*
**camera_assistant**  *Unicode*
**code**              *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comment**           *Unicode*
**created_at**        *DateTime*
**created_by**        *one_sided*
**created_by_id**     *Integer*
**created_by_str**    *String*
**files**             *o2m*
**focal_length**      *Float*
**focus_dist**        *Float*
**focus_pull**        *Boolean*
**hdri**              *String*
**id**                *Integer*
**lens**              *String*
**lighting_camera**   *Unicode*
**machine**           *VARCHAR*
**moco**              *Boolean*
**name**              *String*
**naming**            *Integer*
**notes**             *m2m*        Relationship between ``Slate.notes``and ``Note.slates``
**project**           *m2o*
**project_id**        *Integer*
**projectname**       *Unicode*
**retired**           *Boolean*
**rotate**            *Integer*
**seqcount**          *Integer*
**seqnames**          *String*
**sequences**         *m2m*        Relationship between ``Slate.sequences``and ``Sequence.slates``
**setup**             *String*     For stop motion, the setup of sets and tracker cameras.There may be multiple setups of the same set over the course of production
**shoot_end**         *DateTime*
**shoot_start**       *DateTime*
**shortname**         *String*
**shot_tags**         *Unicode*
**shotcount**         *Integer*
**shotnames**         *String*
**shots**             *m2m*        Relationship between ``Slate.shots``and ``Shot.slates``
**smlightsetup**      *m2o*        One to many: ``SmLightSetup.slates`` / ``Slate.smlightsetup`` (relationship)
**smlightsetup_id**   *Integer*    One to many: ``SmLightSetup.slates`` / ``Slate.smlightsetup`` (foreign key)
**status**            *String*
**tagstr**            *Unicode*
**takecount**         *Integer*
**takenames**         *String*
**takes**             *o2m*
**tasks**             *o2m*
**time_of_day**       *Unicode*
**unit**              *String*     For stop motion, the studio unit where shooting was done
**updated_at**        *DateTime*
**updated_by**        *one_sided*
**updated_by_id**     *Integer*
**updated_by_str**    *String*
====================  ===========  =================================================================================================================================


SmLightSetup
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**_thumbnail**      *VARCHAR*
**_thumbnail2**     *VARCHAR*
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comments**        *Text*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**files**           *o2m*
**hdri_path**       *String*
**id**              *Integer*
**location**        *String*
**project**         *m2o*
**project_id**      *Integer*
**projectname**     *Unicode*
**retired**         *Boolean*
**seqnames**        *String*
**slate_count**     *Integer*
**slatenames**      *String*
**slates**          *o2m*
**status**          *String*
**time_of_day**     *String*
**unit**            *Integer*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**version**         *Integer*
==================  ===========  =========================================================================================================================


Software
====================================================================================================================================================================================


==================  ===========  ======
name                type         info
==================  ===========  ======
**_thumbnail**      *String*
**_thumbnail2**     *VARCHAR*
**code**            *String*
**cost_nok**        *Integer*
**cost_per_tb**     *Integer*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**description**     *String*
**fm**              *Integer*
**id**              *Integer*
**name**            *String*
**retired**         *Boolean*
**software**        *o2m*
**sync_date**       *DateTime*
**sync_status**     *String*
**type**            *String*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**url**             *String*
==================  ===========  ======


SoftwareAssignment
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**_softwarename**   *String*
**_username**       *String*
**active**          *Boolean*
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**id**              *Integer*
**retired**         *Boolean*
**software**        *m2o*
**software_id**     *Integer*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**user**            *m2o*
**user_id**         *Integer*
==================  ===========  =========================================================================================================================


Stuff
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**data**            *Text*
**entity_type**     *String*
**id**              *Integer*
**number**          *Float*
**project**         *m2o*
**project_id**      *Integer*
**projectname**     *Unicode*
**retired**         *Boolean*
**text**            *Text*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
==================  ===========  =========================================================================================================================


Take
====================================================================================================================================================================================


====================  ===========  ================================================================================
name                  type         info
====================  ===========  ================================================================================
**_thumbnail**        *VARCHAR*
**_thumbnail2**       *VARCHAR*
**animator**          *Unicode*
**aperture**          *String*
**audio**             *String*
**audio_file**        *o2o*
**audio_offset**      *Integer*
**camera**            *String*
**camera_assistant**  *Unicode*
**camera_motion**     *String*
**code**              *String*
**comment**           *Unicode*
**created**           *Boolean*
**created_at**        *DateTime*
**created_by**        *one_sided*
**created_by_id**     *Integer*
**created_by_str**    *String*
**customcolumns**     *o2m*
**cut_in**            *Integer*
**cut_in_tc**         *Integer*
**cut_out**           *Integer*
**cut_out_tc**        *Integer*
**description**       *Unicode*
**exposures**         *Integer*
**files**             *o2m*
**finished**          *DateTime*
**id**                *Integer*
**layer**             *String*
**length_full**       *Integer*    Ac
**length_real**       *Integer*    Actual number of frames on disk
**length_xsheet**     *Integer*    Number of frames in Dragonframe - including retiming
**lens**              *String*
**lighting_camera**   *Unicode*
**main**              *Boolean*
**name**              *String*
**notes**             *m2m*        Relationship between ``Take.notes``and ``Note.takes``
**oldest_frame**      *DateTime*   The oldest frame in the whole take folder,  including frames removed by conform.
**project**           *m2o*
**project_id**        *Integer*
**projectname**       *Unicode*
**retired**           *Boolean*
**rotate**            *Integer*
**seqname**           *String*
**sequence**          *m2o*
**sequence_id**       *Integer*
**shotname**          *String*
**shots**             *m2m*        Relationship between ``Take.shots``and ``Shot.takes``
**slate**             *m2o*        One to many: ``Slate.takes`` / ``Take.slate`` (relationship)
**slate_id**          *Integer*    One to many: ``Slate.takes`` / ``Take.slate`` (foreign key)
**slate_status**      *String*
**slatename**         *String*
**started**           *DateTime*   The oldest frame in the main take X1 folder, not including deleted frames.
**status**            *String*
**tagstr**            *Unicode*
**takenum**           *Integer*
**updated_at**        *DateTime*
**updated_by**        *one_sided*
**updated_by_id**     *Integer*
**updated_by_str**    *String*
**versions**          *o2m*
====================  ===========  ================================================================================


Task
====================================================================================================================================================================================


=====================  ===========  ====================================================================
name                   type         info
=====================  ===========  ====================================================================
**_metadata**          *VARCHAR*
**_note_count**        *String*
**_thumbnail**         *VARCHAR*
**_thumbnail2**        *VARCHAR*
**asset**              *m2o*
**asset_id**           *Integer*
**asset_type**         *String*
**bid_days**           *Float*      The estimated time each task should take
**code**               *Unicode*
**comment**            *Unicode*
**created_at**         *DateTime*
**created_by**         *one_sided*
**created_by_id**      *Integer*
**created_by_str**     *String*
**custom_task**        *Boolean*
**days_adjust**        *Float*      Adds or subtracts time from the Bid Days value
**due_date**           *DateTime*
**files**              *o2m*        Relationship between Task.files and Assetfile.task
**id**                 *Integer*
**link_type**          *String*
**master_task**        *Boolean*
**notes**              *m2m*        Relationship between ``Task.notes``and ``Note.tasks``
**priority**           *Integer*
**project**            *m2o*
**project_id**         *Integer*
**projectname**        *Unicode*
**remaining**          *Float*      The number of scheduled days that remain on a task step
**retired**            *Boolean*
**scene**              *m2o*
**scene_id**           *Integer*
**sequence**           *m2o*
**sequence_id**        *Integer*
**shot**               *m2o*
**shot_id**            *Integer*
**slate**              *m2o*
**slate_id**           *Integer*
**start_date**         *DateTime*
**status**             *String*
**status_changed**     *DateTime*
**status_changed_by**  *String*
**step**               *String*
**taskgroup**          *m2o*        One to many: ``TaskGroup.tasks`` / ``Task.taskgroup`` (relationship)
**taskgroup_id**       *Integer*    One to many: ``TaskGroup.tasks`` / ``Task.taskgroup`` (foreign key)
**taskwork**           *o2m*
**tb**                 *Integer*
**updated_at**         *DateTime*
**updated_by**         *one_sided*
**updated_by_id**      *Integer*
**updated_by_str**     *String*
**usernames**          *Unicode*
**users**              *m2m*        Relationship between ``Task.users``and ``User.tasks``
**worked**             *Float*      The number of days that has been spent on a task
=====================  ===========  ====================================================================


TaskGroup
====================================================================================================================================================================================




	Equivalent to Tidsbanken ProjektLinje
	


=======================  ===========  ============================================================================================
name                     type         info
=======================  ===========  ============================================================================================
**_nfi_category**        *String*     DEPRECATED! Cached TaskGroupDefault/NFI value. Do not use in production
**_nfi_name**            *String*     DEPRECATED! Cached TaskGroupDefault/NFI value. Do not use in production
**_nfi_number**          *Integer*    DEPRECATED! Cached TaskGroupDefault/NFI value. Do not use in production
**asset_type**           *String*     Required on TaskGroups where related TaskWorks are connected to asset tasks
**billable**             *Integer*    Some Qore thing. Not sure...
**category**             *String*     Overrides of TaskGroupDefault.category
**code**                 *String*     Overrides of TaskGroupDefault.code.
**code2**                *String*
**comment**              *String*     Various Qore sync errors
**created_at**           *DateTime*
**created_by**           *one_sided*
**created_by_id**        *Integer*
**created_by_str**       *String*     Cached username
**end_date**             *DateTime*
**ended**                *Boolean*
**errors**               *String*     Various Qore sync errors
**fm**                   *Integer*    Filemaker/Qore id
**id**                   *Integer*
**label**                *String*     Overrides of TaskGroupDefault.label
**order**                *Integer*    DEPRECATED! Maybe use for ordering in gui?
**project**              *m2o*
**project_id**           *Integer*
**projectname**          *Unicode*
**qshot_type**           *String*     Entity type. Required on TaskGroups where related TaskWorks are connected to Qshot tasks
**retired**              *Boolean*
**start_date**           *DateTime*
**step**                 *String*     Required on TaskGroups where related TaskWorks are connected to Qshot tasks
**sync_date**            *DateTime*   Date of last sync with Tidsbanken
**sync_status**          *String*     Tidsbanken sync status: ignore, synced, new, updated, error
**taskgroupdefault**     *m2o*        One to many: ``TaskGroupDefault.taskgroups`` / ``TaskGroup.taskgroupdefault`` (relationship)
**taskgroupdefault_id**  *Integer*    One to many: ``TaskGroupDefault.taskgroups`` / ``TaskGroup.taskgroupdefault`` (foreign key)
**tasks**                *o2m*
**taskwork**             *o2m*
**taskwork_count**       *Integer*    Number of TaskWorks using this TaskGroup
**taskwork_total**       *Float*      Number of TaskWorks using this TaskGroup
**tb**                   *Integer*    Tidsbanken id
**updated_at**           *DateTime*
**updated_by**           *one_sided*
**updated_by_id**        *Integer*
**updated_by_str**       *String*     Cached username
=======================  ===========  ============================================================================================


TaskGroupDefault
====================================================================================================================================================================================


===================  ===========  =================================================================================
name                 type         info
===================  ===========  =================================================================================
**asset_type**       *String*     Required on TaskGroups where related TaskWorks are connected to Qshot asset tasks
**category**         *String*     NFI category
**category_label**   *String*     Readable NFI category
**category_number**  *Integer*
**code**             *String*     NFI code
**created_at**       *DateTime*
**created_by**       *one_sided*
**created_by_id**    *Integer*
**created_by_str**   *String*
**description**      *String*
**fm**               *Integer*    Qore database id
**id**               *Integer*
**important**        *Boolean*
**label**            *String*     Readable NFI code
**number**           *Integer*    NFI number
**qshot_type**       *String*     Required on TaskGroups where related TaskWorks are connected to Qshot tasks
**retired**          *Boolean*
**step**             *String*     Required on TaskGroups where related TaskWorks are connected to Qshot tasks
**taskgroup_count**  *Integer*
**taskgroups**       *o2m*
**updated_at**       *DateTime*
**updated_by**       *one_sided*
**updated_by_id**    *Integer*
**updated_by_str**   *String*
**version**          *Integer*    NFI accounts version
===================  ===========  =================================================================================


TaskWork
====================================================================================================================================================================================


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**_metadata**       *Text*
**_thumbnail**      *VARCHAR*
**_thumbnail2**     *VARCHAR*
**asset_type**      *String*
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comment**         *Unicode*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**date**            *Date*
**debug**           *Text*
**fm**              *Integer*
**groupname**       *String*
**hours**           *Float*
**id**              *Integer*
**link_type**       *String*
**name**            *String*
**project**         *m2o*
**project_id**      *Integer*
**projectname**     *Unicode*
**retired**         *Boolean*
**status**          *String*
**step**            *String*
**task**            *m2o*        One to many: ``Task.taskwork`` / ``TaskWork.task`` (relationship)
**task_id**         *Integer*    One to many: ``Task.taskwork`` / ``TaskWork.task`` (foreign key)
**taskgroup**       *m2o*        One to many: ``TaskGroup.taskwork`` / ``TaskWork.taskgroup`` (relationship)
**taskgroup_id**    *Integer*    One to many: ``TaskGroup.taskwork`` / ``TaskWork.taskgroup`` (foreign key)
**taskgroup_name**  *String*
**taskwork**        *o2m*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
**user**            *m2o*        One to many: ``User.taskwork`` / ``TaskWork.user`` (relationship)
**user_id**         *Integer*    One to many: ``User.taskwork`` / ``TaskWork.user`` (foreign key)
**username**        *String*
==================  ===========  =========================================================================================================================


Thumbnail
====================================================================================================================================================================================



Not in use yet, but should be


=======================  ============  =========================================================================================================================
name                     type          info
=======================  ============  =========================================================================================================================
**asset**                *o2o*
**asset_id**             *Integer*
**code**                 *String*      String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**created_at**           *DateTime*
**created_by**           *one_sided*
**created_by_id**        *Integer*
**created_by_str**       *String*
**data**                 *PickleType*
**entity_type**          *String*
**ext**                  *String*
**f_created_at**         *DateTime*
**f_error**              *String*
**f_framenums**          *String*
**f_frames**             *Integer*
**f_gapsize**            *Integer*
**f_path**               *String*
**f_sizes**              *Integer*
**gallery_id**           *Integer*
**id**                   *Integer*
**moved**                *Boolean*
**movie**                *String*
**parent_project_id**    *Integer*
**project_id**           *Integer*
**retired**              *Boolean*
**sequence**             *o2o*
**sequence_id**          *Integer*
**shot**                 *o2o*
**shot_id**              *Integer*
**source**               *String*
**source_in**            *Integer*
**source_out**           *Integer*
**t_created_at**         *DateTime*
**t_date**               *DateTime*
**t_fit**                *String*
**t_frames**             *Integer*
**t_origin**             *String*
**t_path**               *String*
**t_sizes**              *String*
**t_source**             *String*
**t_source_date**        *DateTime*
**t_source_dimensions**  *String*
**t_source_filesize**    *Float*
**t_sourceframe**        *Integer*
**updated_at**           *DateTime*
**updated_by**           *one_sided*
**updated_by_id**        *Integer*
**updated_by_str**       *String*
**user_id**              *Integer*
**version**              *o2o*
**version_id**           *Integer*
=======================  ============  =========================================================================================================================


TidsBiffen
====================================================================================================================================================================================


==================  ==========  ===========================================================================
name                type        info
==================  ==========  ===========================================================================
**code**            *String*
**column**          *String*
**created_at**      *DateTime*
**created_by_str**  *String*
**id**              *Integer*
**sync_date**       *DateTime*
**sync_status**     *String*
**taskwork**        *m2o*       One to many: ``TaskWork.taskwork`` / ``TidsBiffen.taskwork`` (relationship)
**taskwork_id**     *Integer*   One to many: ``TaskWork.taskwork`` / ``TidsBiffen.taskwork`` (foreign key)
**updated_at**      *DateTime*
**updated_by_str**  *String*
**user_id**         *Integer*
**value**           *String*
==================  ==========  ===========================================================================


User
====================================================================================================================================================================================




	::

	   ===================  ============   ===========================================
	   name                 type           Description
	   ===================  ============   ===========================================
	   **active**           *Boolean*      User is currently working
	   **assign_tasks**     *Boolean*      Show user name in task menus
	   **code**             *String*       Internal
	   **email**            *String*       User's work email
	   **email_private**    *String*       User's private email. This may be deprecated because of GDPR
	   **firstname**        *String*
	   **fm**               *Integer*      Qvisten only. The user's id in FileMaker
	   **info**             *String*       Usually the user's job title
	   **lastname**         *Unicode*
	   **location**         *String*       Oslo, external, Kristiansand, etc
	   **login**            *String*       Computer user name. This is what is used to automatically log in the user in Qshot gui
	   **long_gone**        *Boolean*      User hasn't worked for Qvisten in a long while. Will be hidden in gui by default
	   **name**             *Unicode*
	   **phone**            *String*
	   **shortname**        *Unicode*
	   ===================  ============   ===========================================
	


==================  ===========  =========================================================================================================================
name                type         info
==================  ===========  =========================================================================================================================
**_read_notes**     *String*
**_thumbnail**      *VARCHAR*
**_thumbnail2**     *VARCHAR*
**active**          *Boolean*
**address**         *Unicode*
**assign_tasks**    *Boolean*
**city**            *Unicode*
**code**            *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**computers**       *o2m*
**country**         *Unicode*
**created_at**      *DateTime*
**created_by**      *one_sided*
**created_by_id**   *Integer*
**created_by_str**  *String*
**dconfig**         *o2m*
**email**           *String*
**email_private**   *String*
**end_date**        *DateTime*
**firstname**       *String*
**fm**              *Integer*    ID of corresponding entry in ShitMaker
**fm_nickname**     *Unicode*
**fm_shortname**    *Unicode*
**id**              *Integer*
**info**            *Text*
**languages**       *Unicode*
**lastname**        *Unicode*
**location**        *String*
**login**           *String*
**long_gone**       *Boolean*
**middlename**      *Unicode*
**name**            *Unicode*
**nationality**     *Unicode*
**payment_type**    *String*
**phone**           *String*
**positions**       *o2m*
**postcode**        *Integer*
**qshot_user**      *Boolean*
**remote**          *Boolean*
**retired**         *Boolean*
**services**        *o2m*
**shortname**       *Unicode*
**software**        *o2m*
**start_date**      *DateTime*
**tasks**           *m2m*        Relationship between ``User.tasks``and ``Task.users``
**taskwork**        *o2m*
**tb**              *Integer*    ID of corresponding entry in TiffBiffen
**title**           *Unicode*
**updated_at**      *DateTime*
**updated_by**      *one_sided*
**updated_by_id**   *Integer*
**updated_by_str**  *String*
==================  ===========  =========================================================================================================================


UserService
====================================================================================================================================================================================




	CREATE TABLE `qa_employees_join_services` (
	  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
	  `employees_id` int(11) DEFAULT NULL,
	  `services_id` int(11) DEFAULT NULL,
	  `created` timestamp NULL DEFAULT current_timestamp(),
	  `modified` timestamp NULL DEFAULT NULL ON UPDATE current_timestamp(),
	  `username` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `password` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `status` varchar(16) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT 'disabled',
	  `uuid` varchar(128) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `data` varchar(255) COLLATE utf8mb4_danish_ci DEFAULT NULL COMMENT 'for tripletex etc.',
	  `startdate` date DEFAULT NULL,
	  `enddate` date DEFAULT NULL,
	  `supportmail` varchar(48) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `emailwork` varchar(48) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `mailbody` varchar(2000) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `meta` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `mailsubject` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `note` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `ccmail` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL
	  


===================  ===========  ======
name                 type         info
===================  ===========  ======
**_servicename**     *String*
**_username**        *String*
**code**             *String*
**created_at**       *DateTime*
**created_by**       *one_sided*
**created_by_id**    *Integer*
**created_by_str**   *String*
**data**             *String*
**end_date**         *Date*
**fm**               *Integer*
**id**               *Integer*
**mail_body**        *String*
**mail_cc**          *String*
**mail_subject**     *String*
**mail_support**     *String*
**meta**             *String*
**note**             *String*
**retired**          *Boolean*
**service**          *m2o*
**service_fm**       *Integer*
**service_fm_name**  *String*
**service_id**       *Integer*
**start_date**       *Date*
**status**           *String*
**sync_date**        *DateTime*
**sync_status**      *String*
**updated_at**       *DateTime*
**updated_by**       *one_sided*
**updated_by_id**    *Integer*
**updated_by_str**   *String*
**user**             *m2o*
**user_fm**          *Integer*
**user_fm_name**     *String*
**user_id**          *Integer*
===================  ===========  ======


Version
====================================================================================================================================================================================


=======================  ===========  =========================================================================================================================
name                     type         info
=======================  ===========  =========================================================================================================================
**_errors**              *VARCHAR*
**_filetypes**           *String*
**_metadata**            *VARCHAR*
**_render_passes**       *VARCHAR*
**_thumbnail**           *VARCHAR*
**_thumbnail2**          *VARCHAR*
**_thumbnail_data**      *o2o*
**audio**                *String*
**audio_offset**         *Integer*
**blast_version**        *Integer*
**code**                 *String*     String(256) - The entity's name. This is required on all entity types, and usually must be unique on a per project basis.
**comment**              *VARCHAR*
**created_at**           *DateTime*
**created_by**           *one_sided*
**created_by_id**        *Integer*
**created_by_str**       *String*
**current**              *Boolean*
**customcolumns**        *o2m*
**cut_items**            *o2m*
**cutlists**             *m2m*        Relationship between ``Version.cutlists``and ``Cutlist.versions``
**date_dnxhd**           *DateTime*
**date_fullres**         *DateTime*
**date_h264**            *DateTime*
**date_proxy**           *DateTime*
**deep**                 *Boolean*
**has_dnxhd**            *Boolean*
**has_fullres**          *Boolean*
**has_h264**             *Boolean*
**has_proxy**            *Boolean*
**head**                 *Integer*
**height**               *Integer*
**id**                   *Integer*
**layer**                *String*
**length**               *Integer*
**master**               *Boolean*
**media**                *o2m*
**missing_frameranges**  *String*
**movie**                *o2o*
**movie_date**           *DateTime*
**movie_outdated**       *Boolean*
**name**                 *VARCHAR*
**newest**               *DateTime*
**notes**                *m2m*        Relationship between ``Version.notes``and ``Note.versions``
**oldest**               *DateTime*
**path_base**            *VARCHAR*
**path_movie**           *VARCHAR*
**path_root**            *VARCHAR*
**play_items**           *o2m*
**playlists**            *m2m*        Relationship between ``Version.playlists``and ``Playlist.versions``
**project**              *m2o*
**project_id**           *Integer*
**projectname**          *Unicode*
**renderjobs**           *o2m*
**retired**              *Boolean*
**rotate**               *Integer*
**seqname**              *VARCHAR*
**sequence**             *m2o*
**sequence_id**          *Integer*
**shot**                 *m2o*
**shot_id**              *Integer*
**shotname**             *VARCHAR*
**size**                 *Integer*
**source_in**            *Integer*
**source_out**           *Integer*
**status**               *String*
**step**                 *String*
**tagstr**               *Unicode*
**tail**                 *Integer*
**take**                 *m2o*
**take_id**              *Integer*
**updated_at**           *DateTime*
**updated_by**           *one_sided*
**updated_by_id**        *Integer*
**updated_by_str**       *String*
**version_number**       *Integer*
**width**                *Integer*
=======================  ===========  =========================================================================================================================


Work
====================================================================================================================================================================================




	This table holds a cached version of normalized data from Filemaker's
	qa_hours table. It is not actually used for anything in production - it is
	simply a placeholder to make it possible to build queries that can be used
	on filemaker.qa_hours. We'll use the standard Qshot api to construct the
	query, then we extract the clauses from the query string and pad it on to a
	DIFFERENT query that we'll run with the FileMaker database. This is so hacky
	that words fail me, but actually it works like a charm. Good luck
	refactoring it though...
	


=====================  ===========  ======
name                   type         info
=====================  ===========  ======
**code**               *String*
**comment**            *Unicode*
**created_at**         *DateTime*
**created_by**         *one_sided*
**created_by_id**      *Integer*
**created_by_str**     *String*
**date**               *Date*
**day**                *Integer*
**fm**                 *Integer*
**fm_activity_ended**  *Boolean*
**fm_activity_id**     *Integer*
**fm_activity_label**  *String*
**fm_category_label**  *String*
**fm_employee_id**     *Integer*
**fm_project_id**      *Integer*
**fm_project_name**    *String*
**fm_username**        *String*
**hours**              *Float*
**id**                 *Integer*
**qs_meta**            *String*
**retired**            *Boolean*
**sheet_day_1**        *DECIMAL*
**sheet_day_10**       *DECIMAL*
**sheet_day_11**       *DECIMAL*
**sheet_day_12**       *DECIMAL*
**sheet_day_13**       *DECIMAL*
**sheet_day_14**       *DECIMAL*
**sheet_day_15**       *DECIMAL*
**sheet_day_16**       *DECIMAL*
**sheet_day_17**       *DECIMAL*
**sheet_day_18**       *DECIMAL*
**sheet_day_19**       *DECIMAL*
**sheet_day_2**        *DECIMAL*
**sheet_day_20**       *DECIMAL*
**sheet_day_21**       *DECIMAL*
**sheet_day_22**       *DECIMAL*
**sheet_day_23**       *DECIMAL*
**sheet_day_24**       *DECIMAL*
**sheet_day_25**       *DECIMAL*
**sheet_day_26**       *DECIMAL*
**sheet_day_27**       *DECIMAL*
**sheet_day_28**       *DECIMAL*
**sheet_day_29**       *DECIMAL*
**sheet_day_3**        *DECIMAL*
**sheet_day_30**       *DECIMAL*
**sheet_day_31**       *DECIMAL*
**sheet_day_4**        *DECIMAL*
**sheet_day_5**        *DECIMAL*
**sheet_day_6**        *DECIMAL*
**sheet_day_7**        *DECIMAL*
**sheet_day_8**        *DECIMAL*
**sheet_day_9**        *DECIMAL*
**sheet_month**        *Integer*
**sheet_year**         *Integer*
**status**             *String*
**updated_at**         *DateTime*
**updated_by**         *one_sided*
**updated_by_id**      *Integer*
**updated_by_str**     *String*
**user_id**            *Integer*
=====================  ===========  ======