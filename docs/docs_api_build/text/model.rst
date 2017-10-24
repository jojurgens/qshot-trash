Database Model Classes
------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------





Activity
====================================================================================================================================================================================


==================  ============  ============================================================================================  ==========
name                type          info                                                                                          nullable
==================  ============  ============================================================================================  ==========
**_thumbnail**      *VARCHAR*                                                                                                   True
**_thumbnail2**     *VARCHAR*                                                                                                   True
**asset_id**        *Integer*                                                                                                   True
**code**            *String*                                                                                                    True
**created_at**      *DateTime*                                                                                                  True
**created_by**      *one_sided*                                                                                                 True
**created_by_id**   *Integer*                                                                                                   True
**created_by_str**  *String*                                                                                                    True
**data**            *PickleType*                                                                                                True
**date1**           *DateTime*                                                                                                  True
**entity_code**     *String*                                                                                                    True
**entity_id**       *Integer*                                                                                                   True
**entity_type**     *String*                                                                                                    True
**event_id**        *Integer*                                                                                                   True
**group**           *String*                                                                                                    True
**id**              *Integer*     The record's primary key                                                                      False
**name**            *String*                                                                                                    True
**project_id**      *Integer*                                                                                                   True
**projectname**     *String*                                                                                                    True
**retired**         *Boolean*     If 1, record should be considered deleted. If 2, record should be omitted from most queries.  False
**sequence_code**   *String*                                                                                                    True
**sequence_id**     *Integer*                                                                                                   True
**shot_code**       *String*                                                                                                    True
**shot_id**         *Integer*                                                                                                   True
**shotname**        *String*                                                                                                    True
**take_code**       *String*                                                                                                    True
**take_id**         *Integer*                                                                                                   True
**text**            *Unicode*                                                                                                   True
**updated_at**      *DateTime*                                                                                                  True
**updated_by**      *one_sided*                                                                                                 True
**updated_by_id**   *Integer*                                                                                                   True
**updated_by_str**  *String*                                                                                                    True
**version_code**    *String*                                                                                                    True
**version_id**      *Integer*                                                                                                   True
==================  ============  ============================================================================================  ==========


Asset
====================================================================================================================================================================================



Assets are the individual entities that make up a shot; such as characters,
	props and sets.

	We consider matte paintings, background plates and so on as elements,
	rather than assets. We do not have any definition or tracking of sub-asset
	components, such as textures and shaders.

	All new assets must be initialized with a :class:`~qshot.sql.model.Project`
	link and a name (code). The name should preferably not have any spaces and
	none-standard characters, but this is not an absolute requirement.

	Assets can own tasks and gallery items, and can be linked to sequences, shots and scenes.

	The `type` property is used to distinguish between different asset types -
	such as *char, prop, set, vehicle* and *setdress*.
	


===================  ===========  =====================================================================================================================================================  ==========
name                 type         info                                                                                                                                                   nullable
===================  ===========  =====================================================================================================================================================  ==========
**_path_meta**       *VARCHAR*    Decrepating                                                                                                                                            True
**_thumbnail**       *VARCHAR*                                                                                                                                                           True
**_thumbnail2**      *VARCHAR*                                                                                                                                                           True
**_thumbnail_data**  *o2o*                                                                                                                                                               False
**animatable**       *String*                                                                                                                                                            True
**code**             *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**       *DateTime*                                                                                                                                                          True
**created_by**       *one_sided*                                                                                                                                                         True
**created_by_id**    *Integer*                                                                                                                                                           True
**created_by_str**   *String*                                                                                                                                                            True
**description**      *Unicode*                                                                                                                                                           True
**files**            *o2m*        Relationship between and Asset.files and Assetfile.asset                                                                                               False
**id**               *Integer*    The record's primary key                                                                                                                               False
**notes**            *m2m*        Relationship between ``Asset.notes`` and ``Note.assets``                                                                                               False
**path_ref**         *Unicode*    The path to the main Maya scene that is referenced into animation scenes                                                                               True
**path_root**        *Unicode*    The path to the main asset folder                                                                                                                      True
**project**          *m2o*                                                                                                                                                               True
**project_files**    *m2m*        Relationship between ``Asset.project_files`` and ``ProjectFile.assets``                                                                                False
**project_id**       *Integer*                                                                                                                                                           True
**projectname**      *Unicode*    Same as project.code                                                                                                                                   True
**publish_events**   *m2m*        Relationship between ``Asset.publish_events`` and ``PublishEvent.assets``                                                                              False
**retired**          *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scenes**           *m2m*        Relationship between ``Asset.scenes`` and ``Scene.assets``                                                                                             False
**sequences**        *m2m*        Relationship between ``Asset.sequences`` and ``Sequence.assets``                                                                                       False
**shortname**        *String*                                                                                                                                                            True
**shots**            *m2m*        Relationship between ``Asset.shots`` and ``Shot.assets``                                                                                               False
**status**           *String*                                                                                                                                                            True
**subtype**          *Unicode*    This will  probably be deprecated in favour of using *tags*.                                                                                           True
**tagstr**           *Unicode*                                                                                                                                                           True
**tasks**            *o2m*                                                                                                                                                               False
**technique**        *String*     3d, 3d rig, stop motion, etc                                                                                                                           True
**type**             *Unicode*    Distinguish between diferent asset categories, such as *char, prop, set, vehicle* and *setdress*                                                       True
**updated_at**       *DateTime*                                                                                                                                                          True
**updated_by**       *one_sided*                                                                                                                                                         True
**updated_by_id**    *Integer*                                                                                                                                                           True
**updated_by_str**   *String*                                                                                                                                                            True
**url**              *String*     Link to web page.                                                                                                                                      True
===================  ===========  =====================================================================================================================================================  ==========


Assetfile
====================================================================================================================================================================================


===========================  ============  =====================================================================================================================================================  ==========
name                         type          info                                                                                                                                                   nullable
===========================  ============  =====================================================================================================================================================  ==========
**_thumbnail**               *VARCHAR*                                                                                                                                                            True
**_thumbnail2**              *VARCHAR*                                                                                                                                                            True
**asset**                    *m2o*         Relationship between and Asset.files and Assetfile.asset                                                                                               True
**asset_id**                 *Integer*                                                                                                                                                            True
**code**                     *String*      String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**comment**                  *VARCHAR*                                                                                                                                                            True
**created_at**               *DateTime*                                                                                                                                                           True
**created_by**               *one_sided*                                                                                                                                                          True
**created_by_id**            *Integer*                                                                                                                                                            True
**created_by_str**           *String*                                                                                                                                                             True
**data**                     *PickleType*                                                                                                                                                         True
**file_created**             *DateTime*                                                                                                                                                           True
**file_modified**            *DateTime*                                                                                                                                                           True
**file_size**                *Integer*                                                                                                                                                            True
**file_size_pretty**         *Unicode*                                                                                                                                                            True
**format**                   *Unicode*                                                                                                                                                            True
**frame**                    *Integer*                                                                                                                                                            True
**id**                       *Integer*     The record's primary key                                                                                                                               False
**link_code**                *Unicode*                                                                                                                                                            True
**link_type**                *Unicode*                                                                                                                                                            True
**name**                     *Unicode*                                                                                                                                                            True
**notes**                    *m2m*         Relationship between ``Assetfile.notes`` and ``Note.assetfiles``                                                                                       False
**path**                     *Unicode*                                                                                                                                                            True
**path_origin**              *Unicode*                                                                                                                                                            True
**project**                  *m2o*                                                                                                                                                                True
**project_id**               *Integer*                                                                                                                                                            True
**projectname**              *Unicode*                                                                                                                                                            True
**retired**                  *Boolean*     If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**sequence**                 *m2o*                                                                                                                                                                True
**sequence_id**              *Integer*                                                                                                                                                            True
**shot**                     *m2o*                                                                                                                                                                True
**shot_id**                  *Integer*                                                                                                                                                            True
**show_in_project_gallery**  *Boolean*                                                                                                                                                            True
**status**                   *Unicode*                                                                                                                                                            True
**status_changed**           *DateTime*                                                                                                                                                           True
**step**                     *Unicode*                                                                                                                                                            True
**take**                     *m2o*                                                                                                                                                                True
**take_id**                  *Integer*                                                                                                                                                            True
**type**                     *Unicode*                                                                                                                                                            True
**updated_at**               *DateTime*                                                                                                                                                           True
**updated_by**               *one_sided*                                                                                                                                                          True
**updated_by_id**            *Integer*                                                                                                                                                            True
**updated_by_str**           *String*                                                                                                                                                             True
**version**                  *Unicode*                                                                                                                                                            True
===========================  ============  =====================================================================================================================================================  ==========


Audiofile
====================================================================================================================================================================================



Represents an audio file connected to a shot


