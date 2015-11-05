Database Model Classes
------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------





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



==================  ==============  =====================================================================================================================================================  ==========
name                type            info                                                                                                                                                   nullable
==================  ==============  =====================================================================================================================================================  ==========
**_path_meta**      *VARCHAR*       Decrepating                                                                                                                                            True
**_thumbnail**      *VARCHAR*                                                                                                                                                              True
**animatable**      *String*                                                                                                                                                               True
**code**            *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                             True
**created_by**      *one_to_many*   ['Asset', 'created_by_id'] > ['User', 'id']                                                                                                            True
**created_by_id**   *Integer*                                                                                                                                                              True
**created_by_str**  *String*                                                                                                                                                               True
**description**     *Unicode*                                                                                                                                                              True
**elements**        *many_to_many*  Relationship between ``Asset.elements`` and ``Element.assets``                                                                                         False
**files**           *one_to_many*   Relationship between and Asset.files and Assetfile.asset                                                                                               False
**id**              *Integer*       The record's primary key                                                                                                                               False
**notes**           *many_to_many*  Relationship between ``Asset.notes`` and ``Note.assets``                                                                                               False
**path_ref**        *Unicode*       The path to the main Maya scene that is referenced into animation scenes                                                                               True
**path_root**       *Unicode*       The path to the main asset folder                                                                                                                      True
**project**         *one_to_many*   ['Asset', 'project_id'] > ['Project', 'id']                                                                                                            True
**project_id**      *Integer*                                                                                                                                                              True
**projectname**     *Unicode*       Same as project.code                                                                                                                                   True
**retired**         *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scenes**          *many_to_many*  Relationship between ``Asset.scenes`` and ``Scene.assets``                                                                                             False
**sequences**       *many_to_many*  Relationship between ``Asset.sequences`` and ``Sequence.assets``                                                                                       False
**shortname**       *String*                                                                                                                                                               True
**shots**           *many_to_many*  Relationship between ``Asset.shots`` and ``Shot.assets``                                                                                               False
**status**          *String*        Takes a standard list of ``status``es (in Progress, To Approval, etc). Not in use in gui                                                               True
**subtype**         *Unicode*       This will  probably be deprecated in favour of using *tags*.                                                                                           True
**tags**            *many_to_many*  Relationship between ``Asset.tags`` and ``Tag.assets``                                                                                                 False
**tagstr**          *Unicode*                                                                                                                                                              True
**tasks**           *one_to_many*   ['Asset', 'id'] > ['Task', 'asset_id']                                                                                                                 False
**technique**       *String*        3d, 3d rig, stop motion, etc                                                                                                                           True
**track_shots**     *Boolean*                                                                                                                                                              True
**type**            *Unicode*       Distinguish between diferent asset categories, such as *char, prop, set, vehicle* and *setdress*                                                       True
**updated_at**      *DateTime*                                                                                                                                                             True
**updated_by**      *one_to_many*   ['Asset', 'updated_by_id'] > ['User', 'id']                                                                                                            True
**updated_by_id**   *Integer*                                                                                                                                                              True
**updated_by_str**  *String*                                                                                                                                                               True
**url**             *String*        Link to web page.                                                                                                                                      True
==================  ==============  =====================================================================================================================================================  ==========


Assetfile
====================================================================================================================================================================================


===========================  ==============  =====================================================================================================================================================  ==========
name                         type            info                                                                                                                                                   nullable
===========================  ==============  =====================================================================================================================================================  ==========
**_thumbnail**               *VARCHAR*                                                                                                                                                              True
**asset**                    *one_to_many*   Relationship between and Asset.files and Assetfile.asset                                                                                               True
**asset_id**                 *Integer*                                                                                                                                                              True
**code**                     *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**comment**                  *VARCHAR*                                                                                                                                                              True
**created_at**               *DateTime*                                                                                                                                                             True
**created_by**               *one_to_many*   ['Assetfile', 'created_by_id'] > ['User', 'id']                                                                                                        True
**created_by_id**            *Integer*                                                                                                                                                              True
**created_by_str**           *String*                                                                                                                                                               True
**data**                     *PickleType*                                                                                                                                                           True
**file_created**             *DateTime*                                                                                                                                                             True
**file_modified**            *DateTime*                                                                                                                                                             True
**file_size**                *Integer*                                                                                                                                                              True
**file_size_pretty**         *Unicode*                                                                                                                                                              True
**format**                   *Unicode*                                                                                                                                                              True
**frame**                    *Integer*                                                                                                                                                              True
**id**                       *Integer*       The record's primary key                                                                                                                               False
**link_code**                *Unicode*                                                                                                                                                              True
**link_type**                *Unicode*                                                                                                                                                              True
**name**                     *Unicode*                                                                                                                                                              True
**path**                     *Unicode*                                                                                                                                                              True
**path_origin**              *Unicode*                                                                                                                                                              True
**project**                  *one_to_many*   ['Assetfile', 'project_id'] > ['Project', 'id']                                                                                                        True
**project_id**               *Integer*                                                                                                                                                              True
**projectname**              *Unicode*                                                                                                                                                              True
**retired**                  *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**sequence**                 *one_to_many*   ['Assetfile', 'sequence_id'] > ['Sequence', 'id']                                                                                                      True
**sequence_id**              *Integer*                                                                                                                                                              True
**shot**                     *one_to_many*   ['Assetfile', 'shot_id'] > ['Shot', 'id']                                                                                                              True
**shot_id**                  *Integer*                                                                                                                                                              True
**show_in_project_gallery**  *Boolean*                                                                                                                                                              True
**status**                   *Unicode*                                                                                                                                                              True
**step**                     *Unicode*                                                                                                                                                              True
**tags**                     *many_to_many*  Relationship between ``Assetfile.tags`` and ``Tag.assetfiles``                                                                                         False
**type**                     *Unicode*                                                                                                                                                              True
**updated_at**               *DateTime*                                                                                                                                                             True
**updated_by**               *one_to_many*   ['Assetfile', 'updated_by_id'] > ['User', 'id']                                                                                                        True
**updated_by_id**            *Integer*                                                                                                                                                              True
**updated_by_str**           *String*                                                                                                                                                               True
**version**                  *Unicode*                                                                                                                                                              True
===========================  ==============  =====================================================================================================================================================  ==========


Audiofile
====================================================================================================================================================================================



Represents an audio file connected to a shot


=======================  =============  =====================================================================================================================================================  ==========
name                     type           info                                                                                                                                                   nullable
=======================  =============  =====================================================================================================================================================  ==========
**code**                 *String*       String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**           *DateTime*                                                                                                                                                            True
**created_by**           *one_to_many*  ['Audiofile', 'created_by_id'] > ['User', 'id']                                                                                                        True
**created_by_id**        *Integer*                                                                                                                                                             True
**created_by_str**       *String*                                                                                                                                                              True
**data**                 *PickleType*                                                                                                                                                          True
**file_created**         *DateTime*                                                                                                                                                            True
**fps**                  *Integer*                                                                                                                                                             True
**head**                 *Integer*                                                                                                                                                             True
**id**                   *Integer*      The record's primary key                                                                                                                               False
**length**               *Integer*                                                                                                                                                             True
**offset_microseconds**  *Integer*                                                                                                                                                             True
**offset_seconds**       *Float*                                                                                                                                                               True
**path_base**            *String*                                                                                                                                                              True
**path_root**            *String*                                                                                                                                                              True
**retired**              *Boolean*      If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shot**                 *one_to_many*  ['Audiofile', 'shot_id'] > ['Shot', 'id']                                                                                                              True
**shot_id**              *Integer*                                                                                                                                                             True
**sourcefile**           *String*                                                                                                                                                              True
**tail**                 *Integer*                                                                                                                                                             True
**take**                 *one_to_many*  ['Audiofile', 'take_id'] > ['Take', 'id']                                                                                                              True
**take_id**              *Integer*                                                                                                                                                             True
**updated_at**           *DateTime*                                                                                                                                                            True
**updated_by**           *one_to_many*  ['Audiofile', 'updated_by_id'] > ['User', 'id']                                                                                                        True
**updated_by_id**        *Integer*                                                                                                                                                             True
**updated_by_str**       *String*                                                                                                                                                              True
=======================  =============  =====================================================================================================================================================  ==========