=======================  ============  =====================================================================================================================================================  ==========
name                     type          info                                                                                                                                                   nullable
=======================  ============  =====================================================================================================================================================  ==========
**code**                 *String*      String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**           *DateTime*                                                                                                                                                           True
**created_by**           *one_sided*                                                                                                                                                          True
**created_by_id**        *Integer*                                                                                                                                                            True
**created_by_str**       *String*                                                                                                                                                             True
**data**                 *PickleType*                                                                                                                                                         True
**file_created**         *DateTime*                                                                                                                                                           True
**fps**                  *Integer*                                                                                                                                                            True
**head**                 *Integer*                                                                                                                                                            True
**id**                   *Integer*     The record's primary key                                                                                                                               False
**length**               *Integer*                                                                                                                                                            True
**offset_microseconds**  *Integer*                                                                                                                                                            True
**offset_seconds**       *Float*                                                                                                                                                              True
**path_base**            *String*                                                                                                                                                             True
**path_root**            *String*                                                                                                                                                             True
**retired**              *Boolean*     If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shot**                 *o2o*                                                                                                                                                                True
**shot_id**              *Integer*                                                                                                                                                            True
**sourcefile**           *String*                                                                                                                                                             True
**tail**                 *Integer*                                                                                                                                                            True
**take**                 *o2o*                                                                                                                                                                True
**take_id**              *Integer*                                                                                                                                                            True
**updated_at**           *DateTime*                                                                                                                                                           True
**updated_by**           *one_sided*                                                                                                                                                          True
**updated_by_id**        *Integer*                                                                                                                                                            True
**updated_by_str**       *String*                                                                                                                                                             True
=======================  ============  =====================================================================================================================================================  ==========


Candidate
====================================================================================================================================================================================


=====================  ===========  =====================================================================================================================================================  ==========
name                   type         info                                                                                                                                                   nullable
=====================  ===========  =====================================================================================================================================================  ==========
**additional_info**    *Unicode*                                                                                                                                                           True
**assign_to**          *String*                                                                                                                                                            True
**category**           *Unicode*                                                                                                                                                           True
**city**               *Unicode*    City of residence                                                                                                                                      True
**code**               *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**comment**            *Unicode*                                                                                                                                                           True
**created_at**         *DateTime*                                                                                                                                                          True
**created_by**         *one_sided*                                                                                                                                                         True
**created_by_id**      *Integer*                                                                                                                                                           True
**created_by_str**     *String*                                                                                                                                                            True
**email**              *String*                                                                                                                                                            True
**from_when**          *DateTime*   From when will you potentially be available?                                                                                                           True
**how_find**           *Unicode*    Finally, please tell us how you came across Qvisten and our job openings                                                                               True
**id**                 *Integer*    The record's primary key                                                                                                                               False
**job_ad**             *Unicode*    We currently have these positions available                                                                                                            True
**main_text**          *Text*       Application text                                                                                                                                       True
**name**               *Unicode*                                                                                                                                                           False
**nationality**        *String*     Paste a separate link to your Show-reel here                                                                                                           True
**path_cv**            *Unicode*                                                                                                                                                           True
**path_folder**        *Unicode*                                                                                                                                                           True
**path_showreel**      *Unicode*                                                                                                                                                           True
**phone**              *String*                                                                                                                                                            True
**position**           *Unicode*                                                                                                                                                           True
**project_id**         *Unicode*    Hack. Not actually conneted to any project                                                                                                             True
**retired**            *Boolean*                                                                                                                                                           True
**sent_mail**          *Boolean*                                                                                                                                                           True
**showreel_password**  *String*     Show-reel password if necessary                                                                                                                        True
**strengths**          *Unicode*    Your key strengths                                                                                                                                     True
**submitted**          *DateTime*                                                                                                                                                          True
**tagstr**             *Unicode*                                                                                                                                                           True
**updated_at**         *DateTime*                                                                                                                                                          True
**updated_by**         *one_sided*                                                                                                                                                         True
**updated_by_id**      *Integer*                                                                                                                                                           True
**updated_by_str**     *String*                                                                                                                                                            True
**url_cv**             *String*     Paste a link to your CV or website here                                                                                                                True
**url_showreel**       *String*     Paste a separate link to your Show-reel here                                                                                                           True
=====================  ===========  =====================================================================================================================================================  ==========


Computer
====================================================================================================================================================================================


=========================  ===========  =====================================================================================================================================================  ==========
name                       type         info                                                                                                                                                   nullable
=========================  ===========  =====================================================================================================================================================  ==========
**category**               *String*                                                                                                                                                            True
**code**                   *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**comments**               *Unicode*                                                                                                                                                           True
**comprank_group**         *Integer*                                                                                                                                                           True
**created_at**             *DateTime*                                                                                                                                                          True
**created_by**             *one_sided*                                                                                                                                                         True
**created_by_id**          *Integer*                                                                                                                                                           True
**created_by_str**         *String*                                                                                                                                                            True
**device_type**            *String*                                                                                                                                                            True
**human_readable_memory**  *String*                                                                                                                                                            True
**id**                     *Integer*    The record's primary key                                                                                                                               False
**ip_address**             *String*                                                                                                                                                            True
**last_boot_up_time**      *DateTime*                                                                                                                                                          True
**location**               *String*                                                                                                                                                            True
**manufacturer**           *String*                                                                                                                                                            True
**name**                   *String*                                                                                                                                                            True
**number_of_processors**   *Integer*                                                                                                                                                           True
**primary_owner_name**     *String*                                                                                                                                                            True
**processor_type**         *String*                                                                                                                                                            True
**python_benchmark**       *Float*                                                                                                                                                             True
**qshot**                  *String*                                                                                                                                                            True
**qshot_64**               *String*                                                                                                                                                            True
**qshot_beta**             *String*                                                                                                                                                            True
**raw_model**              *String*                                                                                                                                                            True
**retired**                *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**site**                   *VARCHAR*                                                                                                                                                           True
**spiceworks_id**          *Integer*                                                                                                                                                           True
**spiceworks_sync**        *DateTime*                                                                                                                                                          True
**updated_at**             *DateTime*                                                                                                                                                          True
**updated_by**             *one_sided*                                                                                                                                                         True
**updated_by_id**          *Integer*                                                                                                                                                           True
**updated_by_str**         *String*                                                                                                                                                            True
=========================  ===========  =====================================================================================================================================================  ==========


Config
====================================================================================================================================================================================


==================  ============  ========================  ==========
name                type          info                      nullable
==================  ============  ========================  ==========
**category**        *String*                                True
**code**            *String*                                True
**created_at**      *DateTime*                              True
**created_by**      *one_sided*                             True
**created_by_id**   *Integer*                               True
**created_by_str**  *String*                                True
**data**            *PickleType*                            True
**datatype**        *Unicode*                               True
**description**     *Unicode*                               True
**environment**     *Boolean*                               True
**id**              *Integer*     The record's primary key  False
**key**             *String*                                True
**project**         *m2o*                                   True
**project_config**  *Boolean*                               True
**project_id**      *Integer*                               True
**projectname**     *String*                                True
**protected**       *Boolean*                               True
**qshot**           *Boolean*                               True
**retired**         *Boolean*                               True
**type**            *Unicode*                               True
**updated_at**      *DateTime*                              True
**updated_by**      *one_sided*                             True
**updated_by_id**   *Integer*                               True
**updated_by_str**  *String*                                True
**user**            *m2o*                                   True
**user_id**         *Integer*                               True
**username**        *Unicode*                               True
**value**           *Unicode*                               True
==================  ============  ========================  ==========


Media
====================================================================================================================================================================================


=======================  ===========  =====================================================================================================================================================  ==========
name                     type         info                                                                                                                                                   nullable
=======================  ===========  =====================================================================================================================================================  ==========
**_errors**              *Unicode*                                                                                                                                                           True
**age_difference**       *Integer*                                                                                                                                                           True
**code**                 *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**           *DateTime*                                                                                                                                                          True
**created_by**           *one_sided*                                                                                                                                                         True
**created_by_id**        *Integer*                                                                                                                                                           True
**created_by_str**       *String*                                                                                                                                                            True
**end**                  *Integer*                                                                                                                                                           True
**id**                   *Integer*    The record's primary key                                                                                                                               False
**length**               *Integer*                                                                                                                                                           True
**missing_frameranges**  *String*                                                                                                                                                            True
**newest**               *DateTime*                                                                                                                                                          True
**oldest**               *DateTime*                                                                                                                                                          True
**padding**              *Integer*                                                                                                                                                           True
**path_base**            *String*                                                                                                                                                            True
**path_full**            *String*                                                                                                                                                            True
**path_root**            *String*                                                                                                                                                            True
**project**              *m2o*                                                                                                                                                               True
**project_id**           *Integer*                                                                                                                                                           True
**projectname**          *Unicode*                                                                                                                                                           True
**retired**              *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shot**                 *m2o*                                                                                                                                                               True
**shot_id**              *Integer*                                                                                                                                                           True
**size**                 *Integer*                                                                                                                                                           True
**start**                *Integer*                                                                                                                                                           True
**status**               *String*                                                                                                                                                            True
**type**                 *String*                                                                                                                                                            False
**updated_at**           *DateTime*                                                                                                                                                          True
**updated_by**           *one_sided*                                                                                                                                                         True
**updated_by_id**        *Integer*                                                                                                                                                           True
**updated_by_str**       *String*                                                                                                                                                            True
**version**              *m2o*                                                                                                                                                               True
**version_id**           *Integer*                                                                                                                                                           True
**workdays**             *Integer*                                                                                                                                                           True
=======================  ===========  =====================================================================================================================================================  ==========


Movie
====================================================================================================================================================================================


==================  ============  =====================================================================================================================================================  ==========
name                type          info                                                                                                                                                   nullable
==================  ============  =====================================================================================================================================================  ==========
**_info**           *Unicode*                                                                                                                                                            True
**_thumbnail**      *VARCHAR*                                                                                                                                                            True
**_thumbnail2**     *VARCHAR*                                                                                                                                                            True
**age**             *Integer*                                                                                                                                                            True
**code**            *String*      String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                           True
**created_by**      *one_sided*                                                                                                                                                          True
**created_by_id**   *Integer*                                                                                                                                                            True
**created_by_str**  *String*                                                                                                                                                             True
**file_date**       *DateTime*                                                                                                                                                           True
**file_exists**     *Boolean*                                                                                                                                                            True
**height**          *Integer*                                                                                                                                                            True
**id**              *Integer*     The record's primary key                                                                                                                               False
**info_date**       *DateTime*                                                                                                                                                           True
**is_master**       *Boolean*                                                                                                                                                            True
**khz**             *String*                                                                                                                                                             True
**link_type**       *String*                                                                                                                                                             True
**notes**           *m2m*         Relationship between ``Movie.notes`` and ``Note.movies``                                                                                               False
**path_base**       *String*                                                                                                                                                             True
**path_root**       *String*                                                                                                                                                             True
**project**         *m2o*                                                                                                                                                                True
**project_id**      *Integer*                                                                                                                                                            True
**projectname**     *Unicode*                                                                                                                                                            True
**ratio**           *String*                                                                                                                                                             True
**retired**         *Boolean*     If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**seqname**         *Unicode*                                                                                                                                                            True
**sequence**        *m2o*                                                                                                                                                                True
**sequence_id**     *Integer*                                                                                                                                                            True
**shot**            *m2o*                                                                                                                                                                True
**shot_id**         *Integer*                                                                                                                                                            True
**shotname**        *Unicode*                                                                                                                                                            True
**size_bytes**      *BigInteger*                                                                                                                                                         True
**status**          *String*                                                                                                                                                             True
**step**            *String*                                                                                                                                                             True
**updated_at**      *DateTime*                                                                                                                                                           True
**updated_by**      *one_sided*                                                                                                                                                          True
**updated_by_id**   *Integer*                                                                                                                                                            True
**updated_by_str**  *String*                                                                                                                                                             True
**version**         *o2o*                                                                                                                                                                True
**version_id**      *Integer*                                                                                                                                                            True
**width**           *Integer*                                                                                                                                                            True
==================  ============  =====================================================================================================================================================  ==========


Note
====================================================================================================================================================================================


======================  ===========  =====================================================================================================================================================  ==========
name                    type         info                                                                                                                                                   nullable
======================  ===========  =====================================================================================================================================================  ==========
**_thumbnail**          *VARCHAR*                                                                                                                                                           True
**_thumbnail2**         *VARCHAR*                                                                                                                                                           True
**assetfiles**          *m2m*        Relationship between ``Note.assetfiles`` and ``Assetfile.notes``                                                                                       False
**assets**              *m2m*        Relationship between ``Note.assets`` and ``Asset.notes``                                                                                               False
**attachment**          *Text*                                                                                                                                                              True
**author**              *String*                                                                                                                                                            True
**closed**              *Boolean*                                                                                                                                                           True
**code**                *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**content**             *String*                                                                                                                                                            True
**created_at**          *DateTime*                                                                                                                                                          True
**created_by**          *one_sided*                                                                                                                                                         True
**created_by_id**       *Integer*                                                                                                                                                           True
**created_by_str**      *String*                                                                                                                                                            True
**id**                  *Integer*    The record's primary key                                                                                                                               False
**link_code**           *String*                                                                                                                                                            True
**linked_entity_type**  *String*                                                                                                                                                            True
**movies**              *m2m*        Relationship between ``Note.movies`` and ``Movie.notes``                                                                                               False
**playlists**           *m2m*        Relationship between ``Note.playlists`` and ``Playlist.notes``                                                                                         False
**project**             *m2o*                                                                                                                                                               True
**project_id**          *Integer*                                                                                                                                                           True
**projectname**         *Unicode*                                                                                                                                                           True
**replies**             *o2m*                                                                                                                                                               False
**retired**             *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scenes**              *m2m*        Relationship between ``Note.scenes`` and ``Scene.notes``                                                                                               False
**sequences**           *m2m*        Relationship between ``Note.sequences`` and ``Sequence.notes``                                                                                         False
**shots**               *m2m*        Relationship between ``Note.shots`` and ``Shot.notes``                                                                                                 False
**status**              *String*                                                                                                                                                            True
**step**                *String*                                                                                                                                                            True
**subject**             *String*                                                                                                                                                            True
**takes**               *m2m*        Relationship between ``Note.takes`` and ``Take.notes``                                                                                                 False
**tasks**               *m2m*        Relationship between ``Note.tasks`` and ``Task.notes``                                                                                                 False
**type**                *String*                                                                                                                                                            True
**updated_at**          *DateTime*                                                                                                                                                          True
**updated_by**          *one_sided*                                                                                                                                                         True
**updated_by_id**       *Integer*                                                                                                                                                           True
**updated_by_str**      *String*                                                                                                                                                            True
**versions**            *m2m*        Relationship between ``Note.versions`` and ``Version.notes``                                                                                           False
======================  ===========  =====================================================================================================================================================  ==========


Playlist
====================================================================================================================================================================================


===================  ===========  =====================================================================================================================================================  ==========
name                 type         info                                                                                                                                                   nullable
===================  ===========  =====================================================================================================================================================  ==========
**_thumbnail**       *VARCHAR*                                                                                                                                                           True
**_thumbnail2**      *VARCHAR*                                                                                                                                                           True
**code**             *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**count**            *Integer*                                                                                                                                                           True
**created_at**       *DateTime*                                                                                                                                                          True
**created_by**       *one_sided*                                                                                                                                                         True
**created_by_id**    *Integer*                                                                                                                                                           True
**created_by_str**   *String*                                                                                                                                                            True
**description**      *VARCHAR*                                                                                                                                                           True
**edl**              *VARCHAR*                                                                                                                                                           True
**id**               *Integer*    The record's primary key                                                                                                                               False
**length**           *Integer*                                                                                                                                                           True
**link_type**        *String*                                                                                                                                                            True
**name**             *String*                                                                                                                                                            True
**notes**            *m2m*        Relationship between ``Playlist.notes`` and ``Note.playlists``                                                                                         False
**playlistentries**  *o2m*                                                                                                                                                               False
**project**          *m2o*                                                                                                                                                               True
**project_id**       *Integer*                                                                                                                                                           True
**projectname**      *Unicode*                                                                                                                                                           True
**retired**          *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shots**            *m2m*        Relationship between ``Playlist.shots`` and ``Shot.playlists``                                                                                         False
**status**           *String*                                                                                                                                                            True
**type**             *String*                                                                                                                                                            True
**updated_at**       *DateTime*                                                                                                                                                          True
**updated_by**       *one_sided*                                                                                                                                                         True
**updated_by_id**    *Integer*                                                                                                                                                           True
**updated_by_str**   *String*                                                                                                                                                            True
===================  ===========  =====================================================================================================================================================  ==========


Playlistentry
====================================================================================================================================================================================