Config
====================================================================================================================================================================================


==================  =============  ============================================  ==========
name                type           info                                          nullable
==================  =============  ============================================  ==========
**category**        *String*                                                     True
**code**            *String*                                                     True
**created_at**      *DateTime*                                                   True
**created_by**      *one_to_many*  ['config', 'created_by_id'] > ['User', 'id']  True
**created_by_id**   *Integer*                                                    True
**created_by_str**  *String*                                                     True
**description**     *Unicode*                                                    True
**entity_id**       *Integer*                                                    True
**id**              *Integer*      The record's primary key                      False
**key**             *String*                                                     True
**projectname**     *String*                                                     True
**retired**         *Boolean*                                                    True
**updated_at**      *DateTime*                                                   True
**updated_by**      *one_to_many*  ['config', 'updated_by_id'] > ['User', 'id']  True
**updated_by_id**   *Integer*                                                    True
**updated_by_str**  *String*                                                     True
**value**           *Unicode*                                                    True
==================  =============  ============================================  ==========


Element
====================================================================================================================================================================================


==================  ==============  =====================================================================================================================================================  ==========
name                type            info                                                                                                                                                   nullable
==================  ==============  =====================================================================================================================================================  ==========
**assets**          *many_to_many*  Relationship between ``Element.assets`` and ``Asset.elements``                                                                                         False
**code**            *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                             True
**created_by**      *one_to_many*   ['Element', 'created_by_id'] > ['User', 'id']                                                                                                          True
**created_by_id**   *Integer*                                                                                                                                                              True
**created_by_str**  *String*                                                                                                                                                               True
**description**     *Unicode*                                                                                                                                                              True
**filename**        *Unicode*                                                                                                                                                              True
**id**              *Integer*       The record's primary key                                                                                                                               False
**notes**           *many_to_many*  Relationship between ``Element.notes`` and ``Note.elements``                                                                                           False
**project**         *one_to_many*   ['Element', 'project_id'] > ['Project', 'id']                                                                                                          True
**project_id**      *Integer*                                                                                                                                                              True
**projectname**     *Unicode*                                                                                                                                                              True
**retired**         *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scenes**          *many_to_many*  Relationship between ``Element.scenes`` and ``Scene.elements``                                                                                         False
**sequences**       *many_to_many*  Relationship between ``Element.sequences`` and ``Sequence.elements``                                                                                   False
**shots**           *many_to_many*  Relationship between ``Element.shots`` and ``Shot.elements``                                                                                           False
**status**          *String*                                                                                                                                                               True
**tag_str**         *Unicode*                                                                                                                                                              True
**type**            *Unicode*                                                                                                                                                              True
**updated_at**      *DateTime*                                                                                                                                                             True
**updated_by**      *one_to_many*   ['Element', 'updated_by_id'] > ['User', 'id']                                                                                                          True
**updated_by_id**   *Integer*                                                                                                                                                              True
**updated_by_str**  *String*                                                                                                                                                               True
==================  ==============  =====================================================================================================================================================  ==========


Media
====================================================================================================================================================================================


=======================  =============  =====================================================================================================================================================  ==========
name                     type           info                                                                                                                                                   nullable
=======================  =============  =====================================================================================================================================================  ==========
**_errors**              *Unicode*                                                                                                                                                             True
**age_difference**       *Integer*                                                                                                                                                             True
**code**                 *String*       String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**           *DateTime*                                                                                                                                                            True
**created_by**           *one_to_many*  ['Media', 'created_by_id'] > ['User', 'id']                                                                                                            True
**created_by_id**        *Integer*                                                                                                                                                             True
**created_by_str**       *String*                                                                                                                                                              True
**end**                  *Integer*                                                                                                                                                             True
**id**                   *Integer*      The record's primary key                                                                                                                               False
**length**               *Integer*                                                                                                                                                             True
**missing_frameranges**  *String*                                                                                                                                                              True
**newest**               *DateTime*                                                                                                                                                            True
**oldest**               *DateTime*                                                                                                                                                            True
**padding**              *Integer*                                                                                                                                                             True
**path_base**            *String*                                                                                                                                                              True
**path_full**            *String*                                                                                                                                                              True
**path_root**            *String*                                                                                                                                                              True
**project**              *one_to_many*  ['Media', 'project_id'] > ['Project', 'id']                                                                                                            True
**project_id**           *Integer*                                                                                                                                                             True
**projectname**          *Unicode*                                                                                                                                                             True
**retired**              *Boolean*      If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shot**                 *one_to_many*  ['Media', 'shot_id'] > ['Shot', 'id']                                                                                                                  True
**shot_id**              *Integer*                                                                                                                                                             True
**size**                 *Integer*                                                                                                                                                             True
**start**                *Integer*                                                                                                                                                             True
**status**               *String*                                                                                                                                                              True
**type**                 *String*                                                                                                                                                              False
**updated_at**           *DateTime*                                                                                                                                                            True
**updated_by**           *one_to_many*  ['Media', 'updated_by_id'] > ['User', 'id']                                                                                                            True
**updated_by_id**        *Integer*                                                                                                                                                             True
**updated_by_str**       *String*                                                                                                                                                              True
**version**              *one_to_many*  ['Media', 'version_id'] > ['Version', 'id']                                                                                                            True
**version_id**           *Integer*                                                                                                                                                             True
**workdays**             *Integer*                                                                                                                                                             True
=======================  =============  =====================================================================================================================================================  ==========


Movie
====================================================================================================================================================================================


==================  =============  =====================================================================================================================================================  ==========
name                type           info                                                                                                                                                   nullable
==================  =============  =====================================================================================================================================================  ==========
**_info**           *Unicode*                                                                                                                                                             True
**_thumbnail**      *VARCHAR*                                                                                                                                                             True
**age**             *Integer*                                                                                                                                                             True
**code**            *String*       String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                            True
**created_by**      *one_to_many*  ['Movie', 'created_by_id'] > ['User', 'id']                                                                                                            True
**created_by_id**   *Integer*                                                                                                                                                             True
**created_by_str**  *String*                                                                                                                                                              True
**file_date**       *DateTime*                                                                                                                                                            True
**file_exists**     *Boolean*                                                                                                                                                             True
**height**          *Integer*                                                                                                                                                             True
**id**              *Integer*      The record's primary key                                                                                                                               False
**info_date**       *DateTime*                                                                                                                                                            True
**khz**             *String*                                                                                                                                                              True
**link_type**       *String*                                                                                                                                                              True
**path_base**       *String*                                                                                                                                                              True
**path_root**       *String*                                                                                                                                                              True
**project**         *one_to_many*  ['Movie', 'project_id'] > ['Project', 'id']                                                                                                            True
**project_id**      *Integer*                                                                                                                                                             True
**projectname**     *Unicode*                                                                                                                                                             True
**ratio**           *String*                                                                                                                                                              True
**retired**         *Boolean*      If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**seqname**         *Unicode*                                                                                                                                                             True
**sequence**        *one_to_many*  ['Movie', 'sequence_id'] > ['Sequence', 'id']                                                                                                          True
**sequence_id**     *Integer*                                                                                                                                                             True
**shot**            *one_to_many*  ['Movie', 'shot_id'] > ['Shot', 'id']                                                                                                                  True
**shot_id**         *Integer*                                                                                                                                                             True
**shotname**        *Unicode*                                                                                                                                                             True
**size_bytes**      *BigInteger*                                                                                                                                                          True
**status**          *String*                                                                                                                                                              True
**step**            *String*                                                                                                                                                              True
**updated_at**      *DateTime*                                                                                                                                                            True
**updated_by**      *one_to_many*  ['Movie', 'updated_by_id'] > ['User', 'id']                                                                                                            True
**updated_by_id**   *Integer*                                                                                                                                                             True
**updated_by_str**  *String*                                                                                                                                                              True
**version**         *one_to_many*  ['Movie', 'version_id'] > ['Version', 'id']                                                                                                            True
**version_id**      *Integer*                                                                                                                                                             True
**width**           *Integer*                                                                                                                                                             True
==================  =============  =====================================================================================================================================================  ==========