==================  ===========  =====================================================================================================================================================  ==========
name                type         info                                                                                                                                                   nullable
==================  ===========  =====================================================================================================================================================  ==========
**audio**           *String*                                                                                                                                                            True
**audio_offset**    *Integer*                                                                                                                                                           0
**code**            *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                          True
**created_by**      *one_sided*                                                                                                                                                         True
**created_by_id**   *Integer*                                                                                                                                                           True
**created_by_str**  *String*                                                                                                                                                            True
**cut_in**          *Integer*                                                                                                                                                           True
**cut_order**       *Integer*                                                                                                                                                           True
**cut_out**         *Integer*                                                                                                                                                           True
**edit_in**         *Integer*                                                                                                                                                           True
**edit_out**        *Integer*                                                                                                                                                           True
**id**              *Integer*    The record's primary key                                                                                                                               False
**length**          *Integer*                                                                                                                                                           True
**link_code**       *String*                                                                                                                                                            True
**link_type**       *String*                                                                                                                                                            True
**playlist**        *m2o*        One to many: ``Playlist.playlistentries`` / ``Playlistentry.playlist`` (relationship)                                                                  True
**playlist_id**     *Integer*    One to many: ``Playlist.playlistentries`` / ``Playlistentry.playlist`` (foreign key)                                                                   True
**project**         *m2o*                                                                                                                                                               True
**project_id**      *Integer*                                                                                                                                                           True
**projectname**     *Unicode*                                                                                                                                                           True
**retired**         *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shot**            *m2o*        One to many: ``Shot.playlistentries`` / ``Playlistentry.shot`` (relationship)                                                                          True
**shot_id**         *Integer*    One to many: ``Shot.playlistentries`` / ``Playlistentry.shot`` (foreign key)                                                                           True
**updated_at**      *DateTime*                                                                                                                                                          True
**updated_by**      *one_sided*                                                                                                                                                         True
**updated_by_id**   *Integer*                                                                                                                                                           True
**updated_by_str**  *String*                                                                                                                                                            True
**version**         *m2o*        One to many: ``Version.playlistentries`` / ``Playlistentry.version`` (relationship)                                                                    True
**version_id**      *Integer*    One to many: ``Version.playlistentries`` / ``Playlistentry.version`` (foreign key)                                                                     True
==================  ===========  =====================================================================================================================================================  ==========


Project
====================================================================================================================================================================================




	The Project entity is the center of the pipeline. Almost all entities except
	``User`` are children of projects.
	


============================  ===========  =====================================================================================================================================================  ==========
name                          type         info                                                                                                                                                   nullable
============================  ===========  =====================================================================================================================================================  ==========
**_thumbnail**                *VARCHAR*                                                                                                                                                           True
**_thumbnail2**               *VARCHAR*                                                                                                                                                           True
**_thumbnail_source_exists**  *Boolean*                                                                                                                                                           True
**agency**                    *Unicode*                                                                                                                                                           True
**assetfiles**                *o2m*                                                                                                                                                               False
**assets**                    *o2m*                                                                                                                                                               False
**client**                    *Unicode*                                                                                                                                                           True
**code**                      *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**                *DateTime*                                                                                                                                                          True
**created_by**                *one_sided*                                                                                                                                                         True
**created_by_id**             *Integer*                                                                                                                                                           True
**created_by_str**            *String*                                                                                                                                                            True
**credits**                   *Unicode*                                                                                                                                                           True
**crew_art_director**         *Unicode*                                                                                                                                                           True
**crew_director**             *Unicode*                                                                                                                                                           True
**crew_producer**             *Unicode*                                                                                                                                                           True
**crew_production_manager**   *Unicode*                                                                                                                                                           True
**crew_supervisor**           *Unicode*                                                                                                                                                           True
**dconfig**                   *o2m*                                                                                                                                                               False
**description**               *Unicode*                                                                                                                                                           True
**due_date**                  *Date*                                                                                                                                                              True
**file_count**                *Integer*                                                                                                                                                           True
**fps**                       *Integer*                                                                                                                                                           True
**id**                        *Integer*    The record's primary key                                                                                                                               False
**medias**                    *o2m*                                                                                                                                                               False
**movies**                    *o2m*                                                                                                                                                               False
**name**                      *Unicode*                                                                                                                                                           True
**notes**                     *o2m*                                                                                                                                                               False
**online_verified**           *Boolean*                                                                                                                                                           True
**path_movie**                *Unicode*                                                                                                                                                           True
**path_movie_exists**         *Boolean*                                                                                                                                                           True
**path_offline**              *Unicode*                                                                                                                                                           True
**path_offline_exists**       *Boolean*                                                                                                                                                           True
**path_online**               *Unicode*                                                                                                                                                           True
**path_online_exists**        *Boolean*                                                                                                                                                           True
**path_root**                 *Unicode*                                                                                                                                                           True
**path_root_exists**          *Boolean*                                                                                                                                                           True
**pitch**                     *Boolean*                                                                                                                                                           True
**playlistentries**           *o2m*                                                                                                                                                               False
**playlists**                 *o2m*                                                                                                                                                               False
**project_id**                *Integer*                                                                                                                                                           True
**project_type**              *String*                                                                                                                                                            True
**projectfiles**              *o2m*                                                                                                                                                               False
**publishevents**             *o2m*                                                                                                                                                               False
**report**                    *String*                                                                                                                                                            True
**resolution**                *String*                                                                                                                                                            True
**retired**                   *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scenes**                    *o2m*                                                                                                                                                               False
**sequences**                 *o2m*                                                                                                                                                               False
**shotgroups**                *o2m*                                                                                                                                                               False
**shots**                     *o2m*                                                                                                                                                               False
**size**                      *Integer*                                                                                                                                                           True
**start_date**                *Date*                                                                                                                                                              True
**status**                    *String*                                                                                                                                                            True
**tag_str**                   *Unicode*                                                                                                                                                           True
**takes**                     *o2m*                                                                                                                                                               False
**tape**                      *String*                                                                                                                                                            True
**tasks**                     *o2m*                                                                                                                                                               False
**technique**                 *String*                                                                                                                                                            True
**updated_at**                *DateTime*                                                                                                                                                          True
**updated_by**                *one_sided*                                                                                                                                                         True
**updated_by_id**             *Integer*                                                                                                                                                           True
**updated_by_str**            *String*                                                                                                                                                            True
**users**                     *m2m*        Relationship between ``Project.users`` and ``User.projects``                                                                                           False
**versions**                  *o2m*                                                                                                                                                               False
**vimeo**                     *String*                                                                                                                                                            True
**year**                      *Integer*                                                                                                                                                           True
**youtube**                   *String*                                                                                                                                                            True
============================  ===========  =====================================================================================================================================================  ==========


ProjectFile
====================================================================================================================================================================================


===================  ============  =====================================================================================================================================================  ==========
name                 type          info                                                                                                                                                   nullable
===================  ============  =====================================================================================================================================================  ==========
**_thumbnail**       *VARCHAR*                                                                                                                                                            True
**_thumbnail2**      *VARCHAR*                                                                                                                                                            True
**assets**           *m2m*         Relationship between ``ProjectFile.assets`` and ``Asset.project_files``                                                                                False
**audit**            *String*                                                                                                                                                             True
**category**         *String*                                                                                                                                                             True
**children**         *m2m*                                                                                                                                                                False
**code**             *String*      String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**comments**         *String*                                                                                                                                                             True
**created_at**       *DateTime*                                                                                                                                                           True
**created_by**       *one_sided*                                                                                                                                                          True
**created_by_id**    *Integer*                                                                                                                                                            True
**created_by_str**   *String*                                                                                                                                                             True
**data**             *PickleType*                                                                                                                                                         True
**file_created**     *DateTime*                                                                                                                                                           True
**file_exists**      *Boolean*                                                                                                                                                            True
**file_ext**         *String*                                                                                                                                                             True
**file_last_seen**   *DateTime*                                                                                                                                                           True
**file_modified**    *DateTime*                                                                                                                                                           True
**file_name**        *Unicode*                                                                                                                                                            True
**file_size_bytes**  *BigInteger*                                                                                                                                                         True
**file_size_mb**     *Float*                                                                                                                                                              True
**id**               *Integer*                                                                                                                                                            False
**link_code**        *Unicode*     Helper column - this uses actual entity names (at the time theconnection is made). Should not be used in production                                    True
**link_type**        *Unicode*                                                                                                                                                            True
**master**           *Boolean*                                                                                                                                                            True
**name**             *Unicode*                                                                                                                                                            True
**parents**          *m2m*                                                                                                                                                                False
**path_base**        *String*                                                                                                                                                             True
**project**          *m2o*                                                                                                                                                                True
**project_id**       *Integer*                                                                                                                                                            True
**projectname**      *Unicode*                                                                                                                                                            True
**publish_events**   *m2m*         Relationship between ``ProjectFile.publish_events`` and ``PublishEvent.files``                                                                         False
**published**        *Boolean*                                                                                                                                                            True
**retired**          *Boolean*     If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**sequences**        *m2m*         Relationship between ``ProjectFile.sequences`` and ``Sequence.project_files``                                                                          False
**shots**            *m2m*         Relationship between ``ProjectFile.shots`` and ``Shot.project_files``                                                                                  False
**step**             *String*                                                                                                                                                             True
**tagstr**           *String*                                                                                                                                                             True
**updated_at**       *DateTime*                                                                                                                                                           True
**updated_by**       *one_sided*                                                                                                                                                          True
**updated_by_id**    *Integer*                                                                                                                                                            True
**updated_by_str**   *String*                                                                                                                                                             True
**version**          *Integer*                                                                                                                                                            True
===================  ============  =====================================================================================================================================================  ==========


PublishEvent
====================================================================================================================================================================================


==================  ============  =====================================================================================================================================================  ==========
name                type          info                                                                                                                                                   nullable
==================  ============  =====================================================================================================================================================  ==========
**_thumbnail**      *VARCHAR*                                                                                                                                                            True
**_thumbnail2**     *VARCHAR*                                                                                                                                                            True
**assets**          *m2m*         Relationship between ``PublishEvent.assets`` and ``Asset.publish_events``                                                                              False
**audit**           *String*                                                                                                                                                             True
**code**            *String*      String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                           True
**created_by**      *one_sided*                                                                                                                                                          True
**created_by_id**   *Integer*                                                                                                                                                            True
**created_by_str**  *String*                                                                                                                                                             True
**data**            *PickleType*                                                                                                                                                         True
**files**           *m2m*         Relationship between ``PublishEvent.files`` and ``ProjectFile.publish_events``                                                                         False
**id**              *Integer*     The record's primary key                                                                                                                               False
**link_code**       *Unicode*     Helper column - this uses actual entity names (at the time theconnection is made). Should not be used in production                                    True
**link_type**       *Unicode*                                                                                                                                                            True
**master**          *Boolean*                                                                                                                                                            True
**message**         *Unicode*                                                                                                                                                            True
**name**            *String*                                                                                                                                                             True
**path_base**       *String*                                                                                                                                                             True
**project**         *m2o*                                                                                                                                                                True
**project_id**      *Integer*                                                                                                                                                            True
**projectname**     *Unicode*                                                                                                                                                            True
**public**          *Boolean*                                                                                                                                                            True
**publish**         *Boolean*                                                                                                                                                            True
**release**         *Boolean*                                                                                                                                                            True
**retired**         *Boolean*     If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**sequences**       *m2m*         Relationship between ``PublishEvent.sequences`` and ``Sequence.publish_events``                                                                        False
**shots**           *m2m*         Relationship between ``PublishEvent.shots`` and ``Shot.publish_events``                                                                                False
**snapshot**        *Boolean*                                                                                                                                                            True
**snapshot_file**   *String*                                                                                                                                                             True
**step**            *String*                                                                                                                                                             True
**tagstr**          *String*                                                                                                                                                             True
**updated_at**      *DateTime*                                                                                                                                                           True
**updated_by**      *one_sided*                                                                                                                                                          True
**updated_by_id**   *Integer*                                                                                                                                                            True
**updated_by_str**  *String*                                                                                                                                                             True
==================  ============  =====================================================================================================================================================  ==========


Reply
====================================================================================================================================================================================


==================  ===========  =====================================================================================================================================================  ==========
name                type         info                                                                                                                                                   nullable
==================  ===========  =====================================================================================================================================================  ==========
**author**          *String*                                                                                                                                                            True
**code**            *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**content**         *String*                                                                                                                                                            True
**created_at**      *DateTime*                                                                                                                                                          True
**created_by**      *one_sided*                                                                                                                                                         True
**created_by_id**   *Integer*                                                                                                                                                           True
**created_by_str**  *String*                                                                                                                                                            True
**id**              *Integer*    The record's primary key                                                                                                                               False
**note**            *m2o*                                                                                                                                                               True
**note_id**         *Integer*                                                                                                                                                           True
**retired**         *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**status**          *String*                                                                                                                                                            True
**updated_at**      *DateTime*                                                                                                                                                          True
**updated_by**      *one_sided*                                                                                                                                                         True
**updated_by_id**   *Integer*                                                                                                                                                           True
**updated_by_str**  *String*                                                                                                                                                            True
**written_by**      *String*                                                                                                                                                            True
==================  ===========  =====================================================================================================================================================  ==========


Retired
====================================================================================================================================================================================


==================  ============  ============================================================================================  ==========
name                type          info                                                                                          nullable
==================  ============  ============================================================================================  ==========
**code**            *Unicode*                                                                                                   True
**created_at**      *DateTime*                                                                                                  True
**created_by**      *one_sided*                                                                                                 True
**created_by_id**   *Integer*                                                                                                   True
**created_by_str**  *String*                                                                                                    True
**data**            *PickleType*                                                                                                True
**entity_id**       *Integer*                                                                                                   True
**entity_type**     *String*                                                                                                    True
**id**              *Integer*     The record's primary key                                                                      False
**projectname**     *String*                                                                                                    True
**restored**        *Boolean*                                                                                                   True
**retired**         *Boolean*     If 1, record should be considered deleted. If 2, record should be omitted from most queries.  False
**updated_at**      *DateTime*                                                                                                  True
**updated_by**      *one_sided*                                                                                                 True
**updated_by_id**   *Integer*                                                                                                   True
**updated_by_str**  *String*                                                                                                    True
==================  ============  ============================================================================================  ==========


Scene
====================================================================================================================================================================================


==================  ===========  =====================================================================================================================================================  ==========
name                type         info                                                                                                                                                   nullable
==================  ===========  =====================================================================================================================================================  ==========
**assets**          *m2m*        Relationship between ``Scene.assets`` and ``Asset.scenes``                                                                                             False
**code**            *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                          True
**created_by**      *one_sided*                                                                                                                                                         True
**created_by_id**   *Integer*                                                                                                                                                           True
**created_by_str**  *String*                                                                                                                                                            True
**description**     *Unicode*                                                                                                                                                           True
**id**              *Integer*    The record's primary key                                                                                                                               False
**notes**           *m2m*        Relationship between ``Scene.notes`` and ``Note.scenes``                                                                                               False
**path_base**       *String*                                                                                                                                                            True
**path_root**       *String*                                                                                                                                                            True
**project**         *m2o*                                                                                                                                                               True
**project_id**      *Integer*                                                                                                                                                           True
**projectname**     *String*                                                                                                                                                            True
**retired**         *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**seqname**         *String*                                                                                                                                                            True
**sequence**        *m2o*                                                                                                                                                               True
**sequence_id**     *Integer*                                                                                                                                                           True
**shots**           *o2m*                                                                                                                                                               False
**tasks**           *o2m*                                                                                                                                                               False
**updated_at**      *DateTime*                                                                                                                                                          True
**updated_by**      *one_sided*                                                                                                                                                         True
**updated_by_id**   *Integer*                                                                                                                                                           True
**updated_by_str**  *String*                                                                                                                                                            True
==================  ===========  =====================================================================================================================================================  ==========


Sequence
====================================================================================================================================================================================



Sequences are made up of shots, and (optionally) scenes.

	The Sequence table has only a limited number of unique attributes.
	It also has a number of attributes that *can* be set on a sequence basis,
	but where it may be preferable to set them on each individual shot. These
	include ``time_of_day``, ``location``, and ``status``.

	Finally, each sequence has several summary attributes that are set automatically
	whenever the corresponding attributes are changed on any of the shots that
	belong to the sequence. These include ``shot_count`` and ``cut_duration`` (``length``).

	Note that depending on the workflow chosen, a sequence may be linked to
	several scenes, in addition to being linked to shots. If so, these scene
	records will also be linked to the same shots. We generally define scenes
	as the exact equivalents of Maya scene files, so if a sequence has 10 shots that
	are animated in 3 Maya scenes, the corresponding database record for that
	sequence will have 10 shots and 3 scenes.

	``Sequence`` must be initialized with ``code`` and ``project``.
	Shots may be added later. Each sequence must have unique names on a per project basis.

	``Sequence`` can be linked to ``Asset``, ``Shot``, ``Scene``, ``Version``,
	``Assetfile``, ``Task``
	