Note
====================================================================================================================================================================================


======================  ==============  =====================================================================================================================================================  ==========
name                    type            info                                                                                                                                                   nullable
======================  ==============  =====================================================================================================================================================  ==========
**_thumbnail**          *VARCHAR*                                                                                                                                                              True
**assets**              *many_to_many*  Relationship between ``Note.assets`` and ``Asset.notes``                                                                                               False
**attachment**          *Text*                                                                                                                                                                 True
**author**              *String*                                                                                                                                                               True
**closed**              *Boolean*                                                                                                                                                              True
**code**                *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**content**             *String*                                                                                                                                                               True
**created_at**          *DateTime*                                                                                                                                                             True
**created_by**          *one_to_many*   ['Note', 'created_by_id'] > ['User', 'id']                                                                                                             True
**created_by_id**       *Integer*                                                                                                                                                              True
**created_by_str**      *String*                                                                                                                                                               True
**elements**            *many_to_many*  Relationship between ``Note.elements`` and ``Element.notes``                                                                                           False
**id**                  *Integer*       The record's primary key                                                                                                                               False
**link_code**           *String*                                                                                                                                                               True
**linked_entity_type**  *String*                                                                                                                                                               True
**playlists**           *many_to_many*  Relationship between ``Note.playlists`` and ``Playlist.notes``                                                                                         False
**project**             *one_to_many*   ['Note', 'project_id'] > ['Project', 'id']                                                                                                             True
**project_id**          *Integer*                                                                                                                                                              True
**projectname**         *Unicode*                                                                                                                                                              True
**replies**             *one_to_many*   ['Note', 'id'] > ['Reply', 'note_id']                                                                                                                  False
**retired**             *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scenes**              *many_to_many*  Relationship between ``Note.scenes`` and ``Scene.notes``                                                                                               False
**sequences**           *many_to_many*  Relationship between ``Note.sequences`` and ``Sequence.notes``                                                                                         False
**shots**               *many_to_many*  Relationship between ``Note.shots`` and ``Shot.notes``                                                                                                 False
**status**              *String*                                                                                                                                                               True
**step**                *String*                                                                                                                                                               True
**subject**             *String*                                                                                                                                                               True
**tasks**               *many_to_many*  Relationship between ``Note.tasks`` and ``Task.notes``                                                                                                 False
**type**                *String*                                                                                                                                                               True
**updated_at**          *DateTime*                                                                                                                                                             True
**updated_by**          *one_to_many*   ['Note', 'updated_by_id'] > ['User', 'id']                                                                                                             True
**updated_by_id**       *Integer*                                                                                                                                                              True
**updated_by_str**      *String*                                                                                                                                                               True
**versions**            *many_to_many*  Relationship between ``Note.versions`` and ``Version.notes``                                                                                           False
======================  ==============  =====================================================================================================================================================  ==========


Playlist
====================================================================================================================================================================================


===================  ==============  =====================================================================================================================================================  ==========
name                 type            info                                                                                                                                                   nullable
===================  ==============  =====================================================================================================================================================  ==========
**_thumbnail**       *VARCHAR*                                                                                                                                                              True
**code**             *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**count**            *Integer*                                                                                                                                                              True
**created_at**       *DateTime*                                                                                                                                                             True
**created_by**       *one_to_many*   ['Playlist', 'created_by_id'] > ['User', 'id']                                                                                                         True
**created_by_id**    *Integer*                                                                                                                                                              True
**created_by_str**   *String*                                                                                                                                                               True
**description**      *VARCHAR*                                                                                                                                                              True
**edl**              *VARCHAR*                                                                                                                                                              True
**id**               *Integer*       The record's primary key                                                                                                                               False
**length**           *Integer*                                                                                                                                                              True
**link_type**        *String*                                                                                                                                                               True
**name**             *String*                                                                                                                                                               True
**notes**            *many_to_many*  Relationship between ``Playlist.notes`` and ``Note.playlists``                                                                                         False
**playlistentries**  *one_to_many*   ['Playlist', 'id'] > ['Playlistentry', 'playlist_id']                                                                                                  False
**project**          *one_to_many*   ['Playlist', 'project_id'] > ['Project', 'id']                                                                                                         True
**project_id**       *Integer*                                                                                                                                                              True
**projectname**      *Unicode*                                                                                                                                                              True
**retired**          *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shots**            *many_to_many*  Relationship between ``Playlist.shots`` and ``Shot.playlists``                                                                                         False
**status**           *String*                                                                                                                                                               True
**type**             *String*                                                                                                                                                               True
**updated_at**       *DateTime*                                                                                                                                                             True
**updated_by**       *one_to_many*   ['Playlist', 'updated_by_id'] > ['User', 'id']                                                                                                         True
**updated_by_id**    *Integer*                                                                                                                                                              True
**updated_by_str**   *String*                                                                                                                                                               True
===================  ==============  =====================================================================================================================================================  ==========


Playlistentry
====================================================================================================================================================================================


==================  =============  =====================================================================================================================================================  ==========
name                type           info                                                                                                                                                   nullable
==================  =============  =====================================================================================================================================================  ==========
**audio**           *String*                                                                                                                                                              True
**audio_offset**    *Integer*                                                                                                                                                             0
**code**            *String*       String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                            True
**created_by**      *one_to_many*  ['Playlistentry', 'created_by_id'] > ['User', 'id']                                                                                                    True
**created_by_id**   *Integer*                                                                                                                                                             True
**created_by_str**  *String*                                                                                                                                                              True
**cut_in**          *Integer*                                                                                                                                                             True
**cut_order**       *Integer*                                                                                                                                                             True
**cut_out**         *Integer*                                                                                                                                                             True
**edit_in**         *Integer*                                                                                                                                                             True
**edit_out**        *Integer*                                                                                                                                                             True
**id**              *Integer*      The record's primary key                                                                                                                               False
**length**          *Integer*                                                                                                                                                             True
**link_code**       *String*                                                                                                                                                              True
**link_type**       *String*                                                                                                                                                              True
**playlist**        *one_to_many*  One to many: ``Playlist.playlistentries`` / ``Playlistentry.playlist`` (relationship)                                                                  True
**playlist_id**     *Integer*      One to many: ``Playlist.playlistentries`` / ``Playlistentry.playlist`` (foreign key)                                                                   True
**project**         *one_to_many*  ['Playlistentry', 'project_id'] > ['Project', 'id']                                                                                                    True
**project_id**      *Integer*                                                                                                                                                             True
**projectname**     *Unicode*                                                                                                                                                             True
**retired**         *Boolean*      If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shot**            *one_to_many*  One to many: ``Shot.playlistentries`` / ``Playlistentry.shot`` (relationship)                                                                          True
**shot_id**         *Integer*      One to many: ``Shot.playlistentries`` / ``Playlistentry.shot`` (foreign key)                                                                           True
**updated_at**      *DateTime*                                                                                                                                                            True
**updated_by**      *one_to_many*  ['Playlistentry', 'updated_by_id'] > ['User', 'id']                                                                                                    True
**updated_by_id**   *Integer*                                                                                                                                                             True
**updated_by_str**  *String*                                                                                                                                                              True
**version**         *one_to_many*  One to many: ``Version.playlistentries`` / ``Playlistentry.version`` (relationship)                                                                    True
**version_id**      *Integer*      One to many: ``Version.playlistentries`` / ``Playlistentry.version`` (foreign key)                                                                     True
==================  =============  =====================================================================================================================================================  ==========


Project
====================================================================================================================================================================================




	The Project entity is the center of the pipeline. Almost all entities except
	``User`` are children of projects.
	


============================  ==============  =====================================================================================================================================================  ==========
name                          type            info                                                                                                                                                   nullable
============================  ==============  =====================================================================================================================================================  ==========
**_thumbnail**                *VARCHAR*       silly monkey fucker                                                                                                                                    True
**_thumbnail_source_exists**  *Boolean*                                                                                                                                                              True
**agency**                    *Unicode*                                                                                                                                                              True
**assetfiles**                *one_to_many*   ['Project', 'id'] > ['Assetfile', 'project_id']                                                                                                        False
**assets**                    *one_to_many*   ['Project', 'id'] > ['Asset', 'project_id']                                                                                                            False
**client**                    *Unicode*                                                                                                                                                              True
**code**                      *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**                *DateTime*                                                                                                                                                             True
**created_by**                *one_to_many*   ['Project', 'created_by_id'] > ['User', 'id']                                                                                                          True
**created_by_id**             *Integer*                                                                                                                                                              True
**created_by_str**            *String*                                                                                                                                                               True
**credits**                   *Unicode*                                                                                                                                                              True
**crew_art_director**         *Unicode*                                                                                                                                                              True
**crew_director**             *Unicode*                                                                                                                                                              True
**crew_producer**             *Unicode*                                                                                                                                                              True
**crew_production_manager**   *Unicode*                                                                                                                                                              True
**crew_supervisor**           *Unicode*                                                                                                                                                              True
**description**               *Unicode*                                                                                                                                                              True
**due**                       *Date*                                                                                                                                                                 True
**due_date**                  *Date*                                                                                                                                                                 True
**elements**                  *one_to_many*   ['Project', 'id'] > ['Element', 'project_id']                                                                                                          False
**file_count**                *Integer*                                                                                                                                                              True
**fps**                       *Integer*                                                                                                                                                              True
**id**                        *Integer*       The record's primary key                                                                                                                               False
**medias**                    *one_to_many*   ['Project', 'id'] > ['Media', 'project_id']                                                                                                            False
**movies**                    *one_to_many*   ['Project', 'id'] > ['Movie', 'project_id']                                                                                                            False
**name**                      *Unicode*                                                                                                                                                              True
**notes**                     *one_to_many*   ['Project', 'id'] > ['Note', 'project_id']                                                                                                             False
**online_verified**           *Boolean*                                                                                                                                                              True
**path_archive**              *Unicode*                                                                                                                                                              True
**path_movie**                *Unicode*                                                                                                                                                              True
**path_movie_exists**         *Boolean*                                                                                                                                                              True
**path_offline**              *Unicode*                                                                                                                                                              True
**path_offline_exists**       *Boolean*                                                                                                                                                              True
**path_online**               *Unicode*                                                                                                                                                              True
**path_online_exists**        *Boolean*                                                                                                                                                              True
**path_root**                 *Unicode*                                                                                                                                                              True
**path_root_exists**          *Boolean*                                                                                                                                                              True
**path_tape**                 *Unicode*                                                                                                                                                              True
**path_thumbnail**            *String*                                                                                                                                                               True
**path_thumbnail_source**     *Unicode*                                                                                                                                                              True
**pitch**                     *Boolean*                                                                                                                                                              True
**playlistentries**           *one_to_many*   ['Project', 'id'] > ['Playlistentry', 'project_id']                                                                                                    False
**playlists**                 *one_to_many*   ['Project', 'id'] > ['Playlist', 'project_id']                                                                                                         False
**project_id**                *Integer*                                                                                                                                                              True
**project_type**              *String*                                                                                                                                                               True
**report**                    *String*                                                                                                                                                               True
**resolution**                *String*                                                                                                                                                               True
**retired**                   *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scenes**                    *one_to_many*   ['Project', 'id'] > ['Scene', 'project_id']                                                                                                            False
**sequences**                 *one_to_many*   ['Project', 'id'] > ['Sequence', 'project_id']                                                                                                         False
**shortname**                 *String*                                                                                                                                                               True
**shotgroups**                *one_to_many*   ['Project', 'id'] > ['Shotgroup', 'project_id']                                                                                                        False
**shots**                     *one_to_many*   ['Project', 'id'] > ['Shot', 'project_id']                                                                                                             False
**size**                      *Integer*                                                                                                                                                              True
**start_date**                *Date*                                                                                                                                                                 True
**status**                    *String*                                                                                                                                                               True
**tag_str**                   *Unicode*                                                                                                                                                              True
**tags**                      *many_to_many*  Relationship between ``Project.tags`` and ``Tag.projects``                                                                                             False
**takes**                     *one_to_many*   ['Project', 'id'] > ['Take', 'project_id']                                                                                                             False
**tape**                      *String*                                                                                                                                                               True
**tasks**                     *one_to_many*   ['Project', 'id'] > ['Task', 'project_id']                                                                                                             False
**technique**                 *String*                                                                                                                                                               True
**updated_at**                *DateTime*                                                                                                                                                             True
**updated_by**                *one_to_many*   ['Project', 'updated_by_id'] > ['User', 'id']                                                                                                          True
**updated_by_id**             *Integer*                                                                                                                                                              True
**updated_by_str**            *String*                                                                                                                                                               True
**users**                     *many_to_many*  Relationship between ``Project.users`` and ``User.projects``                                                                                           False
**versions**                  *one_to_many*   ['Project', 'id'] > ['Version', 'project_id']                                                                                                          False
**vimeo**                     *String*                                                                                                                                                               True
**year**                      *Integer*                                                                                                                                                              True
**youtube**                   *String*                                                                                                                                                               True
============================  ==============  =====================================================================================================================================================  ==========


Reply
====================================================================================================================================================================================


==================  =============  =====================================================================================================================================================  ==========
name                type           info                                                                                                                                                   nullable
==================  =============  =====================================================================================================================================================  ==========
**author**          *String*                                                                                                                                                              True
**code**            *String*       String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**content**         *String*                                                                                                                                                              True
**created_at**      *DateTime*                                                                                                                                                            True
**created_by**      *one_to_many*  ['Reply', 'created_by_id'] > ['User', 'id']                                                                                                            True
**created_by_id**   *Integer*                                                                                                                                                             True
**created_by_str**  *String*                                                                                                                                                              True
**id**              *Integer*      The record's primary key                                                                                                                               False
**note**            *one_to_many*  ['Reply', 'note_id'] > ['Note', 'id']                                                                                                                  True
**note_id**         *Integer*                                                                                                                                                             True
**retired**         *Boolean*      If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**status**          *String*                                                                                                                                                              True
**updated_at**      *DateTime*                                                                                                                                                            True
**updated_by**      *one_to_many*  ['Reply', 'updated_by_id'] > ['User', 'id']                                                                                                            True
**updated_by_id**   *Integer*                                                                                                                                                             True
**updated_by_str**  *String*                                                                                                                                                              True
**written_by**      *String*                                                                                                                                                              True
==================  =============  =====================================================================================================================================================  ==========