===================  ===========  =====================================================================================================================================================  ==========
name                 type         info                                                                                                                                                   nullable
===================  ===========  =====================================================================================================================================================  ==========
**_thumbnail**       *VARCHAR*                                                                                                                                                           True
**_thumbnail2**      *VARCHAR*                                                                                                                                                           True
**_thumbnail_data**  *o2o*                                                                                                                                                               False
**assets**           *m2m*        Relationship between ``Sequence.assets`` and ``Asset.sequences``                                                                                       False
**audio**            *String*                                                                                                                                                            True
**char_names**       *String*                                                                                                                                                            True
**code**             *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**       *DateTime*                                                                                                                                                          True
**created_by**       *one_sided*                                                                                                                                                         True
**created_by_id**    *Integer*                                                                                                                                                           True
**created_by_str**   *String*                                                                                                                                                            True
**cut_duration**     *Integer*                                                                                                                                                           True
**description**      *Unicode*                                                                                                                                                           True
**files**            *o2m*                                                                                                                                                               False
**id**               *Integer*    The record's primary key                                                                                                                               False
**location**         *String*                                                                                                                                                            True
**movies**           *o2m*                                                                                                                                                               False
**notes**            *m2m*        Relationship between ``Sequence.notes`` and ``Note.sequences``                                                                                         False
**project**          *m2o*                                                                                                                                                               True
**project_files**    *m2m*        Relationship between ``Sequence.project_files`` and ``ProjectFile.sequences``                                                                          False
**project_id**       *Integer*                                                                                                                                                           True
**projectname**      *Unicode*                                                                                                                                                           True
**publish_events**   *m2m*        Relationship between ``Sequence.publish_events`` and ``PublishEvent.sequences``                                                                        False
**retired**          *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scenes**           *o2m*                                                                                                                                                               False
**seconds**          *Integer*                                                                                                                                                           True
**seq_grouping**     *String*                                                                                                                                                            True
**shot_count**       *Integer*                                                                                                                                                           True
**shots**            *o2m*                                                                                                                                                               False
**status**           *String*                                                                                                                                                            True
**takes**            *o2m*                                                                                                                                                               False
**tasks**            *o2m*                                                                                                                                                               False
**time_of_day**      *Unicode*                                                                                                                                                           True
**title**            *Unicode*                                                                                                                                                           True
**updated_at**       *DateTime*                                                                                                                                                          True
**updated_by**       *one_sided*                                                                                                                                                         True
**updated_by_id**    *Integer*                                                                                                                                                           True
**updated_by_str**   *String*                                                                                                                                                            True
**versions**         *o2m*                                                                                                                                                               False
===================  ===========  =====================================================================================================================================================  ==========


Shot
====================================================================================================================================================================================


=======================  ============  =====================================================================================================================================================  ==========
name                     type          info                                                                                                                                                   nullable
=======================  ============  =====================================================================================================================================================  ==========
**_cache_parent_child**  *String*                                                                                                                                                             True
**_color**               *String*                                                                                                                                                             True
**_thumbnail**           *VARCHAR*                                                                                                                                                            True
**_thumbnail2**          *VARCHAR*                                                                                                                                                            True
**_thumbnail_data**      *o2o*                                                                                                                                                                False
**assets**               *m2m*         Relationship between ``Shot.assets`` and ``Asset.shots``                                                                                               False
**audio**                *String*                                                                                                                                                             True
**audio_created**        *Date*                                                                                                                                                               True
**audio_file**           *o2o*                                                                                                                                                                False
**audio_offset**         *Integer*                                                                                                                                                            True
**children**             *o2m*                                                                                                                                                                False
**code**                 *String*      String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**comp_week**            *Integer*                                                                                                                                                            True
**created_at**           *DateTime*                                                                                                                                                           True
**created_by**           *one_sided*                                                                                                                                                          True
**created_by_id**        *Integer*                                                                                                                                                            True
**created_by_str**       *String*                                                                                                                                                             True
**cut_data**             *PickleType*                                                                                                                                                         True
**cut_duration**         *Integer*                                                                                                                                                            True
**cut_in**               *Integer*                                                                                                                                                            True
**cut_order**            *Integer*                                                                                                                                                            True
**cut_out**              *Integer*                                                                                                                                                            True
**description**          *Unicode*                                                                                                                                                            True
**dialogue**             *Unicode*                                                                                                                                                            True
**dialogue_english**     *Unicode*                                                                                                                                                            True
**edit_in**              *Integer*                                                                                                                                                            True
**edit_out**             *Integer*                                                                                                                                                            True
**files**                *o2m*                                                                                                                                                                False
**fps**                  *Integer*                                                                                                                                                            True
**has_dialogue**         *Boolean*                                                                                                                                                            True
**id**                   *Integer*     Primary key                                                                                                                                            False
**location**             *String*                                                                                                                                                             True
**media**                *o2m*                                                                                                                                                                False
**movies**               *o2m*                                                                                                                                                                False
**notes**                *m2m*         Relationship between ``Shot.notes`` and ``Note.shots``                                                                                                 False
**parent**               *m2o*                                                                                                                                                                True
**parent_id**            *Integer*                                                                                                                                                            True
**path_root**            *Unicode*                                                                                                                                                            True
**play_in**              *Integer*                                                                                                                                                            True
**play_out**             *Integer*                                                                                                                                                            True
**playlistentries**      *o2m*                                                                                                                                                                False
**playlists**            *m2m*         Relationship between ``Shot.playlists`` and ``Playlist.shots``                                                                                         False
**project**              *m2o*                                                                                                                                                                True
**project_files**        *m2m*         Relationship between ``Shot.project_files`` and ``ProjectFile.shots``                                                                                  False
**project_id**           *Integer*                                                                                                                                                            True
**projectname**          *Unicode*                                                                                                                                                            True
**publish_events**       *m2m*         Relationship between ``Shot.publish_events`` and ``PublishEvent.shots``                                                                                False
**retired**              *Boolean*     If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**rotate**               *Integer*                                                                                                                                                            True
**scene**                *m2o*         One to many: ``Scene.shots`` / ``Shot.scene`` (relationship)                                                                                           True
**scene_id**             *Integer*     One to many: ``Scene.shots`` / ``Shot.scene`` (foreign key)                                                                                            True
**scenename**            *String*                                                                                                                                                             True
**sched_anim**           *String*                                                                                                                                                             True
**sched_date**           *DateTime*                                                                                                                                                           True
**sched_dop**            *String*                                                                                                                                                             True
**sched_light_time**     *Float*                                                                                                                                                              True
**sched_setup_time**     *Float*                                                                                                                                                              True
**sched_unit**           *Integer*                                                                                                                                                            True
**screenplay**           *Unicode*                                                                                                                                                            True
**sec_per_day**          *Float*                                                                                                                                                              True
**seqname**              *String*                                                                                                                                                             True
**sequence**             *m2o*         One to many: ``Sequence.shots`` / ``Shot.sequence`` (relationship)                                                                                     True
**sequence_id**          *Integer*     One to many: ``Sequence.shots`` / ``Shot.sequence`` (foreign key)                                                                                      True
**shoot_finished**       *DateTime*                                                                                                                                                           True
**shoot_started**        *DateTime*                                                                                                                                                           True
**shoot_week**           *Integer*                                                                                                                                                            True
**shortname**            *String*                                                                                                                                                             True
**shotgroup**            *m2o*         One to many: ``Shotgroup.shots`` / ``Shot.shotgroup`` (relationship)                                                                                   True
**shotgroup_id**         *Integer*     One to many: ``Shotgroup.shots`` / ``Shot.shotgroup`` (foreign key)                                                                                    True
**sm_anim**              *Unicode*                                                                                                                                                            True
**sm_camera**            *Unicode*                                                                                                                                                            True
**sm_custom_light**      *Unicode*                                                                                                                                                            True
**sm_mattepaint**        *Unicode*                                                                                                                                                            True
**sm_moco**              *Unicode*                                                                                                                                                            True
**sm_notes**             *Unicode*                                                                                                                                                            True
**sm_passes**            *Unicode*                                                                                                                                                            True
**sm_prop_anim**         *Unicode*                                                                                                                                                            True
**sm_puppet_count**      *Integer*                                                                                                                                                            True
**sm_rig**               *Unicode*                                                                                                                                                            True
**sm_set**               *Unicode*                                                                                                                                                            True
**sm_shoot_comment**     *Unicode*                                                                                                                                                            True
**sm_vfx**               *Unicode*                                                                                                                                                            True
**status**               *String*                                                                                                                                                             True
**tagstr**               *Unicode*                                                                                                                                                            True
**takes**                *m2m*         Relationship between ``Shot.takes`` and ``Take.shots``                                                                                                 False
**tasks**                *o2m*                                                                                                                                                                False
**time_of_day**          *String*                                                                                                                                                             True
**title**                *String*                                                                                                                                                             True
**updated_at**           *DateTime*                                                                                                                                                           True
**updated_by**           *one_sided*                                                                                                                                                          True
**updated_by_id**        *Integer*                                                                                                                                                            True
**updated_by_str**       *String*                                                                                                                                                             True
**versions**             *o2m*                                                                                                                                                                False
**vfx_5k**               *Boolean*                                                                                                                                                            True
**vfx_backdrop**         *Boolean*                                                                                                                                                            True
**vfx_cg**               *Boolean*                                                                                                                                                            True
**vfx_chromakey**        *Boolean*                                                                                                                                                            True
**vfx_comp**             *Boolean*                                                                                                                                                            True
**vfx_deflicker**        *Boolean*                                                                                                                                                            True
**vfx_mattepainting**    *Boolean*                                                                                                                                                            True
**vfx_prep**             *Boolean*                                                                                                                                                            True
**vfx_rigremoval**       *Boolean*                                                                                                                                                            True
**vfx_roto**             *Boolean*                                                                                                                                                            True
**vfx_setextension**     *Boolean*                                                                                                                                                            True
**vfx_tracking**         *Boolean*                                                                                                                                                            True
**xsheet_audio_offset**  *Integer*                                                                                                                                                            True
**xsheet_created**       *Date*                                                                                                                                                               True
=======================  ============  =====================================================================================================================================================  ==========