Scene
====================================================================================================================================================================================


==================  ==============  =====================================================================================================================================================  ==========
name                type            info                                                                                                                                                   nullable
==================  ==============  =====================================================================================================================================================  ==========
**assets**          *many_to_many*  Relationship between ``Scene.assets`` and ``Asset.scenes``                                                                                             False
**code**            *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                             True
**created_by**      *one_to_many*   ['Scene', 'created_by_id'] > ['User', 'id']                                                                                                            True
**created_by_id**   *Integer*                                                                                                                                                              True
**created_by_str**  *String*                                                                                                                                                               True
**description**     *Unicode*                                                                                                                                                              True
**elements**        *many_to_many*  Relationship between ``Scene.elements`` and ``Element.scenes``                                                                                         False
**id**              *Integer*       The record's primary key                                                                                                                               False
**notes**           *many_to_many*  Relationship between ``Scene.notes`` and ``Note.scenes``                                                                                               False
**path_base**       *String*                                                                                                                                                               True
**path_root**       *String*                                                                                                                                                               True
**project**         *one_to_many*   ['Scene', 'project_id'] > ['Project', 'id']                                                                                                            True
**project_id**      *Integer*                                                                                                                                                              True
**projectname**     *String*                                                                                                                                                               True
**retired**         *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**seqname**         *String*                                                                                                                                                               True
**sequence**        *one_to_many*   ['Scene', 'sequence_id'] > ['Sequence', 'id']                                                                                                          True
**sequence_id**     *Integer*                                                                                                                                                              True
**shots**           *one_to_many*   ['Scene', 'id'] > ['Shot', 'scene_id']                                                                                                                 False
**tags**            *many_to_many*  Relationship between ``Scene.tags`` and ``Tag.scenes``                                                                                                 False
**tasks**           *one_to_many*   ['Scene', 'id'] > ['Task', 'scene_id']                                                                                                                 False
**updated_at**      *DateTime*                                                                                                                                                             True
**updated_by**      *one_to_many*   ['Scene', 'updated_by_id'] > ['User', 'id']                                                                                                            True
**updated_by_id**   *Integer*                                                                                                                                                              True
**updated_by_str**  *String*                                                                                                                                                               True
==================  ==============  =====================================================================================================================================================  ==========


Sequence
====================================================================================================================================================================================



Sequences are made up of shots, and (optionally) scenes.

	The Sequence table has only a limited number of unique attributes, including
	``screenplay`` and ``title``.

	It also has a number of attributes that *can* be set on a sequence basis,
	but where it may be preferable to set them on each individdual shot. These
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
	


==================  ==============  =====================================================================================================================================================  ==========
name                type            info                                                                                                                                                   nullable
==================  ==============  =====================================================================================================================================================  ==========
**_thumbnail**      *VARCHAR*                                                                                                                                                              True
**assets**          *many_to_many*  Relationship between ``Sequence.assets`` and ``Asset.sequences``                                                                                       False
**audio**           *String*                                                                                                                                                               True
**char_names**      *String*                                                                                                                                                               True
**code**            *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                             True
**created_by**      *one_to_many*   ['Sequence', 'created_by_id'] > ['User', 'id']                                                                                                         True
**created_by_id**   *Integer*                                                                                                                                                              True
**created_by_str**  *String*                                                                                                                                                               True
**cut_duration**    *Integer*                                                                                                                                                              True
**description**     *Unicode*                                                                                                                                                              True
**elements**        *many_to_many*  Relationship between ``Sequence.elements`` and ``Element.sequences``                                                                                   False
**files**           *one_to_many*   ['Sequence', 'id'] > ['Assetfile', 'sequence_id']                                                                                                      False
**id**              *Integer*       The record's primary key                                                                                                                               False
**int_ext**         *String*                                                                                                                                                               True
**location**        *String*                                                                                                                                                               True
**movies**          *one_to_many*   ['Sequence', 'id'] > ['Movie', 'sequence_id']                                                                                                          False
**notes**           *many_to_many*  Relationship between ``Sequence.notes`` and ``Note.sequences``                                                                                         False
**old_name**        *String*                                                                                                                                                               True
**path_root**       *Unicode*                                                                                                                                                              True
**project**         *one_to_many*   ['Sequence', 'project_id'] > ['Project', 'id']                                                                                                         True
**project_id**      *Integer*                                                                                                                                                              True
**projectname**     *Unicode*                                                                                                                                                              True
**retired**         *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scenes**          *one_to_many*   ['Sequence', 'id'] > ['Scene', 'sequence_id']                                                                                                          False
**seconds**         *Integer*                                                                                                                                                              True
**seq_grouping**    *String*                                                                                                                                                               True
**shot_count**      *Integer*                                                                                                                                                              True
**shots**           *one_to_many*   ['Sequence', 'id'] > ['Shot', 'sequence_id']                                                                                                           False
**status**          *String*                                                                                                                                                               True
**tags**            *many_to_many*  Relationship between ``Sequence.tags`` and ``Tag.sequences``                                                                                           False
**takes**           *one_to_many*   ['Sequence', 'id'] > ['Take', 'sequence_id']                                                                                                           False
**tasks**           *one_to_many*   ['Sequence', 'id'] > ['Task', 'sequence_id']                                                                                                           False
**time_of_day**     *Unicode*                                                                                                                                                              True
**title**           *Unicode*                                                                                                                                                              True
**updated_at**      *DateTime*                                                                                                                                                             True
**updated_by**      *one_to_many*   ['Sequence', 'updated_by_id'] > ['User', 'id']                                                                                                         True
**updated_by_id**   *Integer*                                                                                                                                                              True
**updated_by_str**  *String*                                                                                                                                                               True
**versions**        *one_to_many*   ['Sequence', 'id'] > ['Version', 'sequence_id']                                                                                                        False
==================  ==============  =====================================================================================================================================================  ==========


Shot
====================================================================================================================================================================================