Shotgroup
====================================================================================================================================================================================


==================  ===========  =====================================================================================================================================================  ==========
name                type         info                                                                                                                                                   nullable
==================  ===========  =====================================================================================================================================================  ==========
**code**            *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**count**           *Integer*                                                                                                                                                           True
**created_at**      *DateTime*                                                                                                                                                          True
**created_by**      *one_sided*                                                                                                                                                         True
**created_by_id**   *Integer*                                                                                                                                                           True
**created_by_str**  *String*                                                                                                                                                            True
**id**              *Integer*    The record's primary key                                                                                                                               False
**name**            *String*                                                                                                                                                            True
**project**         *m2o*                                                                                                                                                               True
**project_id**      *Integer*                                                                                                                                                           True
**projectname**     *Unicode*                                                                                                                                                           True
**retired**         *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shotnames**       *String*                                                                                                                                                            True
**shots**           *o2m*                                                                                                                                                               False
**updated_at**      *DateTime*                                                                                                                                                          True
**updated_by**      *one_sided*                                                                                                                                                         True
**updated_by_id**   *Integer*                                                                                                                                                           True
**updated_by_str**  *String*                                                                                                                                                            True
==================  ===========  =====================================================================================================================================================  ==========


Take
====================================================================================================================================================================================


====================  ===========  ============================================================================================  ==========
name                  type         info                                                                                          nullable
====================  ===========  ============================================================================================  ==========
**_overrides**        *String*                                                                                                   True
**_thumbnail**        *VARCHAR*                                                                                                  True
**_thumbnail2**       *VARCHAR*                                                                                                  True
**animator**          *Unicode*                                                                                                  True
**aperture**          *String*                                                                                                   True
**aspect**            *Float*                                                                                                    True
**audio**             *String*                                                                                                   True
**audio_file**        *o2o*                                                                                                      False
**audio_offset**      *Integer*                                                                                                  True
**camera**            *String*                                                                                                   True
**camera_assistant**  *Unicode*                                                                                                  True
**camera_motion**     *String*                                                                                                   True
**code**              *String*                                                                                                   True
**comment**           *Unicode*                                                                                                  True
**created**           *Boolean*                                                                                                  True
**created_at**        *DateTime*                                                                                                 True
**created_by**        *one_sided*                                                                                                True
**created_by_id**     *Integer*                                                                                                  True
**created_by_str**    *String*                                                                                                   True
**cut_in**            *Integer*                                                                                                  True
**cut_in_tc**         *Integer*                                                                                                  True
**cut_out**           *Integer*                                                                                                  True
**cut_out_tc**        *Integer*                                                                                                  True
**description**       *Unicode*                                                                                                  True
**exposures**         *Integer*                                                                                                  True
**files**             *o2m*                                                                                                      False
**finished**          *DateTime*                                                                                                 True
**head**              *Integer*                                                                                                  True
**id**                *Integer*    The record's primary key                                                                      False
**image_quality**     *String*                                                                                                   True
**iso**               *String*                                                                                                   True
**layer**             *String*                                                                                                   True
**length_full**       *Integer*                                                                                                  True
**length_real**       *Integer*                                                                                                  True
**length_xsheet**     *Integer*                                                                                                  True
**lens**              *String*                                                                                                   True
**lighting_camera**   *Unicode*                                                                                                  True
**local_purged**      *Boolean*                                                                                                  True
**local_shoot**       *Boolean*                                                                                                  True
**machine**           *VARCHAR*                                                                                                  True
**main**              *Boolean*                                                                                                  True
**moved**             *Boolean*                                                                                                  True
**name**              *String*                                                                                                   True
**notes**             *m2m*        Relationship between ``Take.notes`` and ``Note.takes``                                        False
**oldest_frame**      *DateTime*   The oldest frame in the whole take folder, including frames removed by conform.               True
**path_base**         *String*                                                                                                   True
**project**           *m2o*                                                                                                      True
**project_id**        *Integer*                                                                                                  True
**projectname**       *Unicode*                                                                                                  True
**retired**           *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.  False
**rotate**            *Integer*                                                                                                  True
**seqname**           *String*                                                                                                   True
**sequence**          *m2o*                                                                                                      True
**sequence_id**       *Integer*                                                                                                  True
**shoot_day**         *Integer*                                                                                                  True
**shotname**          *String*                                                                                                   True
**shots**             *m2m*        Relationship between ``Take.shots`` and ``Shot.takes``                                        False
**shutter**           *String*                                                                                                   True
**started**           *DateTime*   The oldest frame in the main take X1 folder, not including deleted frames.                    True
**status**            *String*                                                                                                   True
**tagstr**            *Unicode*                                                                                                  True
**tail**              *Integer*                                                                                                  True
**takenum**           *Integer*                                                                                                  True
**updated_at**        *DateTime*                                                                                                 True
**updated_by**        *one_sided*                                                                                                True
**updated_by_id**     *Integer*                                                                                                  True
**updated_by_str**    *String*                                                                                                   True
**versions**          *o2m*                                                                                                      False
====================  ===========  ============================================================================================  ==========


Task
====================================================================================================================================================================================


=====================  ===========  ============================================================================================  ==========
name                   type         info                                                                                          nullable
=====================  ===========  ============================================================================================  ==========
**_metadata**          *VARCHAR*                                                                                                  True
**_note_count**        *Integer*                                                                                                  True
**_thumbnail**         *VARCHAR*                                                                                                  True
**_thumbnail2**        *VARCHAR*                                                                                                  True
**asset**              *m2o*                                                                                                      True
**asset_id**           *Integer*                                                                                                  True
**asset_type**         *String*                                                                                                   True
**bid2**               *Float*                                                                                                    True
**bid_adjust2**        *Float*                                                                                                    True
**bid_days**           *Float*                                                                                                    True
**code**               *Unicode*                                                                                                  True
**created_at**         *DateTime*                                                                                                 True
**created_by**         *one_sided*                                                                                                True
**created_by_id**      *Integer*                                                                                                  True
**created_by_str**     *String*                                                                                                   True
**custom_task**        *Boolean*                                                                                                  True
**days_adjust**        *Float*                                                                                                    True
**due_date**           *DateTime*                                                                                                 True
**duration**           *Float*                                                                                                    True
**duration_str**       *String*                                                                                                   True
**id**                 *Integer*    The record's primary key                                                                      False
**link_type**          *String*                                                                                                   True
**master_task**        *Boolean*                                                                                                  True
**notes**              *m2m*        Relationship between ``Task.notes`` and ``Note.tasks``                                        False
**priority**           *Integer*                                                                                                  True
**project**            *m2o*                                                                                                      True
**project_id**         *Integer*                                                                                                  True
**projectname**        *Unicode*                                                                                                  True
**remaining**          *Float*                                                                                                    True
**remaining2**         *Float*                                                                                                    True
**retired**            *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.  False
**scene**              *m2o*                                                                                                      True
**scene_id**           *Integer*                                                                                                  True
**sequence**           *m2o*                                                                                                      True
**sequence_id**        *Integer*                                                                                                  True
**shot**               *m2o*                                                                                                      True
**shot_id**            *Integer*                                                                                                  True
**start_date**         *DateTime*                                                                                                 True
**status**             *String*                                                                                                   True
**status_changed**     *DateTime*                                                                                                 True
**status_changed_by**  *String*                                                                                                   True
**step**               *String*                                                                                                   True
**updated_at**         *DateTime*                                                                                                 True
**updated_by**         *one_sided*                                                                                                True
**updated_by_id**      *Integer*                                                                                                  True
**updated_by_str**     *String*                                                                                                   True
**usernames**          *Unicode*                                                                                                  True
**users**              *m2m*        Relationship between ``Task.users`` and ``User.tasks``                                        False
**worked**             *Float*                                                                                                    True
**worked2**            *Float*                                                                                                    True
=====================  ===========  ============================================================================================  ==========


Thumbnail
====================================================================================================================================================================================


=======================  ============  =====================================================================================================================================================  ==========
name                     type          info                                                                                                                                                   nullable
=======================  ============  =====================================================================================================================================================  ==========
**asset**                *o2o*                                                                                                                                                                True
**asset_id**             *Integer*                                                                                                                                                            True
**code**                 *String*      String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**           *DateTime*                                                                                                                                                           True
**created_by**           *one_sided*                                                                                                                                                          True
**created_by_id**        *Integer*                                                                                                                                                            True
**created_by_str**       *String*                                                                                                                                                             True
**data**                 *PickleType*                                                                                                                                                         True
**entity_type**          *String*                                                                                                                                                             True
**ext**                  *String*                                                                                                                                                             True
**f_created_at**         *DateTime*                                                                                                                                                           True
**f_error**              *String*                                                                                                                                                             True
**f_framenums**          *String*                                                                                                                                                             True
**f_frames**             *Integer*                                                                                                                                                            True
**f_gapsize**            *Integer*                                                                                                                                                            True
**f_path**               *String*                                                                                                                                                             True
**f_sizes**              *Integer*                                                                                                                                                            True
**gallery_id**           *Integer*                                                                                                                                                            True
**id**                   *Integer*     The record's primary key                                                                                                                               False
**moved**                *Boolean*                                                                                                                                                            True
**movie**                *String*                                                                                                                                                             True
**parent_project_id**    *Integer*                                                                                                                                                            True
**project_id**           *Integer*                                                                                                                                                            True
**retired**              *Boolean*     If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**sequence**             *o2o*                                                                                                                                                                True
**sequence_id**          *Integer*                                                                                                                                                            True
**shot**                 *o2o*                                                                                                                                                                True
**shot_id**              *Integer*                                                                                                                                                            True
**source**               *String*                                                                                                                                                             True
**source_in**            *Integer*                                                                                                                                                            True
**source_out**           *Integer*                                                                                                                                                            True
**t_created_at**         *DateTime*                                                                                                                                                           True
**t_date**               *DateTime*                                                                                                                                                           True
**t_fit**                *String*                                                                                                                                                             True
**t_frames**             *Integer*                                                                                                                                                            True
**t_origin**             *String*                                                                                                                                                             True
**t_path**               *String*                                                                                                                                                             True
**t_sizes**              *String*                                                                                                                                                             True
**t_source**             *String*                                                                                                                                                             True
**t_source_date**        *DateTime*                                                                                                                                                           True
**t_source_dimensions**  *String*                                                                                                                                                             True
**t_source_filesize**    *Float*                                                                                                                                                              True
**t_sourceframe**        *Integer*                                                                                                                                                            True
**updated_at**           *DateTime*                                                                                                                                                           True
**updated_by**           *one_sided*                                                                                                                                                          True
**updated_by_id**        *Integer*                                                                                                                                                            True
**updated_by_str**       *String*                                                                                                                                                             True
**user_id**              *Integer*                                                                                                                                                            True
**version**              *o2o*                                                                                                                                                                True
**version_id**           *Integer*                                                                                                                                                            True
=======================  ============  =====================================================================================================================================================  ==========


User
====================================================================================================================================================================================


===================  ===========  =====================================================================================================================================================  ==========
name                 type         info                                                                                                                                                   nullable
===================  ===========  =====================================================================================================================================================  ==========
**_read_notes**      *String*                                                                                                                                                            True
**_thumbnail**       *VARCHAR*                                                                                                                                                           True
**_thumbnail2**      *VARCHAR*                                                                                                                                                           True
**active**           *Boolean*                                                                                                                                                           True
**assign_tasks**     *Boolean*                                                                                                                                                           True
**code**             *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**       *DateTime*                                                                                                                                                          True
**created_by**       *one_sided*                                                                                                                                                         False
**created_by_id**    *Integer*                                                                                                                                                           True
**created_by_str**   *String*                                                                                                                                                            True
**dconfig**          *o2m*                                                                                                                                                               False
**email**            *String*                                                                                                                                                            True
**email_private**    *String*                                                                                                                                                            True
**employee_id**      *Integer*                                                                                                                                                           True
**firstname**        *String*                                                                                                                                                            True
**id**               *Integer*    The record's primary key                                                                                                                               False
**info**             *String*                                                                                                                                                            True
**lastname**         *Unicode*                                                                                                                                                           True
**location**         *String*                                                                                                                                                            True
**login**            *String*     Login name in Active Directory - or similar on Linux/Mac.                                                                                              True
**long_gone**        *Boolean*                                                                                                                                                           True
**ms_project_name**  *Unicode*                                                                                                                                                           True
**name**             *Unicode*                                                                                                                                                           True
**name_os**          *Unicode*    User name in Active Directory - or similar on Linux/Mac.                                                                                               True
**phone**            *String*                                                                                                                                                            True
**projects**         *m2m*        Relationship between ``User.projects`` and ``Project.users``                                                                                           False
**retired**          *Boolean*                                                                                                                                                           True
**shortname**        *Unicode*                                                                                                                                                           True
**shotgun_status**   *String*                                                                                                                                                            True
**tasks**            *m2m*        Relationship between ``User.tasks`` and ``Task.users``                                                                                                 False
**updated_at**       *DateTime*                                                                                                                                                          True
**updated_by**       *one_sided*                                                                                                                                                         False
**updated_by_id**    *Integer*                                                                                                                                                           True
**updated_by_str**   *String*                                                                                                                                                            True
===================  ===========  =====================================================================================================================================================  ==========


Version
====================================================================================================================================================================================


=======================  ===========  =====================================================================================================================================================  ==========
name                     type         info                                                                                                                                                   nullable
=======================  ===========  =====================================================================================================================================================  ==========
**_errors**              *VARCHAR*                                                                                                                                                           True
**_filetypes**           *String*                                                                                                                                                            True
**_id_passes**           *VARCHAR*                                                                                                                                                           True
**_metadata**            *VARCHAR*                                                                                                                                                           True
**_render_passes**       *VARCHAR*                                                                                                                                                           True
**_thumbnail**           *VARCHAR*                                                                                                                                                           True
**_thumbnail2**          *VARCHAR*                                                                                                                                                           True
**_thumbnail_data**      *o2o*                                                                                                                                                               False
**age_difference**       *Integer*                                                                                                                                                           True
**audio**                *String*                                                                                                                                                            True
**audio_offset**         *Integer*                                                                                                                                                           True
**code**                 *String*     String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**comment**              *VARCHAR*                                                                                                                                                           True
**created_at**           *DateTime*                                                                                                                                                          True
**created_by**           *one_sided*                                                                                                                                                         True
**created_by_id**        *Integer*                                                                                                                                                           True
**created_by_str**       *String*                                                                                                                                                            True
**current**              *Boolean*                                                                                                                                                           True
**days**                 *Integer*                                                                                                                                                           True
**equal_length**         *Boolean*                                                                                                                                                           True
**id**                   *Integer*    The record's primary key                                                                                                                               False
**layer**                *String*                                                                                                                                                            True
**length**               *Integer*                                                                                                                                                           True
**master**               *Boolean*                                                                                                                                                           True
**media**                *o2m*                                                                                                                                                               False
**missing_frameranges**  *String*                                                                                                                                                            True
**movie**                *o2o*                                                                                                                                                               False
**movie_path**           *VARCHAR*                                                                                                                                                           True
**name**                 *VARCHAR*                                                                                                                                                           True
**newest**               *DateTime*                                                                                                                                                          True
**notes**                *m2m*        Relationship between ``Version.notes`` and ``Note.versions``                                                                                           False
**oldest**               *DateTime*                                                                                                                                                          True
**overshoot**            *Boolean*                                                                                                                                                           True
**path_base**            *VARCHAR*                                                                                                                                                           True
**path_root**            *VARCHAR*                                                                                                                                                           True
**playlistentries**      *o2m*                                                                                                                                                               False
**project**              *m2o*                                                                                                                                                               True
**project_id**           *Integer*                                                                                                                                                           True
**projectname**          *Unicode*                                                                                                                                                           True
**retired**              *Boolean*    If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**rotate**               *Integer*                                                                                                                                                           True
**seqname**              *VARCHAR*                                                                                                                                                           True
**sequence**             *m2o*                                                                                                                                                               True
**sequence_id**          *Integer*                                                                                                                                                           True
**shot**                 *m2o*                                                                                                                                                               True
**shot_id**              *Integer*                                                                                                                                                           True
**shotname**             *VARCHAR*                                                                                                                                                           True
**size**                 *Integer*                                                                                                                                                           True
**source_in**            *Integer*                                                                                                                                                           True
**source_out**           *Integer*                                                                                                                                                           True
**status**               *String*                                                                                                                                                            True
**step**                 *String*                                                                                                                                                            True
**tagstr**               *Unicode*                                                                                                                                                           True
**take**                 *m2o*                                                                                                                                                               True
**take_id**              *Integer*                                                                                                                                                           True
**updated_at**           *DateTime*                                                                                                                                                          True
**updated_by**           *one_sided*                                                                                                                                                         True
**updated_by_id**        *Integer*                                                                                                                                                           True
**updated_by_str**       *String*                                                                                                                                                            True
=======================  ===========  =====================================================================================================================================================  ==========