=======================  ==============  =====================================================================================================================================================  ==========
name                     type            info                                                                                                                                                   nullable
=======================  ==============  =====================================================================================================================================================  ==========
**_color**               *String*                                                                                                                                                               True
**_thumbnail**           *VARCHAR*                                                                                                                                                              True
**assets**               *many_to_many*  Relationship between ``Shot.assets`` and ``Asset.shots``                                                                                               False
**audio**                *String*                                                                                                                                                               True
**audio_created**        *Date*                                                                                                                                                                 True
**audio_file**           *one_to_many*   ['Shot', 'id'] > ['Audiofile', 'shot_id']                                                                                                              False
**audio_offset**         *Integer*                                                                                                                                                              True
**code**                 *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**comp_week**            *Integer*                                                                                                                                                              True
**created_at**           *DateTime*                                                                                                                                                             True
**created_by**           *one_to_many*   ['Shot', 'created_by_id'] > ['User', 'id']                                                                                                             True
**created_by_id**        *Integer*                                                                                                                                                              True
**created_by_str**       *String*                                                                                                                                                               True
**cut_duration**         *Integer*                                                                                                                                                              True
**cut_in**               *Integer*                                                                                                                                                              True
**cut_order**            *Integer*                                                                                                                                                              True
**cut_out**              *Integer*                                                                                                                                                              True
**description**          *Unicode*                                                                                                                                                              True
**dialogue**             *Unicode*                                                                                                                                                              True
**dialogue_english**     *Unicode*                                                                                                                                                              True
**edit_in**              *Integer*                                                                                                                                                              True
**edit_out**             *Integer*                                                                                                                                                              True
**elements**             *many_to_many*  Relationship between ``Shot.elements`` and ``Element.shots``                                                                                           False
**files**                *one_to_many*   ['Shot', 'id'] > ['Assetfile', 'shot_id']                                                                                                              False
**fps**                  *Integer*                                                                                                                                                              True
**has_dialogue**         *Boolean*                                                                                                                                                              True
**id**                   *Integer*       The record's primary key                                                                                                                               False
**location**             *String*                                                                                                                                                               True
**media**                *one_to_many*   ['Shot', 'id'] > ['Media', 'shot_id']                                                                                                                  False
**movies**               *one_to_many*   ['Shot', 'id'] > ['Movie', 'shot_id']                                                                                                                  False
**notes**                *many_to_many*  Relationship between ``Shot.notes`` and ``Note.shots``                                                                                                 False
**path_root**            *Unicode*                                                                                                                                                              True
**playlistentries**      *one_to_many*   ['Shot', 'id'] > ['Playlistentry', 'shot_id']                                                                                                          False
**playlists**            *many_to_many*  Relationship between ``Shot.playlists`` and ``Playlist.shots``                                                                                         False
**project**              *one_to_many*   ['Shot', 'project_id'] > ['Project', 'id']                                                                                                             True
**project_id**           *Integer*                                                                                                                                                              True
**projectname**          *String*                                                                                                                                                               True
**retired**              *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**rotate**               *Integer*                                                                                                                                                              True
**scene**                *one_to_many*   One to many: ``Scene.shots`` / ``Shot.scene`` (relationship)                                                                                           True
**scene_id**             *Integer*       One to many: ``Scene.shots`` / ``Shot.scene`` (foreign key)                                                                                            True
**scenename**            *String*                                                                                                                                                               True
**sched_anim**           *String*                                                                                                                                                               True
**sched_date**           *DateTime*                                                                                                                                                             True
**sched_dop**            *String*                                                                                                                                                               True
**sched_unit**           *Integer*                                                                                                                                                              True
**seqname**              *String*                                                                                                                                                               True
**sequence**             *one_to_many*   One to many: ``Sequence.shots`` / ``Shot.sequence`` (relationship)                                                                                     True
**sequence_id**          *Integer*       One to many: ``Sequence.shots`` / ``Shot.sequence`` (foreign key)                                                                                      True
**shoot_finished**       *DateTime*                                                                                                                                                             True
**shoot_started**        *DateTime*                                                                                                                                                             True
**shoot_week**           *Integer*                                                                                                                                                              True
**shortname**            *String*                                                                                                                                                               True
**shotgroup**            *one_to_many*   One to many: ``Shotgroup.shots`` / ``Shot.shotgroup`` (relationship)                                                                                   True
**shotgroup_id**         *Integer*       One to many: ``Shotgroup.shots`` / ``Shot.shotgroup`` (foreign key)                                                                                    True
**sm_anim**              *Unicode*                                                                                                                                                              True
**sm_camera**            *Unicode*                                                                                                                                                              True
**sm_mattepaint**        *Unicode*                                                                                                                                                              True
**sm_moco**              *Unicode*                                                                                                                                                              True
**sm_notes**             *Unicode*                                                                                                                                                              True
**sm_passes**            *Unicode*                                                                                                                                                              True
**sm_prop_anim**         *Unicode*                                                                                                                                                              True
**sm_prop_special**      *Unicode*                                                                                                                                                              True
**sm_puppet**            *Unicode*                                                                                                                                                              True
**sm_puppet_count**      *Integer*                                                                                                                                                              True
**sm_rig**               *Unicode*                                                                                                                                                              True
**sm_set**               *Unicode*                                                                                                                                                              True
**sm_vfx**               *Unicode*                                                                                                                                                              True
**status**               *String*                                                                                                                                                               True
**tags**                 *many_to_many*  Relationship between ``Shot.tags`` and ``Tag.shots``                                                                                                   False
**tagstr**               *Unicode*                                                                                                                                                              True
**takes**                *many_to_many*  Relationship between ``Shot.takes`` and ``Take.shots``                                                                                                 False
**tasks**                *one_to_many*   ['Shot', 'id'] > ['Task', 'shot_id']                                                                                                                   False
**time_of_day**          *String*                                                                                                                                                               True
**title**                *String*                                                                                                                                                               True
**updated_at**           *DateTime*                                                                                                                                                             True
**updated_by**           *one_to_many*   ['Shot', 'updated_by_id'] > ['User', 'id']                                                                                                             True
**updated_by_id**        *Integer*                                                                                                                                                              True
**updated_by_str**       *String*                                                                                                                                                               True
**versions**             *one_to_many*   ['Shot', 'id'] > ['Version', 'shot_id']                                                                                                                False
**vfx_5k**               *Boolean*                                                                                                                                                              True
**vfx_backdrop**         *Boolean*                                                                                                                                                              True
**vfx_cg**               *Boolean*                                                                                                                                                              True
**vfx_chromakey**        *Boolean*                                                                                                                                                              True
**vfx_comp**             *Boolean*                                                                                                                                                              True
**vfx_deflicker**        *Boolean*                                                                                                                                                              True
**vfx_mattepainting**    *Boolean*                                                                                                                                                              True
**vfx_prep**             *Boolean*                                                                                                                                                              True
**vfx_rigremoval**       *Boolean*                                                                                                                                                              True
**vfx_roto**             *Boolean*                                                                                                                                                              True
**vfx_setextension**     *Boolean*                                                                                                                                                              True
**vfx_tracking**         *Boolean*                                                                                                                                                              True
**xsheet_audio_offset**  *Integer*                                                                                                                                                              True
**xsheet_created**       *Date*                                                                                                                                                                 True
=======================  ==============  =====================================================================================================================================================  ==========


Shotgroup
====================================================================================================================================================================================


==================  =============  =====================================================================================================================================================  ==========
name                type           info                                                                                                                                                   nullable
==================  =============  =====================================================================================================================================================  ==========
**code**            *String*       String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**count**           *Integer*                                                                                                                                                             True
**created_at**      *DateTime*                                                                                                                                                            True
**created_by**      *one_to_many*  ['Shotgroup', 'created_by_id'] > ['User', 'id']                                                                                                        True
**created_by_id**   *Integer*                                                                                                                                                             True
**created_by_str**  *String*                                                                                                                                                              True
**id**              *Integer*      The record's primary key                                                                                                                               False
**name**            *String*                                                                                                                                                              True
**project**         *one_to_many*  ['Shotgroup', 'project_id'] > ['Project', 'id']                                                                                                        True
**project_id**      *Integer*                                                                                                                                                             True
**projectname**     *Unicode*                                                                                                                                                             True
**retired**         *Boolean*      If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**shotnames**       *String*                                                                                                                                                              True
**shots**           *one_to_many*  ['Shotgroup', 'id'] > ['Shot', 'shotgroup_id']                                                                                                         False
**updated_at**      *DateTime*                                                                                                                                                            True
**updated_by**      *one_to_many*  ['Shotgroup', 'updated_by_id'] > ['User', 'id']                                                                                                        True
**updated_by_id**   *Integer*                                                                                                                                                             True
**updated_by_str**  *String*                                                                                                                                                              True
==================  =============  =====================================================================================================================================================  ==========


Tag
====================================================================================================================================================================================


==================  ==============  ============================================================================================  ==========
name                type            info                                                                                          nullable
==================  ==============  ============================================================================================  ==========
**assetfiles**      *many_to_many*  Relationship between ``Tag.assetfiles`` and ``Assetfile.tags``                                False
**assets**          *many_to_many*  Relationship between ``Tag.assets`` and ``Asset.tags``                                        False
**code**            *Unicode*                                                                                                     True
**created_at**      *DateTime*                                                                                                    True
**created_by**      *one_to_many*   ['Tag', 'created_by_id'] > ['User', 'id']                                                     True
**created_by_id**   *Integer*                                                                                                     True
**created_by_str**  *String*                                                                                                      True
**id**              *Integer*       The record's primary key                                                                      False
**projects**        *many_to_many*  Relationship between ``Tag.projects`` and ``Project.tags``                                    False
**retired**         *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.  False
**scenes**          *many_to_many*  Relationship between ``Tag.scenes`` and ``Scene.tags``                                        False
**sequences**       *many_to_many*  Relationship between ``Tag.sequences`` and ``Sequence.tags``                                  False
**shots**           *many_to_many*  Relationship between ``Tag.shots`` and ``Shot.tags``                                          False
**tasks**           *many_to_many*  Relationship between ``Tag.tasks`` and ``Task.tags``                                          False
**updated_at**      *DateTime*                                                                                                    True
**updated_by**      *one_to_many*   ['Tag', 'updated_by_id'] > ['User', 'id']                                                     True
**updated_by_id**   *Integer*                                                                                                     True
**updated_by_str**  *String*                                                                                                      True
**users**           *many_to_many*  Relationship between ``Tag.users`` and ``User.tags``                                          False
==================  ==============  ============================================================================================  ==========


Take
====================================================================================================================================================================================


====================  ==============  ============================================================================================  ==========
name                  type            info                                                                                          nullable
====================  ==============  ============================================================================================  ==========
**_overrides**        *String*                                                                                                      True
**_thumbnail**        *VARCHAR*                                                                                                     True
**animator**          *Unicode*                                                                                                     True
**aperture**          *String*                                                                                                      True
**aspect**            *Float*                                                                                                       True
**audio**             *String*                                                                                                      True
**audio_file**        *one_to_many*   ['Take', 'id'] > ['Audiofile', 'take_id']                                                     False
**audio_offset**      *Integer*                                                                                                     True
**camera**            *String*                                                                                                      True
**camera_assistant**  *Unicode*                                                                                                     True
**camera_motion**     *String*                                                                                                      True
**code**              *String*                                                                                                      True
**comment**           *Unicode*                                                                                                     True
**created**           *Boolean*                                                                                                     True
**created_at**        *DateTime*                                                                                                    True
**created_by**        *one_to_many*   ['Take', 'created_by_id'] > ['User', 'id']                                                    True
**created_by_id**     *Integer*                                                                                                     True
**created_by_str**    *String*                                                                                                      True
**cut_in**            *Integer*                                                                                                     True
**cut_out**           *Integer*                                                                                                     True
**description**       *Unicode*                                                                                                     True
**exposures**         *Integer*                                                                                                     True
**finished**          *DateTime*                                                                                                    True
**head**              *Integer*                                                                                                     True
**id**                *Integer*       The record's primary key                                                                      False
**image_quality**     *String*                                                                                                      True
**iso**               *String*                                                                                                      True
**layer**             *String*                                                                                                      True
**length_full**       *Integer*                                                                                                     True
**length_real**       *Integer*                                                                                                     True
**length_xsheet**     *Integer*                                                                                                     True
**lens**              *String*                                                                                                      True
**lighting_camera**   *Unicode*                                                                                                     True
**local_purged**      *Boolean*                                                                                                     True
**local_shoot**       *Boolean*                                                                                                     True
**machine**           *VARCHAR*                                                                                                     True
**main**              *Boolean*                                                                                                     True
**moved**             *Boolean*                                                                                                     True
**name**              *String*                                                                                                      True
**path_base**         *String*                                                                                                      True
**project**           *one_to_many*   ['Take', 'project_id'] > ['Project', 'id']                                                    True
**project_id**        *Integer*                                                                                                     True
**projectname**       *Unicode*                                                                                                     True
**retired**           *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.  False
**rotate**            *Integer*                                                                                                     True
**seqname**           *String*                                                                                                      True
**sequence**          *one_to_many*   ['Take', 'sequence_id'] > ['Sequence', 'id']                                                  True
**sequence_id**       *Integer*                                                                                                     True
**shotname**          *String*                                                                                                      True
**shots**             *many_to_many*  Relationship between ``Take.shots`` and ``Shot.takes``                                        False
**shutter**           *String*                                                                                                      True
**started**           *DateTime*                                                                                                    True
**status**            *String*                                                                                                      True
**tagstr**            *Unicode*                                                                                                     True
**tail**              *Integer*                                                                                                     True
**takenum**           *Integer*                                                                                                     True
**updated_at**        *DateTime*                                                                                                    True
**updated_by**        *one_to_many*   ['Take', 'updated_by_id'] > ['User', 'id']                                                    True
**updated_by_id**     *Integer*                                                                                                     True
**updated_by_str**    *String*                                                                                                      True
**versions**          *one_to_many*   ['Take', 'id'] > ['Version', 'take_id']                                                       False
====================  ==============  ============================================================================================  ==========


Task
====================================================================================================================================================================================


==================  ==============  =====================================================================================================================================================  ==========
name                type            info                                                                                                                                                   nullable
==================  ==============  =====================================================================================================================================================  ==========
**_metadata**       *VARCHAR*                                                                                                                                                              True
**_note_count**     *Integer*                                                                                                                                                              True
**_thumbnail**      *VARCHAR*                                                                                                                                                              True
**asset**           *one_to_many*   ['Task', 'asset_id'] > ['Asset', 'id']                                                                                                                 True
**asset_id**        *Integer*                                                                                                                                                              True
**bid_days**        *Float*                                                                                                                                                                True
**code**            *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                             True
**created_by**      *one_to_many*   ['Task', 'created_by_id'] > ['User', 'id']                                                                                                             True
**created_by_id**   *Integer*                                                                                                                                                              True
**created_by_str**  *String*                                                                                                                                                               True
**due_date**        *DateTime*                                                                                                                                                             True
**duration**        *Float*                                                                                                                                                                True
**duration_str**    *String*                                                                                                                                                               True
**id**              *Integer*       The record's primary key                                                                                                                               False
**link_type**       *String*                                                                                                                                                               True
**notes**           *many_to_many*  Relationship between ``Task.notes`` and ``Note.tasks``                                                                                                 False
**project**         *one_to_many*   ['Task', 'project_id'] > ['Project', 'id']                                                                                                             True
**project_id**      *Integer*                                                                                                                                                              True
**projectname**     *Unicode*                                                                                                                                                              True
**remaining**       *Float*                                                                                                                                                                True
**retired**         *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**scene**           *one_to_many*   ['Task', 'scene_id'] > ['Scene', 'id']                                                                                                                 True
**scene_id**        *Integer*                                                                                                                                                              True
**sequence**        *one_to_many*   ['Task', 'sequence_id'] > ['Sequence', 'id']                                                                                                           True
**sequence_id**     *Integer*                                                                                                                                                              True
**shot**            *one_to_many*   ['Task', 'shot_id'] > ['Shot', 'id']                                                                                                                   True
**shot_id**         *Integer*                                                                                                                                                              True
**start_date**      *DateTime*                                                                                                                                                             True
**status**          *String*                                                                                                                                                               False
**step**            *String*                                                                                                                                                               False
**tags**            *many_to_many*  Relationship between ``Task.tags`` and ``Tag.tasks``                                                                                                   False
**updated_at**      *DateTime*                                                                                                                                                             True
**updated_by**      *one_to_many*   ['Task', 'updated_by_id'] > ['User', 'id']                                                                                                             True
**updated_by_id**   *Integer*                                                                                                                                                              True
**updated_by_str**  *String*                                                                                                                                                               True
**usernames**       *Unicode*                                                                                                                                                              False
**users**           *many_to_many*  Relationship between ``Task.users`` and ``User.tasks``                                                                                                 False
**worked**          *Float*                                                                                                                                                                True
==================  ==============  =====================================================================================================================================================  ==========


User
====================================================================================================================================================================================


==================  ==============  =====================================================================================================================================================  ==========
name                type            info                                                                                                                                                   nullable
==================  ==============  =====================================================================================================================================================  ==========
**_read_notes**     *String*                                                                                                                                                               True
**_thumbnail**      *VARCHAR*                                                                                                                                                              True
**active**          *Boolean*                                                                                                                                                              True
**code**            *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**created_at**      *DateTime*                                                                                                                                                             True
**created_by**      *one_to_many*   ['User', 'created_by_id'] > ['User', 'created_by_id']                                                                                                  False
**created_by_id**   *Integer*                                                                                                                                                              True
**created_by_str**  *String*                                                                                                                                                               True
**email**           *String*                                                                                                                                                               True
**email_private**   *String*                                                                                                                                                               True
**firstname**       *String*                                                                                                                                                               True
**id**              *Integer*       The record's primary key                                                                                                                               False
**info**            *String*                                                                                                                                                               True
**lastname**        *Unicode*                                                                                                                                                              True
**location**        *String*                                                                                                                                                               True
**login**           *String*                                                                                                                                                               True
**long_gone**       *Boolean*                                                                                                                                                              True
**name**            *Unicode*                                                                                                                                                              True
**phone**           *String*                                                                                                                                                               True
**projects**        *many_to_many*  Relationship between ``User.projects`` and ``Project.users``                                                                                           False
**retired**         *Boolean*                                                                                                                                                              True
**shortname**       *Unicode*                                                                                                                                                              True
**shotgun_status**  *String*                                                                                                                                                               True
**tags**            *many_to_many*  Relationship between ``User.tags`` and ``Tag.users``                                                                                                   False
**tasks**           *many_to_many*  Relationship between ``User.tasks`` and ``Task.users``                                                                                                 False
**updated_at**      *DateTime*                                                                                                                                                             True
**updated_by**      *one_to_many*   ['User', 'updated_by_id'] > ['User', 'updated_by_id']                                                                                                  False
**updated_by_id**   *Integer*                                                                                                                                                              True
**updated_by_str**  *String*                                                                                                                                                               True
==================  ==============  =====================================================================================================================================================  ==========


Version
====================================================================================================================================================================================


=======================  ==============  =====================================================================================================================================================  ==========
name                     type            info                                                                                                                                                   nullable
=======================  ==============  =====================================================================================================================================================  ==========
**_errors**              *VARCHAR*                                                                                                                                                              True
**_filetypes**           *String*                                                                                                                                                               True
**_id_passes**           *VARCHAR*                                                                                                                                                              True
**_metadata**            *VARCHAR*                                                                                                                                                              True
**_render_passes**       *VARCHAR*                                                                                                                                                              True
**_thumbnail**           *VARCHAR*                                                                                                                                                              True
**age_difference**       *Integer*                                                                                                                                                              True
**audio**                *String*                                                                                                                                                               True
**audio_offset**         *Integer*                                                                                                                                                              True
**code**                 *String*        String(256) - The entity's name. This is required on all entity types,  and usually must be unique on a per project basis. Lower case is reccomended.  True
**comment**              *VARCHAR*                                                                                                                                                              True
**created_at**           *DateTime*                                                                                                                                                             True
**created_by**           *one_to_many*   ['Version', 'created_by_id'] > ['User', 'id']                                                                                                          True
**created_by_id**        *Integer*                                                                                                                                                              True
**created_by_str**       *String*                                                                                                                                                               True
**current**              *Boolean*                                                                                                                                                              True
**days**                 *Integer*                                                                                                                                                              True
**equal_length**         *Boolean*                                                                                                                                                              True
**id**                   *Integer*       The record's primary key                                                                                                                               False
**layer**                *String*                                                                                                                                                               True
**length**               *Integer*                                                                                                                                                              True
**master**               *Boolean*                                                                                                                                                              True
**media**                *one_to_many*   ['Version', 'id'] > ['Media', 'version_id']                                                                                                            False
**missing_frameranges**  *String*                                                                                                                                                               True
**movie**                *one_to_many*   ['Version', 'id'] > ['Movie', 'version_id']                                                                                                            False
**movie_path**           *VARCHAR*                                                                                                                                                              True
**name**                 *VARCHAR*                                                                                                                                                              True
**newest**               *DateTime*                                                                                                                                                             True
**notes**                *many_to_many*  Relationship between ``Version.notes`` and ``Note.versions``                                                                                           False
**oldest**               *DateTime*                                                                                                                                                             True
**overshoot**            *Boolean*                                                                                                                                                              True
**path_base**            *VARCHAR*                                                                                                                                                              True
**path_root**            *VARCHAR*                                                                                                                                                              True
**playlistentries**      *one_to_many*   ['Version', 'id'] > ['Playlistentry', 'version_id']                                                                                                    False
**project**              *one_to_many*   ['Version', 'project_id'] > ['Project', 'id']                                                                                                          True
**project_id**           *Integer*                                                                                                                                                              True
**projectname**          *Unicode*                                                                                                                                                              True
**retired**              *Boolean*       If 1, record should be considered deleted. If 2, record should be omitted from most queries.                                                           False
**rotate**               *Integer*                                                                                                                                                              True
**seqname**              *VARCHAR*                                                                                                                                                              True
**sequence**             *one_to_many*   ['Version', 'sequence_id'] > ['Sequence', 'id']                                                                                                        True
**sequence_id**          *Integer*                                                                                                                                                              True
**shot**                 *one_to_many*   ['Version', 'shot_id'] > ['Shot', 'id']                                                                                                                True
**shot_id**              *Integer*                                                                                                                                                              True
**shotname**             *VARCHAR*                                                                                                                                                              True
**size**                 *Integer*                                                                                                                                                              True
**source_in**            *Integer*                                                                                                                                                              True
**source_out**           *Integer*                                                                                                                                                              True
**status**               *String*                                                                                                                                                               True
**step**                 *String*                                                                                                                                                               True
**take**                 *one_to_many*   ['Version', 'take_id'] > ['Take', 'id']                                                                                                                True
**take_id**              *Integer*                                                                                                                                                              True
**updated_at**           *DateTime*                                                                                                                                                             True
**updated_by**           *one_to_many*   ['Version', 'updated_by_id'] > ['User', 'id']                                                                                                          True
**updated_by_id**        *Integer*                                                                                                                                                              True
**updated_by_str**       *String*                                                                                                                                                               True
**versionfiless**        *one_to_many*   ['Version', 'id'] > ['Versionfiles', 'version_id']                                                                                                     False
=======================  ==============  =====================================================================================================================================================  ==========