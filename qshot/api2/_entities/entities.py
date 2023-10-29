# Auto generated code, do not edit

# If you've made changes to the database schema, first run qshot.sql.util.write_schema,
# then run qshot.api._entities.generate in order to update this file.

__all__ = ['GalleryList', 'GalleryEntity', 'ActivityList', 'ActivityEntity', 'AssetList', 'AssetEntity', 'AssetfileList', 'AssetfileEntity', 'AudiofileList', 'AudiofileEntity', 'CandidateList', 'CandidateEntity', 'ClientList', 'ClientEntity', 'ColumnSchemaList', 'ColumnSchemaEntity', 'ComputerList', 'ComputerEntity', 'ConfigList', 'ConfigEntity', 'CustomColumnList', 'CustomColumnEntity', 'CutItemList', 'CutItemEntity', 'CutlistList', 'CutlistEntity', 'DepartmentList', 'DepartmentEntity', 'GitLogList', 'GitLogEntity', 'MediaList', 'MediaEntity', 'MovieList', 'MovieEntity', 'NoteList', 'NoteEntity', 'PlayItemList', 'PlayItemEntity', 'PlaylistList', 'PlaylistEntity', 'PositionList', 'PositionEntity', 'ProcessedEventList', 'ProcessedEventEntity', 'ProjectList', 'ProjectEntity', 'ProjectCostList', 'ProjectCostEntity', 'ProjectFileList', 'ProjectFileEntity', 'ProjectServiceList', 'ProjectServiceEntity', 'PublishEventList', 'PublishEventEntity', 'RenderjobList', 'RenderjobEntity', 'ReplyList', 'ReplyEntity', 'RetiredList', 'RetiredEntity', 'RoleList', 'RoleEntity', 'SceneList', 'SceneEntity', 'SchemaColumnDefaultList', 'SchemaColumnDefaultEntity', 'SequenceList', 'SequenceEntity', 'ServiceList', 'ServiceEntity', 'ShotList', 'ShotEntity', 'ShotgroupList', 'ShotgroupEntity', 'SkattefunnList', 'SkattefunnEntity', 'SlateList', 'SlateEntity', 'SmLightSetupList', 'SmLightSetupEntity', 'SoftwareList', 'SoftwareEntity', 'SoftwareAssignmentList', 'SoftwareAssignmentEntity', 'StuffList', 'StuffEntity', 'TakeList', 'TakeEntity', 'TaskList', 'TaskEntity', 'TaskGroupList', 'TaskGroupEntity', 'TaskGroupDefaultList', 'TaskGroupDefaultEntity', 'TaskWorkList', 'TaskWorkEntity', 'ThumbnailList', 'ThumbnailEntity', 'TidsBiffenList', 'TidsBiffenEntity', 'UserList', 'UserEntity', 'UserServiceList', 'UserServiceEntity', 'VersionList', 'VersionEntity', 'WorkList', 'WorkEntity']

from qshot.api.entity_relations import TaskMixin as _TaskMixin, FetchOneToMany
from qshot.api.entitylist_base import Entity, EntityList



class ActivityList(EntityList):
    _entity_type_ = 'Activity' # stupid
    entity_type = 'Activity'


class ActivityEntity(Entity):
    _entity_type_ = 'Activity' # stupid
    entity_type = 'Activity'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def asset_id(self):
        return self.DATA['asset_id']

    @asset_id.setter
    def asset_id(self, value):
        self.setattr('asset_id', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Activity.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Activity.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def cutlist_id(self):
        return self.DATA['cutlist_id']

    @cutlist_id.setter
    def cutlist_id(self, value):
        self.setattr('cutlist_id', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def date1(self):
        return self.DATA['date1']

    @date1.setter
    def date1(self, value):
        self.setattr('date1', value)

    @property
    def entity_code(self):
        return self.DATA['entity_code']

    @entity_code.setter
    def entity_code(self, value):
        self.setattr('entity_code', value)

    @property
    def entity_id(self):
        return self.DATA['entity_id']

    @entity_id.setter
    def entity_id(self, value):
        self.setattr('entity_id', value)

    @property
    def entity_type(self):
        return self.DATA['entity_type']

    @entity_type.setter
    def entity_type(self, value):
        self.setattr('entity_type', value)

    @property
    def event_id(self):
        return self.DATA['event_id']

    @event_id.setter
    def event_id(self, value):
        self.setattr('event_id', value)

    @property
    def group(self):
        return self.DATA['group']

    @group.setter
    def group(self, value):
        self.setattr('group', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def playlist_id(self):
        return self.DATA['playlist_id']

    @playlist_id.setter
    def playlist_id(self, value):
        self.setattr('playlist_id', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def publishevent_id(self):
        return self.DATA['publishevent_id']

    @publishevent_id.setter
    def publishevent_id(self, value):
        self.setattr('publishevent_id', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def sequence_code(self):
        return self.DATA['sequence_code']

    @sequence_code.setter
    def sequence_code(self, value):
        self.setattr('sequence_code', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shot_code(self):
        return self.DATA['shot_code']

    @shot_code.setter
    def shot_code(self, value):
        self.setattr('shot_code', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def shotname(self):
        return self.DATA['shotname']

    @shotname.setter
    def shotname(self, value):
        self.setattr('shotname', value)

    @property
    def take_code(self):
        return self.DATA['take_code']

    @take_code.setter
    def take_code(self, value):
        self.setattr('take_code', value)

    @property
    def take_id(self):
        return self.DATA['take_id']

    @take_id.setter
    def take_id(self, value):
        self.setattr('take_id', value)

    @property
    def text(self):
        return self.DATA['text']

    @text.setter
    def text(self, value):
        self.setattr('text', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Activity.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Activity.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def version_code(self):
        return self.DATA['version_code']

    @version_code.setter
    def version_code(self, value):
        self.setattr('version_code', value)

    @property
    def version_id(self):
        return self.DATA['version_id']

    @version_id.setter
    def version_id(self, value):
        self.setattr('version_id', value)


class AssetList(EntityList, _TaskMixin):
    _entity_type_ = 'Asset' # stupid
    entity_type = 'Asset'

    # NOTIMPLEMENTED Asset._thumbnail_data - o2o entitylist_method -------------------------------------------

    @property
    def customcolumns(self):
        """
         Asset.customcolumns / CustomColumn.asset

         * Relationship Type: o2m
         * Primary Join:      Asset.id > CustomColumn.asset_id
         * Back Populates:    asset """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CustomColumn',
		    relation_column = 'asset_id',
		    backref_attr_on_parent = 'customcolumns'
        ).RESULT # type: CustomColumnList

    @property
    def files(self):
        """
         Asset.files / Assetfile.asset

         * Relationship Type: o2m
         * Primary Join:      Asset.id > Assetfile.asset_id
         * Back Populates:    asset """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Assetfile',
		    relation_column = 'asset_id',
		    backref_attr_on_parent = 'files'
        ).RESULT # type: AssetfileList

    @property
    def notes(self):
        """
         Asset.notes / Note.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Note.assets
         * Back Populates:    assets """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='assets',
                                     jointable='x_Note_Asset')
        return x

    @property
    def projects(self):
        """
         Asset.project / Project.assets

         * Relationship Type: m2o
         * Primary Join:      Asset.project_id > Project.id
         * Back Populates:    assets """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def project_files(self):
        """
         Asset.project_files / ProjectFile.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > ProjectFile.assets
         * Back Populates:    assets """
        x = self._fetch_many_to_many(other_type='ProjectFile',
                                     here_backref='project_files',
                                     there_backref='assets',
                                     jointable='x_Asset_ProjectFile')
        return x

    @property
    def publish_events(self):
        """
         Asset.publish_events / PublishEvent.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > PublishEvent.assets
         * Back Populates:    assets """
        x = self._fetch_many_to_many(other_type='PublishEvent',
                                     here_backref='publish_events',
                                     there_backref='assets',
                                     jointable='x_Asset_PublishEvent')
        return x

    @property
    def scenes(self):
        """
         Asset.scenes / Scene.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Scene.assets
         * Back Populates:    assets """
        x = self._fetch_many_to_many(other_type='Scene',
                                     here_backref='scenes',
                                     there_backref='assets',
                                     jointable='x_Scene_Asset')
        return x

    @property
    def sequences(self):
        """
         Asset.sequences / Sequence.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Sequence.assets
         * Back Populates:    assets """
        x = self._fetch_many_to_many(other_type='Sequence',
                                     here_backref='sequences',
                                     there_backref='assets',
                                     jointable='x_Sequence_Asset')
        return x

    @property
    def shots(self):
        """
         Asset.shots / Shot.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Shot.assets
         * Back Populates:    assets """
        x = self._fetch_many_to_many(other_type='Shot',
                                     here_backref='shots',
                                     there_backref='assets',
                                     jointable='x_Shot_Asset')
        return x

    @property
    def slates(self):
        """
         Asset.slates / Slate.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Slate.assets
         * Back Populates:    assets """
        x = self._fetch_many_to_many(other_type='Slate',
                                     here_backref='slates',
                                     there_backref='assets',
                                     jointable='x_Slate_Asset')
        return x

    @property
    def tasks(self):
        """
         Asset.tasks / Task.asset

         * Relationship Type: o2m
         * Primary Join:      Asset.id > Task.asset_id
         * Back Populates:    asset """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Task',
		    relation_column = 'asset_id',
		    backref_attr_on_parent = 'tasks'
        ).RESULT # type: TaskList


class AssetEntity(Entity, _TaskMixin):
    _entity_type_ = 'Asset' # stupid
    entity_type = 'Asset'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    # NOTIMPLEMENTED Asset._thumbnail_data - o2o entity_method -------------------------------------------

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Asset.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Asset.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def customcolumns(self):
        """
         Asset.customcolumns / CustomColumn.asset

         * Relationship Type: o2m
         * Primary Join:      Asset.id > CustomColumn.asset_id
         * Back Populates:    asset """
        if 'customcolumns' not in self.DATA:
            x = self._fetch_one_to_many('CustomColumn',
                                     relation_column='asset_id',
                                     backref_attr_on_parent='customcolumns')
            self.DATA['customcolumns'] = x
        return self.DATA['customcolumns']

    @customcolumns.setter
    def customcolumns(self, value):
        self.setattr('customcolumns', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def files(self):
        """
         Asset.files / Assetfile.asset

         * Relationship Type: o2m
         * Primary Join:      Asset.id > Assetfile.asset_id
         * Back Populates:    asset """
        if 'files' not in self.DATA:
            x = self._fetch_one_to_many('Assetfile',
                                     relation_column='asset_id',
                                     backref_attr_on_parent='files')
            self.DATA['files'] = x
        return self.DATA['files']

    @files.setter
    def files(self, value):
        self.setattr('files', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def notes(self):
        """
         Asset.notes / Note.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Note.assets
         * Back Populates:    assets """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='assets',
                                         jointable='x_Note_Asset')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def path_ref(self):
        return self.DATA['path_ref']

    @path_ref.setter
    def path_ref(self, value):
        self.setattr('path_ref', value)

    @property
    def path_root(self):
        return self.DATA['path_root']

    @path_root.setter
    def path_root(self, value):
        self.setattr('path_root', value)

    @property
    def priority(self):
        return self.DATA['priority']

    @priority.setter
    def priority(self, value):
        self.setattr('priority', value)

    @property
    def project(self):
        """
         Asset.project / Project.assets

         * Relationship Type: m2o
         * Primary Join:      Asset.project_id > Project.id
         * Back Populates:    assets """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_files(self):
        """
         Asset.project_files / ProjectFile.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > ProjectFile.assets
         * Back Populates:    assets """
        if 'project_files' not in self.DATA:
            x = self._fetch_many_to_many(other_type='ProjectFile',
                                         here_backref='project_files',
                                         there_backref='assets',
                                         jointable='x_Asset_ProjectFile')
            self.DATA['project_files'] = x
        return self.DATA['project_files']

    @project_files.setter
    def project_files(self, value):
        self.setattr('project_files', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def publish_events(self):
        """
         Asset.publish_events / PublishEvent.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > PublishEvent.assets
         * Back Populates:    assets """
        if 'publish_events' not in self.DATA:
            x = self._fetch_many_to_many(other_type='PublishEvent',
                                         here_backref='publish_events',
                                         there_backref='assets',
                                         jointable='x_Asset_PublishEvent')
            self.DATA['publish_events'] = x
        return self.DATA['publish_events']

    @publish_events.setter
    def publish_events(self, value):
        self.setattr('publish_events', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def rig_default(self):
        return self.DATA['rig_default']

    @rig_default.setter
    def rig_default(self, value):
        self.setattr('rig_default', value)

    @property
    def rig_exists(self):
        return self.DATA['rig_exists']

    @rig_exists.setter
    def rig_exists(self, value):
        self.setattr('rig_exists', value)

    @property
    def root_default(self):
        return self.DATA['root_default']

    @root_default.setter
    def root_default(self, value):
        self.setattr('root_default', value)

    @property
    def root_exists(self):
        return self.DATA['root_exists']

    @root_exists.setter
    def root_exists(self, value):
        self.setattr('root_exists', value)

    @property
    def scenes(self):
        """
         Asset.scenes / Scene.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Scene.assets
         * Back Populates:    assets """
        if 'scenes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Scene',
                                         here_backref='scenes',
                                         there_backref='assets',
                                         jointable='x_Scene_Asset')
            self.DATA['scenes'] = x
        return self.DATA['scenes']

    @scenes.setter
    def scenes(self, value):
        self.setattr('scenes', value)

    @property
    def sequences(self):
        """
         Asset.sequences / Sequence.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Sequence.assets
         * Back Populates:    assets """
        if 'sequences' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Sequence',
                                         here_backref='sequences',
                                         there_backref='assets',
                                         jointable='x_Sequence_Asset')
            self.DATA['sequences'] = x
        return self.DATA['sequences']

    @sequences.setter
    def sequences(self, value):
        self.setattr('sequences', value)

    @property
    def shortname(self):
        return self.DATA['shortname']

    @shortname.setter
    def shortname(self, value):
        self.setattr('shortname', value)

    @property
    def shots(self):
        """
         Asset.shots / Shot.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Shot.assets
         * Back Populates:    assets """
        if 'shots' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Shot',
                                         here_backref='shots',
                                         there_backref='assets',
                                         jointable='x_Shot_Asset')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def slates(self):
        """
         Asset.slates / Slate.assets

         * Relationship Type: m2m
         * Primary Join:      Asset.id > Slate.assets
         * Back Populates:    assets """
        if 'slates' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Slate',
                                         here_backref='slates',
                                         there_backref='assets',
                                         jointable='x_Slate_Asset')
            self.DATA['slates'] = x
        return self.DATA['slates']

    @slates.setter
    def slates(self, value):
        self.setattr('slates', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def subtype(self):
        return self.DATA['subtype']

    @subtype.setter
    def subtype(self, value):
        self.setattr('subtype', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def tasks(self):
        """
         Asset.tasks / Task.asset

         * Relationship Type: o2m
         * Primary Join:      Asset.id > Task.asset_id
         * Back Populates:    asset """
        if 'tasks' not in self.DATA:
            x = self._fetch_one_to_many('Task',
                                     relation_column='asset_id',
                                     backref_attr_on_parent='tasks')
            self.DATA['tasks'] = x
        return self.DATA['tasks']

    @tasks.setter
    def tasks(self, value):
        self.setattr('tasks', value)

    @property
    def technique(self):
        return self.DATA['technique']

    @technique.setter
    def technique(self, value):
        self.setattr('technique', value)

    @property
    def type(self):
        return self.DATA['type']

    @type.setter
    def type(self, value):
        self.setattr('type', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Asset.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Asset.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def url(self):
        return self.DATA['url']

    @url.setter
    def url(self, value):
        self.setattr('url', value)


class AssetfileList(EntityList):
    _entity_type_ = 'Assetfile' # stupid
    entity_type = 'Assetfile'

    @property
    def assets(self):
        """
         Assetfile.asset / Asset.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.asset_id > Asset.id
         * Back Populates:    files """
        return self._fetch_child_links_m2o('Asset', 'asset_id')

    @property
    def candidates(self):
        """
         Assetfile.candidate / Candidate.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.candidate_id > Candidate.id
         * Back Populates:    files """
        return self._fetch_child_links_m2o('Candidate', 'candidate_id')

    @property
    def lightsetups(self):
        """
         Assetfile.lightsetup / SmLightSetup.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.smlightsetup_id > SmLightSetup.id
         * Back Populates:    files """
        return self._fetch_child_links_m2o('SmLightSetup', 'smlightsetup_id')

    @property
    def notes(self):
        """
         Assetfile.notes / Note.assetfiles

         * Relationship Type: m2m
         * Primary Join:      Assetfile.id > Note.assetfiles
         * Back Populates:    assetfiles """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='assetfiles',
                                     jointable='x_Note_Assetfile')
        return x

    @property
    def projects(self):
        """
         Assetfile.project / Project.assetfiles

         * Relationship Type: m2o
         * Primary Join:      Assetfile.project_id > Project.id
         * Back Populates:    assetfiles """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def sequences(self):
        """
         Assetfile.sequence / Sequence.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.sequence_id > Sequence.id
         * Back Populates:    files """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shots(self):
        """
         Assetfile.shot / Shot.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.shot_id > Shot.id
         * Back Populates:    files """
        return self._fetch_child_links_m2o('Shot', 'shot_id')

    @property
    def slates(self):
        """
         Assetfile.slate / Slate.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.slate_id > Slate.id
         * Back Populates:    files """
        return self._fetch_child_links_m2o('Slate', 'slate_id')

    @property
    def takes(self):
        """
         Assetfile.take / Take.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.take_id > Take.id
         * Back Populates:    files """
        return self._fetch_child_links_m2o('Take', 'take_id')

    @property
    def tasks(self):
        """
         Assetfile.task / Task.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.task_id > Task.id
         * Back Populates:    files """
        return self._fetch_child_links_m2o('Task', 'task_id')


class AssetfileEntity(Entity):
    _entity_type_ = 'Assetfile' # stupid
    entity_type = 'Assetfile'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def asset(self):
        """
         Assetfile.asset / Asset.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.asset_id > Asset.id
         * Back Populates:    files """
        if 'asset' not in self.DATA:
            self.DATA['asset'] = self.fetch_m2o_single('Asset')
        return self.DATA['asset']

    @asset.setter
    def asset(self, value):
        self.setattr('asset', value)

    @property
    def asset_id(self):
        return self.DATA['asset_id']

    @asset_id.setter
    def asset_id(self, value):
        self.setattr('asset_id', value)

    @property
    def candidate(self):
        """
         Assetfile.candidate / Candidate.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.candidate_id > Candidate.id
         * Back Populates:    files """
        if 'candidate' not in self.DATA:
            self.DATA['candidate'] = self.fetch_m2o_single('Candidate')
        return self.DATA['candidate']

    @candidate.setter
    def candidate(self, value):
        self.setattr('candidate', value)

    @property
    def candidate_id(self):
        return self.DATA['candidate_id']

    @candidate_id.setter
    def candidate_id(self, value):
        self.setattr('candidate_id', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Assetfile.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Assetfile.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def file_created(self):
        return self.DATA['file_created']

    @file_created.setter
    def file_created(self, value):
        self.setattr('file_created', value)

    @property
    def file_modified(self):
        return self.DATA['file_modified']

    @file_modified.setter
    def file_modified(self, value):
        self.setattr('file_modified', value)

    @property
    def file_size(self):
        return self.DATA['file_size']

    @file_size.setter
    def file_size(self, value):
        self.setattr('file_size', value)

    @property
    def file_size_pretty(self):
        return self.DATA['file_size_pretty']

    @file_size_pretty.setter
    def file_size_pretty(self, value):
        self.setattr('file_size_pretty', value)

    @property
    def format(self):
        return self.DATA['format']

    @format.setter
    def format(self, value):
        self.setattr('format', value)

    @property
    def frame(self):
        return self.DATA['frame']

    @frame.setter
    def frame(self, value):
        self.setattr('frame', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def lightsetup(self):
        """
         Assetfile.lightsetup / SmLightSetup.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.smlightsetup_id > SmLightSetup.id
         * Back Populates:    files """
        if 'lightsetup' not in self.DATA:
            self.DATA['lightsetup'] = self.fetch_m2o_single('Lightsetup')
        return self.DATA['lightsetup']

    @lightsetup.setter
    def lightsetup(self, value):
        self.setattr('lightsetup', value)

    @property
    def link_code(self):
        return self.DATA['link_code']

    @link_code.setter
    def link_code(self, value):
        self.setattr('link_code', value)

    @property
    def link_type(self):
        return self.DATA['link_type']

    @link_type.setter
    def link_type(self, value):
        self.setattr('link_type', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def notes(self):
        """
         Assetfile.notes / Note.assetfiles

         * Relationship Type: m2m
         * Primary Join:      Assetfile.id > Note.assetfiles
         * Back Populates:    assetfiles """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='assetfiles',
                                         jointable='x_Note_Assetfile')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def path(self):
        return self.DATA['path']

    @path.setter
    def path(self, value):
        self.setattr('path', value)

    @property
    def path_origin(self):
        return self.DATA['path_origin']

    @path_origin.setter
    def path_origin(self, value):
        self.setattr('path_origin', value)

    @property
    def project(self):
        """
         Assetfile.project / Project.assetfiles

         * Relationship Type: m2o
         * Primary Join:      Assetfile.project_id > Project.id
         * Back Populates:    assetfiles """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def sequence(self):
        """
         Assetfile.sequence / Sequence.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.sequence_id > Sequence.id
         * Back Populates:    files """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shot(self):
        """
         Assetfile.shot / Shot.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.shot_id > Shot.id
         * Back Populates:    files """
        if 'shot' not in self.DATA:
            self.DATA['shot'] = self.fetch_m2o_single('Shot')
        return self.DATA['shot']

    @shot.setter
    def shot(self, value):
        self.setattr('shot', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def show_in_project_gallery(self):
        return self.DATA['show_in_project_gallery']

    @show_in_project_gallery.setter
    def show_in_project_gallery(self, value):
        self.setattr('show_in_project_gallery', value)

    @property
    def slate(self):
        """
         Assetfile.slate / Slate.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.slate_id > Slate.id
         * Back Populates:    files """
        if 'slate' not in self.DATA:
            self.DATA['slate'] = self.fetch_m2o_single('Slate')
        return self.DATA['slate']

    @slate.setter
    def slate(self, value):
        self.setattr('slate', value)

    @property
    def slate_id(self):
        return self.DATA['slate_id']

    @slate_id.setter
    def slate_id(self, value):
        self.setattr('slate_id', value)

    @property
    def smlightsetup_id(self):
        return self.DATA['smlightsetup_id']

    @smlightsetup_id.setter
    def smlightsetup_id(self, value):
        self.setattr('smlightsetup_id', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def status_changed(self):
        return self.DATA['status_changed']

    @status_changed.setter
    def status_changed(self, value):
        self.setattr('status_changed', value)

    @property
    def status_changed_by(self):
        return self.DATA['status_changed_by']

    @status_changed_by.setter
    def status_changed_by(self, value):
        self.setattr('status_changed_by', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def take(self):
        """
         Assetfile.take / Take.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.take_id > Take.id
         * Back Populates:    files """
        if 'take' not in self.DATA:
            self.DATA['take'] = self.fetch_m2o_single('Take')
        return self.DATA['take']

    @take.setter
    def take(self, value):
        self.setattr('take', value)

    @property
    def take_id(self):
        return self.DATA['take_id']

    @take_id.setter
    def take_id(self, value):
        self.setattr('take_id', value)

    @property
    def task(self):
        """
         Assetfile.task / Task.files

         * Relationship Type: m2o
         * Primary Join:      Assetfile.task_id > Task.id
         * Back Populates:    files """
        if 'task' not in self.DATA:
            self.DATA['task'] = self.fetch_m2o_single('Task')
        return self.DATA['task']

    @task.setter
    def task(self, value):
        self.setattr('task', value)

    @property
    def task_id(self):
        return self.DATA['task_id']

    @task_id.setter
    def task_id(self, value):
        self.setattr('task_id', value)

    @property
    def type(self):
        return self.DATA['type']

    @type.setter
    def type(self, value):
        self.setattr('type', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Assetfile.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Assetfile.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def version(self):
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)


class AudiofileList(EntityList):
    _entity_type_ = 'Audiofile' # stupid
    entity_type = 'Audiofile'

    # NOTIMPLEMENTED Audiofile.shot - o2o entitylist_method -------------------------------------------

    # NOTIMPLEMENTED Audiofile.take - o2o entitylist_method -------------------------------------------


class AudiofileEntity(Entity):
    _entity_type_ = 'Audiofile' # stupid
    entity_type = 'Audiofile'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Audiofile.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Audiofile.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def file_created(self):
        return self.DATA['file_created']

    @file_created.setter
    def file_created(self, value):
        self.setattr('file_created', value)

    @property
    def fps(self):
        return self.DATA['fps']

    @fps.setter
    def fps(self, value):
        self.setattr('fps', value)

    @property
    def head(self):
        return self.DATA['head']

    @head.setter
    def head(self, value):
        self.setattr('head', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def length(self):
        return self.DATA['length']

    @length.setter
    def length(self, value):
        self.setattr('length', value)

    @property
    def offset_microseconds(self):
        return self.DATA['offset_microseconds']

    @offset_microseconds.setter
    def offset_microseconds(self, value):
        self.setattr('offset_microseconds', value)

    @property
    def offset_seconds(self):
        return self.DATA['offset_seconds']

    @offset_seconds.setter
    def offset_seconds(self, value):
        self.setattr('offset_seconds', value)

    @property
    def path_base(self):
        return self.DATA['path_base']

    @path_base.setter
    def path_base(self, value):
        self.setattr('path_base', value)

    @property
    def path_root(self):
        return self.DATA['path_root']

    @path_root.setter
    def path_root(self, value):
        self.setattr('path_root', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    # NOTIMPLEMENTED Audiofile.shot - o2o entity_method -------------------------------------------

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def sourcefile(self):
        return self.DATA['sourcefile']

    @sourcefile.setter
    def sourcefile(self, value):
        self.setattr('sourcefile', value)

    @property
    def tail(self):
        return self.DATA['tail']

    @tail.setter
    def tail(self, value):
        self.setattr('tail', value)

    # NOTIMPLEMENTED Audiofile.take - o2o entity_method -------------------------------------------

    @property
    def take_id(self):
        return self.DATA['take_id']

    @take_id.setter
    def take_id(self, value):
        self.setattr('take_id', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Audiofile.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Audiofile.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class CandidateList(EntityList):
    _entity_type_ = 'Candidate' # stupid
    entity_type = 'Candidate'

    @property
    def files(self):
        """
         Candidate.files / Assetfile.candidate

         * Relationship Type: o2m
         * Primary Join:      Candidate.id > Assetfile.candidate_id
         * Back Populates:    candidate """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Assetfile',
		    relation_column = 'candidate_id',
		    backref_attr_on_parent = 'files'
        ).RESULT # type: AssetfileList


class CandidateEntity(Entity):
    _entity_type_ = 'Candidate' # stupid
    entity_type = 'Candidate'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def additional_info(self):
        return self.DATA['additional_info']

    @additional_info.setter
    def additional_info(self, value):
        self.setattr('additional_info', value)

    @property
    def assign_to(self):
        return self.DATA['assign_to']

    @assign_to.setter
    def assign_to(self, value):
        self.setattr('assign_to', value)

    @property
    def category(self):
        return self.DATA['category']

    @category.setter
    def category(self, value):
        self.setattr('category', value)

    @property
    def city(self):
        return self.DATA['city']

    @city.setter
    def city(self, value):
        self.setattr('city', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Candidate.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Candidate.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def email(self):
        return self.DATA['email']

    @email.setter
    def email(self, value):
        self.setattr('email', value)

    @property
    def files(self):
        """
         Candidate.files / Assetfile.candidate

         * Relationship Type: o2m
         * Primary Join:      Candidate.id > Assetfile.candidate_id
         * Back Populates:    candidate """
        if 'files' not in self.DATA:
            x = self._fetch_one_to_many('Assetfile',
                                     relation_column='candidate_id',
                                     backref_attr_on_parent='files')
            self.DATA['files'] = x
        return self.DATA['files']

    @files.setter
    def files(self, value):
        self.setattr('files', value)

    @property
    def from_when(self):
        return self.DATA['from_when']

    @from_when.setter
    def from_when(self, value):
        self.setattr('from_when', value)

    @property
    def hidden(self):
        return self.DATA['hidden']

    @hidden.setter
    def hidden(self, value):
        self.setattr('hidden', value)

    @property
    def how_find(self):
        return self.DATA['how_find']

    @how_find.setter
    def how_find(self, value):
        self.setattr('how_find', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def imdb(self):
        return self.DATA['imdb']

    @imdb.setter
    def imdb(self, value):
        self.setattr('imdb', value)

    @property
    def interest(self):
        return self.DATA['interest']

    @interest.setter
    def interest(self, value):
        self.setattr('interest', value)

    @property
    def interview(self):
        return self.DATA['interview']

    @interview.setter
    def interview(self, value):
        self.setattr('interview', value)

    @property
    def job_ad(self):
        return self.DATA['job_ad']

    @job_ad.setter
    def job_ad(self, value):
        self.setattr('job_ad', value)

    @property
    def language(self):
        return self.DATA['language']

    @language.setter
    def language(self, value):
        self.setattr('language', value)

    @property
    def main_text(self):
        return self.DATA['main_text']

    @main_text.setter
    def main_text(self, value):
        self.setattr('main_text', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def nationality(self):
        return self.DATA['nationality']

    @nationality.setter
    def nationality(self, value):
        self.setattr('nationality', value)

    @property
    def path_cv(self):
        return self.DATA['path_cv']

    @path_cv.setter
    def path_cv(self, value):
        self.setattr('path_cv', value)

    @property
    def path_folder(self):
        return self.DATA['path_folder']

    @path_folder.setter
    def path_folder(self, value):
        self.setattr('path_folder', value)

    @property
    def path_showreel(self):
        return self.DATA['path_showreel']

    @path_showreel.setter
    def path_showreel(self, value):
        self.setattr('path_showreel', value)

    @property
    def phone(self):
        return self.DATA['phone']

    @phone.setter
    def phone(self, value):
        self.setattr('phone', value)

    @property
    def position(self):
        return self.DATA['position']

    @position.setter
    def position(self, value):
        self.setattr('position', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def selfie(self):
        return self.DATA['selfie']

    @selfie.setter
    def selfie(self, value):
        self.setattr('selfie', value)

    @property
    def showreel_password(self):
        return self.DATA['showreel_password']

    @showreel_password.setter
    def showreel_password(self, value):
        self.setattr('showreel_password', value)

    @property
    def strengths(self):
        return self.DATA['strengths']

    @strengths.setter
    def strengths(self, value):
        self.setattr('strengths', value)

    @property
    def submitted(self):
        return self.DATA['submitted']

    @submitted.setter
    def submitted(self, value):
        self.setattr('submitted', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Candidate.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Candidate.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def url_cv(self):
        return self.DATA['url_cv']

    @url_cv.setter
    def url_cv(self, value):
        self.setattr('url_cv', value)

    @property
    def url_showreel(self):
        return self.DATA['url_showreel']

    @url_showreel.setter
    def url_showreel(self, value):
        self.setattr('url_showreel', value)

    @property
    def work_permit_eu(self):
        return self.DATA['work_permit_eu']

    @work_permit_eu.setter
    def work_permit_eu(self, value):
        self.setattr('work_permit_eu', value)

    @property
    def work_permit_nor(self):
        return self.DATA['work_permit_nor']

    @work_permit_nor.setter
    def work_permit_nor(self, value):
        self.setattr('work_permit_nor', value)

    @property
    def years_experience(self):
        return self.DATA['years_experience']

    @years_experience.setter
    def years_experience(self, value):
        self.setattr('years_experience', value)


class ClientList(EntityList):
    _entity_type_ = 'Client' # stupid
    entity_type = 'Client'


class ClientEntity(Entity):
    _entity_type_ = 'Client' # stupid
    entity_type = 'Client'

    @property
    def about(self):
        return self.DATA['about']

    @about.setter
    def about(self, value):
        self.setattr('about', value)

    @property
    def address(self):
        return self.DATA['address']

    @address.setter
    def address(self, value):
        self.setattr('address', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def contact(self):
        return self.DATA['contact']

    @contact.setter
    def contact(self, value):
        self.setattr('contact', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Client.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Client.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def mail(self):
        return self.DATA['mail']

    @mail.setter
    def mail(self, value):
        self.setattr('mail', value)

    @property
    def phone(self):
        return self.DATA['phone']

    @phone.setter
    def phone(self, value):
        self.setattr('phone', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Client.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Client.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def web(self):
        return self.DATA['web']

    @web.setter
    def web(self, value):
        self.setattr('web', value)


class ColumnSchemaList(EntityList):
    _entity_type_ = 'ColumnSchema' # stupid
    entity_type = 'ColumnSchema'

    @property
    def customcolumns(self):
        """
         ColumnSchema.customcolumns / CustomColumn.schema

         * Relationship Type: o2m
         * Primary Join:      ColumnSchema.id > CustomColumn.schema_id
         * Back Populates:    schema """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CustomColumn',
		    relation_column = 'schema_id',
		    backref_attr_on_parent = 'customcolumns'
        ).RESULT # type: CustomColumnList

    @property
    def projects(self):
        """
         ColumnSchema.project / Project.columnschemas

         * Relationship Type: m2o
         * Primary Join:      ColumnSchema.project_id > Project.id
         * Back Populates:    columnschemas """
        return self._fetch_child_links_m2o('Project', 'project_id')


class ColumnSchemaEntity(Entity):
    _entity_type_ = 'ColumnSchema' # stupid
    entity_type = 'ColumnSchema'

    @property
    def category(self):
        return self.DATA['category']

    @category.setter
    def category(self, value):
        self.setattr('category', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         ColumnSchema.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ColumnSchema.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def customcolumns(self):
        """
         ColumnSchema.customcolumns / CustomColumn.schema

         * Relationship Type: o2m
         * Primary Join:      ColumnSchema.id > CustomColumn.schema_id
         * Back Populates:    schema """
        if 'customcolumns' not in self.DATA:
            x = self._fetch_one_to_many('CustomColumn',
                                     relation_column='schema_id',
                                     backref_attr_on_parent='customcolumns')
            self.DATA['customcolumns'] = x
        return self.DATA['customcolumns']

    @customcolumns.setter
    def customcolumns(self, value):
        self.setattr('customcolumns', value)

    @property
    def datatype(self):
        return self.DATA['datatype']

    @datatype.setter
    def datatype(self, value):
        self.setattr('datatype', value)

    @property
    def default_value(self):
        return self.DATA['default_value']

    @default_value.setter
    def default_value(self, value):
        self.setattr('default_value', value)

    @property
    def default_visible(self):
        return self.DATA['default_visible']

    @default_visible.setter
    def default_visible(self, value):
        self.setattr('default_visible', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def editable(self):
        return self.DATA['editable']

    @editable.setter
    def editable(self, value):
        self.setattr('editable', value)

    @property
    def gui_visible(self):
        return self.DATA['gui_visible']

    @gui_visible.setter
    def gui_visible(self, value):
        self.setattr('gui_visible', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def link_type(self):
        return self.DATA['link_type']

    @link_type.setter
    def link_type(self, value):
        self.setattr('link_type', value)

    @property
    def list_values(self):
        return self.DATA['list_values']

    @list_values.setter
    def list_values(self, value):
        self.setattr('list_values', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def project(self):
        """
         ColumnSchema.project / Project.columnschemas

         * Relationship Type: m2o
         * Primary Join:      ColumnSchema.project_id > Project.id
         * Back Populates:    columnschemas """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         ColumnSchema.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ColumnSchema.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class ComputerList(EntityList):
    _entity_type_ = 'Computer' # stupid
    entity_type = 'Computer'

    @property
    def users(self):
        """
         Computer.user / User.computers

         * Relationship Type: m2o
         * Primary Join:      Computer.user_id > User.id
         * Back Populates:    computers """
        return self._fetch_child_links_m2o('User', 'user_id')


class ComputerEntity(Entity):
    _entity_type_ = 'Computer' # stupid
    entity_type = 'Computer'

    @property
    def category(self):
        return self.DATA['category']

    @category.setter
    def category(self, value):
        self.setattr('category', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comments(self):
        return self.DATA['comments']

    @comments.setter
    def comments(self, value):
        self.setattr('comments', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Computer.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Computer.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def device_type(self):
        return self.DATA['device_type']

    @device_type.setter
    def device_type(self, value):
        self.setattr('device_type', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def gpu(self):
        return self.DATA['gpu']

    @gpu.setter
    def gpu(self, value):
        self.setattr('gpu', value)

    @property
    def human_readable_memory(self):
        return self.DATA['human_readable_memory']

    @human_readable_memory.setter
    def human_readable_memory(self, value):
        self.setattr('human_readable_memory', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def ip_address(self):
        return self.DATA['ip_address']

    @ip_address.setter
    def ip_address(self, value):
        self.setattr('ip_address', value)

    @property
    def last_boot_up_time(self):
        return self.DATA['last_boot_up_time']

    @last_boot_up_time.setter
    def last_boot_up_time(self, value):
        self.setattr('last_boot_up_time', value)

    @property
    def last_login(self):
        return self.DATA['last_login']

    @last_login.setter
    def last_login(self, value):
        self.setattr('last_login', value)

    @property
    def last_login_registered(self):
        return self.DATA['last_login_registered']

    @last_login_registered.setter
    def last_login_registered(self, value):
        self.setattr('last_login_registered', value)

    @property
    def location(self):
        return self.DATA['location']

    @location.setter
    def location(self, value):
        self.setattr('location', value)

    @property
    def manufacturer(self):
        return self.DATA['manufacturer']

    @manufacturer.setter
    def manufacturer(self, value):
        self.setattr('manufacturer', value)

    @property
    def monthly_price(self):
        return self.DATA['monthly_price']

    @monthly_price.setter
    def monthly_price(self, value):
        self.setattr('monthly_price', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def number_of_processors(self):
        return self.DATA['number_of_processors']

    @number_of_processors.setter
    def number_of_processors(self, value):
        self.setattr('number_of_processors', value)

    @property
    def os(self):
        return self.DATA['os']

    @os.setter
    def os(self, value):
        self.setattr('os', value)

    @property
    def processor_type(self):
        return self.DATA['processor_type']

    @processor_type.setter
    def processor_type(self, value):
        self.setattr('processor_type', value)

    @property
    def python(self):
        return self.DATA['python']

    @python.setter
    def python(self, value):
        self.setattr('python', value)

    @property
    def python_benchmark(self):
        return self.DATA['python_benchmark']

    @python_benchmark.setter
    def python_benchmark(self, value):
        self.setattr('python_benchmark', value)

    @property
    def python_deploy(self):
        return self.DATA['python_deploy']

    @python_deploy.setter
    def python_deploy(self, value):
        self.setattr('python_deploy', value)

    @property
    def qshot(self):
        return self.DATA['qshot']

    @qshot.setter
    def qshot(self, value):
        self.setattr('qshot', value)

    @property
    def qshot_35(self):
        return self.DATA['qshot_35']

    @qshot_35.setter
    def qshot_35(self, value):
        self.setattr('qshot_35', value)

    @property
    def qshot_branch(self):
        return self.DATA['qshot_branch']

    @qshot_branch.setter
    def qshot_branch(self, value):
        self.setattr('qshot_branch', value)

    @property
    def qshot_last_launch(self):
        return self.DATA['qshot_last_launch']

    @qshot_last_launch.setter
    def qshot_last_launch(self, value):
        self.setattr('qshot_last_launch', value)

    @property
    def qshot_last_launch_maya(self):
        return self.DATA['qshot_last_launch_maya']

    @qshot_last_launch_maya.setter
    def qshot_last_launch_maya(self, value):
        self.setattr('qshot_last_launch_maya', value)

    @property
    def qshot_last_launchtime(self):
        return self.DATA['qshot_last_launchtime']

    @qshot_last_launchtime.setter
    def qshot_last_launchtime(self, value):
        self.setattr('qshot_last_launchtime', value)

    @property
    def qshot_last_launchtime_maya(self):
        return self.DATA['qshot_last_launchtime_maya']

    @qshot_last_launchtime_maya.setter
    def qshot_last_launchtime_maya(self, value):
        self.setattr('qshot_last_launchtime_maya', value)

    @property
    def qshot_master(self):
        return self.DATA['qshot_master']

    @qshot_master.setter
    def qshot_master(self, value):
        self.setattr('qshot_master', value)

    @property
    def raw_model(self):
        return self.DATA['raw_model']

    @raw_model.setter
    def raw_model(self, value):
        self.setattr('raw_model', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def rv(self):
        return self.DATA['rv']

    @rv.setter
    def rv(self, value):
        self.setattr('rv', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Computer.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Computer.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user(self):
        """
         Computer.user / User.computers

         * Relationship Type: m2o
         * Primary Join:      Computer.user_id > User.id
         * Back Populates:    computers """
        if 'user' not in self.DATA:
            self.DATA['user'] = self.fetch_m2o_single('User')
        return self.DATA['user']

    @user.setter
    def user(self, value):
        self.setattr('user', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)

    @property
    def username(self):
        return self.DATA['username']

    @username.setter
    def username(self, value):
        self.setattr('username', value)

    @property
    def workspace_id(self):
        return self.DATA['workspace_id']

    @workspace_id.setter
    def workspace_id(self, value):
        self.setattr('workspace_id', value)


class ConfigList(EntityList):
    _entity_type_ = 'Config' # stupid
    entity_type = 'Config'

    @property
    def projects(self):
        """
         Config.project / Project.dconfig

         * Relationship Type: m2o
         * Primary Join:      Config.project_id > Project.id
         * Back Populates:    dconfig """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def users(self):
        """
         Config.user / User.dconfig

         * Relationship Type: m2o
         * Primary Join:      Config.user_id > User.id
         * Back Populates:    dconfig """
        return self._fetch_child_links_m2o('User', 'user_id')


class ConfigEntity(Entity):
    _entity_type_ = 'Config' # stupid
    entity_type = 'Config'

    @property
    def category(self):
        return self.DATA['category']

    @category.setter
    def category(self, value):
        self.setattr('category', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Config.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Config.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def datatype(self):
        return self.DATA['datatype']

    @datatype.setter
    def datatype(self, value):
        self.setattr('datatype', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def environment(self):
        return self.DATA['environment']

    @environment.setter
    def environment(self, value):
        self.setattr('environment', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def key(self):
        return self.DATA['key']

    @key.setter
    def key(self, value):
        self.setattr('key', value)

    @property
    def project(self):
        """
         Config.project / Project.dconfig

         * Relationship Type: m2o
         * Primary Join:      Config.project_id > Project.id
         * Back Populates:    dconfig """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_config(self):
        return self.DATA['project_config']

    @project_config.setter
    def project_config(self, value):
        self.setattr('project_config', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def protected(self):
        return self.DATA['protected']

    @protected.setter
    def protected(self, value):
        self.setattr('protected', value)

    @property
    def qshot(self):
        return self.DATA['qshot']

    @qshot.setter
    def qshot(self, value):
        self.setattr('qshot', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def type(self):
        return self.DATA['type']

    @type.setter
    def type(self, value):
        self.setattr('type', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Config.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Config.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user(self):
        """
         Config.user / User.dconfig

         * Relationship Type: m2o
         * Primary Join:      Config.user_id > User.id
         * Back Populates:    dconfig """
        if 'user' not in self.DATA:
            self.DATA['user'] = self.fetch_m2o_single('User')
        return self.DATA['user']

    @user.setter
    def user(self, value):
        self.setattr('user', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)

    @property
    def username(self):
        return self.DATA['username']

    @username.setter
    def username(self, value):
        self.setattr('username', value)

    @property
    def value(self):
        return self.DATA['value']

    @value.setter
    def value(self, value):
        self.setattr('value', value)


class CustomColumnList(EntityList):
    _entity_type_ = 'CustomColumn' # stupid
    entity_type = 'CustomColumn'

    @property
    def assets(self):
        """
         CustomColumn.asset / Asset.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.asset_id > Asset.id
         * Back Populates:    customcolumns """
        return self._fetch_child_links_m2o('Asset', 'asset_id')

    @property
    def projects(self):
        """
         CustomColumn.project / Project.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.project_id > Project.id
         * Back Populates:    customcolumns """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def schemas(self):
        """
         CustomColumn.schema / ColumnSchema.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.schema_id > ColumnSchema.id
         * Back Populates:    customcolumns """
        return self._fetch_child_links_m2o('ColumnSchema', 'schema_id')

    @property
    def sequences(self):
        """
         CustomColumn.sequence / Sequence.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.sequence_id > Sequence.id
         * Back Populates:    customcolumns """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shots(self):
        """
         CustomColumn.shot / Shot.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.shot_id > Shot.id
         * Back Populates:    customcolumns """
        return self._fetch_child_links_m2o('Shot', 'shot_id')

    @property
    def takes(self):
        """
         CustomColumn.take / Take.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.take_id > Take.id
         * Back Populates:    customcolumns """
        return self._fetch_child_links_m2o('Take', 'take_id')

    @property
    def versions(self):
        """
         CustomColumn.version / Version.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.version_id > Version.id
         * Back Populates:    customcolumns """
        return self._fetch_child_links_m2o('Version', 'version_id')


class CustomColumnEntity(Entity):
    _entity_type_ = 'CustomColumn' # stupid
    entity_type = 'CustomColumn'

    @property
    def asset(self):
        """
         CustomColumn.asset / Asset.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.asset_id > Asset.id
         * Back Populates:    customcolumns """
        if 'asset' not in self.DATA:
            self.DATA['asset'] = self.fetch_m2o_single('Asset')
        return self.DATA['asset']

    @asset.setter
    def asset(self, value):
        self.setattr('asset', value)

    @property
    def asset_id(self):
        return self.DATA['asset_id']

    @asset_id.setter
    def asset_id(self, value):
        self.setattr('asset_id', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def date_value(self):
        return self.DATA['date_value']

    @date_value.setter
    def date_value(self, value):
        self.setattr('date_value', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def number_value(self):
        return self.DATA['number_value']

    @number_value.setter
    def number_value(self, value):
        self.setattr('number_value', value)

    @property
    def project(self):
        """
         CustomColumn.project / Project.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.project_id > Project.id
         * Back Populates:    customcolumns """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def schema(self):
        """
         CustomColumn.schema / ColumnSchema.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.schema_id > ColumnSchema.id
         * Back Populates:    customcolumns """
        if 'schema' not in self.DATA:
            self.DATA['schema'] = self.fetch_m2o_single('Schema')
        return self.DATA['schema']

    @schema.setter
    def schema(self, value):
        self.setattr('schema', value)

    @property
    def schema_id(self):
        return self.DATA['schema_id']

    @schema_id.setter
    def schema_id(self, value):
        self.setattr('schema_id', value)

    @property
    def sequence(self):
        """
         CustomColumn.sequence / Sequence.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.sequence_id > Sequence.id
         * Back Populates:    customcolumns """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shot(self):
        """
         CustomColumn.shot / Shot.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.shot_id > Shot.id
         * Back Populates:    customcolumns """
        if 'shot' not in self.DATA:
            self.DATA['shot'] = self.fetch_m2o_single('Shot')
        return self.DATA['shot']

    @shot.setter
    def shot(self, value):
        self.setattr('shot', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def take(self):
        """
         CustomColumn.take / Take.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.take_id > Take.id
         * Back Populates:    customcolumns """
        if 'take' not in self.DATA:
            self.DATA['take'] = self.fetch_m2o_single('Take')
        return self.DATA['take']

    @take.setter
    def take(self, value):
        self.setattr('take', value)

    @property
    def take_id(self):
        return self.DATA['take_id']

    @take_id.setter
    def take_id(self, value):
        self.setattr('take_id', value)

    @property
    def value(self):
        return self.DATA['value']

    @value.setter
    def value(self, value):
        self.setattr('value', value)

    @property
    def version(self):
        """
         CustomColumn.version / Version.customcolumns

         * Relationship Type: m2o
         * Primary Join:      CustomColumn.version_id > Version.id
         * Back Populates:    customcolumns """
        if 'version' not in self.DATA:
            self.DATA['version'] = self.fetch_m2o_single('Version')
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)

    @property
    def version_id(self):
        return self.DATA['version_id']

    @version_id.setter
    def version_id(self, value):
        self.setattr('version_id', value)


class CutItemList(EntityList):
    _entity_type_ = 'CutItem' # stupid
    entity_type = 'CutItem'

    @property
    def cutlists(self):
        """
         CutItem.cutlist / Cutlist.cut_items

         * Relationship Type: m2o
         * Primary Join:      CutItem.cutlist_id > Cutlist.id
         * Back Populates:    cut_items """
        return self._fetch_child_links_m2o('Cutlist', 'cutlist_id')

    # NOTIMPLEMENTED CutItem.play_item - o2o entitylist_method -------------------------------------------

    @property
    def playlists(self):
        """
         CutItem.playlist / Playlist.cut_items

         * Relationship Type: m2o
         * Primary Join:      CutItem.playlist_id > Playlist.id
         * Back Populates:    cut_items """
        return self._fetch_child_links_m2o('Playlist', 'playlist_id')

    @property
    def projects(self):
        """
         CutItem.project / Project.cutitems

         * Relationship Type: m2o
         * Primary Join:      CutItem.project_id > Project.id
         * Back Populates:    cutitems """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def sequences(self):
        """
         CutItem.sequence / Sequence.cutitems

         * Relationship Type: m2o
         * Primary Join:      CutItem.sequence_id > Sequence.id
         * Back Populates:    cutitems """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shots(self):
        """
         CutItem.shot / Shot.cutitems

         * Relationship Type: m2o
         * Primary Join:      CutItem.shot_id > Shot.id
         * Back Populates:    cutitems """
        return self._fetch_child_links_m2o('Shot', 'shot_id')

    @property
    def versions(self):
        """
         CutItem.version / Version.cut_items

         * Relationship Type: m2o
         * Primary Join:      CutItem.version_id > Version.id
         * Back Populates:    cut_items """
        return self._fetch_child_links_m2o('Version', 'version_id')


class CutItemEntity(Entity):
    _entity_type_ = 'CutItem' # stupid
    entity_type = 'CutItem'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def audio(self):
        return self.DATA['audio']

    @audio.setter
    def audio(self, value):
        self.setattr('audio', value)

    @property
    def audio_offset(self):
        return self.DATA['audio_offset']

    @audio_offset.setter
    def audio_offset(self, value):
        self.setattr('audio_offset', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         CutItem.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      CutItem.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def cut_in(self):
        return self.DATA['cut_in']

    @cut_in.setter
    def cut_in(self, value):
        self.setattr('cut_in', value)

    @property
    def cut_out(self):
        return self.DATA['cut_out']

    @cut_out.setter
    def cut_out(self, value):
        self.setattr('cut_out', value)

    @property
    def cutlist(self):
        """
         CutItem.cutlist / Cutlist.cut_items

         * Relationship Type: m2o
         * Primary Join:      CutItem.cutlist_id > Cutlist.id
         * Back Populates:    cut_items """
        if 'cutlist' not in self.DATA:
            self.DATA['cutlist'] = self.fetch_m2o_single('Cutlist')
        return self.DATA['cutlist']

    @cutlist.setter
    def cutlist(self, value):
        self.setattr('cutlist', value)

    @property
    def cutlist_id(self):
        return self.DATA['cutlist_id']

    @cutlist_id.setter
    def cutlist_id(self, value):
        self.setattr('cutlist_id', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def duration(self):
        return self.DATA['duration']

    @duration.setter
    def duration(self, value):
        self.setattr('duration', value)

    @property
    def edit_in(self):
        return self.DATA['edit_in']

    @edit_in.setter
    def edit_in(self, value):
        self.setattr('edit_in', value)

    @property
    def edit_out(self):
        return self.DATA['edit_out']

    @edit_out.setter
    def edit_out(self, value):
        self.setattr('edit_out', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def order(self):
        return self.DATA['order']

    @order.setter
    def order(self, value):
        self.setattr('order', value)

    # NOTIMPLEMENTED CutItem.play_item - o2o entity_method -------------------------------------------

    @property
    def playitem_id(self):
        return self.DATA['playitem_id']

    @playitem_id.setter
    def playitem_id(self, value):
        self.setattr('playitem_id', value)

    @property
    def playlist(self):
        """
         CutItem.playlist / Playlist.cut_items

         * Relationship Type: m2o
         * Primary Join:      CutItem.playlist_id > Playlist.id
         * Back Populates:    cut_items """
        if 'playlist' not in self.DATA:
            self.DATA['playlist'] = self.fetch_m2o_single('Playlist')
        return self.DATA['playlist']

    @playlist.setter
    def playlist(self, value):
        self.setattr('playlist', value)

    @property
    def playlist_id(self):
        return self.DATA['playlist_id']

    @playlist_id.setter
    def playlist_id(self, value):
        self.setattr('playlist_id', value)

    @property
    def project(self):
        """
         CutItem.project / Project.cutitems

         * Relationship Type: m2o
         * Primary Join:      CutItem.project_id > Project.id
         * Back Populates:    cutitems """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def seqname(self):
        return self.DATA['seqname']

    @seqname.setter
    def seqname(self, value):
        self.setattr('seqname', value)

    @property
    def sequence(self):
        """
         CutItem.sequence / Sequence.cutitems

         * Relationship Type: m2o
         * Primary Join:      CutItem.sequence_id > Sequence.id
         * Back Populates:    cutitems """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shot(self):
        """
         CutItem.shot / Shot.cutitems

         * Relationship Type: m2o
         * Primary Join:      CutItem.shot_id > Shot.id
         * Back Populates:    cutitems """
        if 'shot' not in self.DATA:
            self.DATA['shot'] = self.fetch_m2o_single('Shot')
        return self.DATA['shot']

    @shot.setter
    def shot(self, value):
        self.setattr('shot', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def shotname(self):
        return self.DATA['shotname']

    @shotname.setter
    def shotname(self, value):
        self.setattr('shotname', value)

    @property
    def source_in(self):
        return self.DATA['source_in']

    @source_in.setter
    def source_in(self, value):
        self.setattr('source_in', value)

    @property
    def source_out(self):
        return self.DATA['source_out']

    @source_out.setter
    def source_out(self, value):
        self.setattr('source_out', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         CutItem.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      CutItem.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def version(self):
        """
         CutItem.version / Version.cut_items

         * Relationship Type: m2o
         * Primary Join:      CutItem.version_id > Version.id
         * Back Populates:    cut_items """
        if 'version' not in self.DATA:
            self.DATA['version'] = self.fetch_m2o_single('Version')
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)

    @property
    def version_id(self):
        return self.DATA['version_id']

    @version_id.setter
    def version_id(self, value):
        self.setattr('version_id', value)


class CutlistList(EntityList):
    _entity_type_ = 'Cutlist' # stupid
    entity_type = 'Cutlist'

    @property
    def cut_items(self):
        """
         Cutlist.cut_items / CutItem.cutlist

         * Relationship Type: o2m
         * Primary Join:      Cutlist.id > CutItem.cutlist_id
         * Back Populates:    cutlist """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CutItem',
		    relation_column = 'cutlist_id',
		    backref_attr_on_parent = 'cut_items'
        ).RESULT # type: CutItemList

    @property
    def play_items(self):
        """
         Cutlist.play_items / PlayItem.cutlist

         * Relationship Type: o2m
         * Primary Join:      Cutlist.id > PlayItem.cutlist_id
         * Back Populates:    cutlist """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'PlayItem',
		    relation_column = 'cutlist_id',
		    backref_attr_on_parent = 'play_items'
        ).RESULT # type: PlayItemList

    # NOTIMPLEMENTED Cutlist.playlist - o2o entitylist_method -------------------------------------------

    @property
    def projects(self):
        """
         Cutlist.project / Project.cutlists

         * Relationship Type: m2o
         * Primary Join:      Cutlist.project_id > Project.id
         * Back Populates:    cutlists """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def sequences(self):
        """
         Cutlist.sequences / Sequence.cutlists

         * Relationship Type: m2m
         * Primary Join:      Cutlist.id > Sequence.cutlists
         * Back Populates:    cutlists """
        x = self._fetch_many_to_many(other_type='Sequence',
                                     here_backref='sequences',
                                     there_backref='cutlists',
                                     jointable='x_Sequence_Cutlist')
        return x

    @property
    def shots(self):
        """
         Cutlist.shots / Shot.cutlists

         * Relationship Type: m2m
         * Primary Join:      Cutlist.id > Shot.cutlists
         * Back Populates:    cutlists """
        x = self._fetch_many_to_many(other_type='Shot',
                                     here_backref='shots',
                                     there_backref='cutlists',
                                     jointable='x_Shot_Cutlist')
        return x

    @property
    def versions(self):
        """
         Cutlist.versions / Version.cutlists

         * Relationship Type: m2m
         * Primary Join:      Cutlist.id > Version.cutlists
         * Back Populates:    cutlists """
        x = self._fetch_many_to_many(other_type='Version',
                                     here_backref='versions',
                                     there_backref='cutlists',
                                     jointable='x_Version_Cutlist')
        return x


class CutlistEntity(Entity):
    _entity_type_ = 'Cutlist' # stupid
    entity_type = 'Cutlist'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def audio(self):
        return self.DATA['audio']

    @audio.setter
    def audio(self, value):
        self.setattr('audio', value)

    @property
    def audio_date(self):
        return self.DATA['audio_date']

    @audio_date.setter
    def audio_date(self, value):
        self.setattr('audio_date', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Cutlist.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Cutlist.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def cut_items(self):
        """
         Cutlist.cut_items / CutItem.cutlist

         * Relationship Type: o2m
         * Primary Join:      Cutlist.id > CutItem.cutlist_id
         * Back Populates:    cutlist """
        if 'cut_items' not in self.DATA:
            x = self._fetch_one_to_many('CutItem',
                                     relation_column='cutlist_id',
                                     backref_attr_on_parent='cut_items')
            self.DATA['cut_items'] = x
        return self.DATA['cut_items']

    @cut_items.setter
    def cut_items(self, value):
        self.setattr('cut_items', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def duration(self):
        return self.DATA['duration']

    @duration.setter
    def duration(self, value):
        self.setattr('duration', value)

    @property
    def edl(self):
        return self.DATA['edl']

    @edl.setter
    def edl(self, value):
        self.setattr('edl', value)

    @property
    def edl_date(self):
        return self.DATA['edl_date']

    @edl_date.setter
    def edl_date(self, value):
        self.setattr('edl_date', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def movie(self):
        return self.DATA['movie']

    @movie.setter
    def movie(self, value):
        self.setattr('movie', value)

    @property
    def movie_date(self):
        return self.DATA['movie_date']

    @movie_date.setter
    def movie_date(self, value):
        self.setattr('movie_date', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def play_items(self):
        """
         Cutlist.play_items / PlayItem.cutlist

         * Relationship Type: o2m
         * Primary Join:      Cutlist.id > PlayItem.cutlist_id
         * Back Populates:    cutlist """
        if 'play_items' not in self.DATA:
            x = self._fetch_one_to_many('PlayItem',
                                     relation_column='cutlist_id',
                                     backref_attr_on_parent='play_items')
            self.DATA['play_items'] = x
        return self.DATA['play_items']

    @play_items.setter
    def play_items(self, value):
        self.setattr('play_items', value)

    # NOTIMPLEMENTED Cutlist.playlist - o2o entity_method -------------------------------------------

    @property
    def playlist_id(self):
        return self.DATA['playlist_id']

    @playlist_id.setter
    def playlist_id(self, value):
        self.setattr('playlist_id', value)

    @property
    def project(self):
        """
         Cutlist.project / Project.cutlists

         * Relationship Type: m2o
         * Primary Join:      Cutlist.project_id > Project.id
         * Back Populates:    cutlists """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def qshot_version(self):
        return self.DATA['qshot_version']

    @qshot_version.setter
    def qshot_version(self, value):
        self.setattr('qshot_version', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def revision_number(self):
        return self.DATA['revision_number']

    @revision_number.setter
    def revision_number(self, value):
        self.setattr('revision_number', value)

    @property
    def sequences(self):
        """
         Cutlist.sequences / Sequence.cutlists

         * Relationship Type: m2m
         * Primary Join:      Cutlist.id > Sequence.cutlists
         * Back Populates:    cutlists """
        if 'sequences' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Sequence',
                                         here_backref='sequences',
                                         there_backref='cutlists',
                                         jointable='x_Sequence_Cutlist')
            self.DATA['sequences'] = x
        return self.DATA['sequences']

    @sequences.setter
    def sequences(self, value):
        self.setattr('sequences', value)

    @property
    def shots(self):
        """
         Cutlist.shots / Shot.cutlists

         * Relationship Type: m2m
         * Primary Join:      Cutlist.id > Shot.cutlists
         * Back Populates:    cutlists """
        if 'shots' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Shot',
                                         here_backref='shots',
                                         there_backref='cutlists',
                                         jointable='x_Shot_Cutlist')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Cutlist.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Cutlist.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def versions(self):
        """
         Cutlist.versions / Version.cutlists

         * Relationship Type: m2m
         * Primary Join:      Cutlist.id > Version.cutlists
         * Back Populates:    cutlists """
        if 'versions' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Version',
                                         here_backref='versions',
                                         there_backref='cutlists',
                                         jointable='x_Version_Cutlist')
            self.DATA['versions'] = x
        return self.DATA['versions']

    @versions.setter
    def versions(self, value):
        self.setattr('versions', value)

    @property
    def xml(self):
        return self.DATA['xml']

    @xml.setter
    def xml(self, value):
        self.setattr('xml', value)

    @property
    def xml_date(self):
        return self.DATA['xml_date']

    @xml_date.setter
    def xml_date(self, value):
        self.setattr('xml_date', value)


class DepartmentList(EntityList):
    _entity_type_ = 'Department' # stupid
    entity_type = 'Department'

    @property
    def positions(self):
        """
         Department.positions / Position.department

         * Relationship Type: o2m
         * Primary Join:      Department.id > Position.department_id
         * Back Populates:    department """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Position',
		    relation_column = 'department_id',
		    backref_attr_on_parent = 'positions'
        ).RESULT # type: PositionList

    @property
    def roles(self):
        """
         Department.roles / Role.department

         * Relationship Type: o2m
         * Primary Join:      Department.id > Role.department_id
         * Back Populates:    department """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Role',
		    relation_column = 'department_id',
		    backref_attr_on_parent = 'roles'
        ).RESULT # type: RoleList


class DepartmentEntity(Entity):
    _entity_type_ = 'Department' # stupid
    entity_type = 'Department'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Department.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Department.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def order(self):
        return self.DATA['order']

    @order.setter
    def order(self, value):
        self.setattr('order', value)

    @property
    def positions(self):
        """
         Department.positions / Position.department

         * Relationship Type: o2m
         * Primary Join:      Department.id > Position.department_id
         * Back Populates:    department """
        if 'positions' not in self.DATA:
            x = self._fetch_one_to_many('Position',
                                     relation_column='department_id',
                                     backref_attr_on_parent='positions')
            self.DATA['positions'] = x
        return self.DATA['positions']

    @positions.setter
    def positions(self, value):
        self.setattr('positions', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def roles(self):
        """
         Department.roles / Role.department

         * Relationship Type: o2m
         * Primary Join:      Department.id > Role.department_id
         * Back Populates:    department """
        if 'roles' not in self.DATA:
            x = self._fetch_one_to_many('Role',
                                     relation_column='department_id',
                                     backref_attr_on_parent='roles')
            self.DATA['roles'] = x
        return self.DATA['roles']

    @roles.setter
    def roles(self, value):
        self.setattr('roles', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Department.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Department.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class GitLogList(EntityList):
    _entity_type_ = 'GitLog' # stupid
    entity_type = 'GitLog'


class GitLogEntity(Entity):
    _entity_type_ = 'GitLog' # stupid
    entity_type = 'GitLog'

    @property
    def author(self):
        return self.DATA['author']

    @author.setter
    def author(self, value):
        self.setattr('author', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def date(self):
        return self.DATA['date']

    @date.setter
    def date(self, value):
        self.setattr('date', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def message(self):
        return self.DATA['message']

    @message.setter
    def message(self, value):
        self.setattr('message', value)

    @property
    def month(self):
        return self.DATA['month']

    @month.setter
    def month(self, value):
        self.setattr('month', value)

    @property
    def repo(self):
        return self.DATA['repo']

    @repo.setter
    def repo(self, value):
        self.setattr('repo', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def sha(self):
        return self.DATA['sha']

    @sha.setter
    def sha(self, value):
        self.setattr('sha', value)

    @property
    def year(self):
        return self.DATA['year']

    @year.setter
    def year(self, value):
        self.setattr('year', value)


class MediaList(EntityList):
    _entity_type_ = 'Media' # stupid
    entity_type = 'Media'

    @property
    def projects(self):
        """
         Media.project / Project.medias

         * Relationship Type: m2o
         * Primary Join:      Media.project_id > Project.id
         * Back Populates:    medias """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def shots(self):
        """
         Media.shot / Shot.media

         * Relationship Type: m2o
         * Primary Join:      Media.shot_id > Shot.id
         * Back Populates:    media """
        return self._fetch_child_links_m2o('Shot', 'shot_id')

    @property
    def versions(self):
        """
         Media.version / Version.media

         * Relationship Type: m2o
         * Primary Join:      Media.version_id > Version.id
         * Back Populates:    media """
        return self._fetch_child_links_m2o('Version', 'version_id')


class MediaEntity(Entity):
    _entity_type_ = 'Media' # stupid
    entity_type = 'Media'

    @property
    def _errors(self):
        return self.DATA['_errors']

    @_errors.setter
    def _errors(self, value):
        self.setattr('_errors', value)

    @property
    def age_difference(self):
        return self.DATA['age_difference']

    @age_difference.setter
    def age_difference(self, value):
        self.setattr('age_difference', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Media.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Media.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def end(self):
        return self.DATA['end']

    @end.setter
    def end(self, value):
        self.setattr('end', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def length(self):
        return self.DATA['length']

    @length.setter
    def length(self, value):
        self.setattr('length', value)

    @property
    def missing_frameranges(self):
        return self.DATA['missing_frameranges']

    @missing_frameranges.setter
    def missing_frameranges(self, value):
        self.setattr('missing_frameranges', value)

    @property
    def newest(self):
        return self.DATA['newest']

    @newest.setter
    def newest(self, value):
        self.setattr('newest', value)

    @property
    def oldest(self):
        return self.DATA['oldest']

    @oldest.setter
    def oldest(self, value):
        self.setattr('oldest', value)

    @property
    def padding(self):
        return self.DATA['padding']

    @padding.setter
    def padding(self, value):
        self.setattr('padding', value)

    @property
    def path_base(self):
        return self.DATA['path_base']

    @path_base.setter
    def path_base(self, value):
        self.setattr('path_base', value)

    @property
    def path_full(self):
        return self.DATA['path_full']

    @path_full.setter
    def path_full(self, value):
        self.setattr('path_full', value)

    @property
    def path_root(self):
        return self.DATA['path_root']

    @path_root.setter
    def path_root(self, value):
        self.setattr('path_root', value)

    @property
    def project(self):
        """
         Media.project / Project.medias

         * Relationship Type: m2o
         * Primary Join:      Media.project_id > Project.id
         * Back Populates:    medias """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def shot(self):
        """
         Media.shot / Shot.media

         * Relationship Type: m2o
         * Primary Join:      Media.shot_id > Shot.id
         * Back Populates:    media """
        if 'shot' not in self.DATA:
            self.DATA['shot'] = self.fetch_m2o_single('Shot')
        return self.DATA['shot']

    @shot.setter
    def shot(self, value):
        self.setattr('shot', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def size(self):
        return self.DATA['size']

    @size.setter
    def size(self, value):
        self.setattr('size', value)

    @property
    def start(self):
        return self.DATA['start']

    @start.setter
    def start(self, value):
        self.setattr('start', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def type(self):
        return self.DATA['type']

    @type.setter
    def type(self, value):
        self.setattr('type', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Media.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Media.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def version(self):
        """
         Media.version / Version.media

         * Relationship Type: m2o
         * Primary Join:      Media.version_id > Version.id
         * Back Populates:    media """
        if 'version' not in self.DATA:
            self.DATA['version'] = self.fetch_m2o_single('Version')
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)

    @property
    def version_id(self):
        return self.DATA['version_id']

    @version_id.setter
    def version_id(self, value):
        self.setattr('version_id', value)

    @property
    def workdays(self):
        return self.DATA['workdays']

    @workdays.setter
    def workdays(self, value):
        self.setattr('workdays', value)


class MovieList(EntityList):
    _entity_type_ = 'Movie' # stupid
    entity_type = 'Movie'

    @property
    def notes(self):
        """
         Movie.notes / Note.movies

         * Relationship Type: m2m
         * Primary Join:      Movie.id > Note.movies
         * Back Populates:    movies """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='movies',
                                     jointable='x_Note_Movie')
        return x

    @property
    def projects(self):
        """
         Movie.project / Project.movies

         * Relationship Type: m2o
         * Primary Join:      Movie.project_id > Project.id
         * Back Populates:    movies """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def sequences(self):
        """
         Movie.sequence / Sequence.movies

         * Relationship Type: m2o
         * Primary Join:      Movie.sequence_id > Sequence.id
         * Back Populates:    movies """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shots(self):
        """
         Movie.shot / Shot.movies

         * Relationship Type: m2o
         * Primary Join:      Movie.shot_id > Shot.id
         * Back Populates:    movies """
        return self._fetch_child_links_m2o('Shot', 'shot_id')

    # NOTIMPLEMENTED Movie.version - o2o entitylist_method -------------------------------------------


class MovieEntity(Entity):
    _entity_type_ = 'Movie' # stupid
    entity_type = 'Movie'

    @property
    def _info(self):
        return self.DATA['_info']

    @_info.setter
    def _info(self, value):
        self.setattr('_info', value)

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def age(self):
        return self.DATA['age']

    @age.setter
    def age(self, value):
        self.setattr('age', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Movie.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Movie.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def file_date(self):
        return self.DATA['file_date']

    @file_date.setter
    def file_date(self, value):
        self.setattr('file_date', value)

    @property
    def file_exists(self):
        return self.DATA['file_exists']

    @file_exists.setter
    def file_exists(self, value):
        self.setattr('file_exists', value)

    @property
    def height(self):
        return self.DATA['height']

    @height.setter
    def height(self, value):
        self.setattr('height', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def info_date(self):
        return self.DATA['info_date']

    @info_date.setter
    def info_date(self, value):
        self.setattr('info_date', value)

    @property
    def is_master(self):
        return self.DATA['is_master']

    @is_master.setter
    def is_master(self, value):
        self.setattr('is_master', value)

    @property
    def khz(self):
        return self.DATA['khz']

    @khz.setter
    def khz(self, value):
        self.setattr('khz', value)

    @property
    def link_type(self):
        return self.DATA['link_type']

    @link_type.setter
    def link_type(self, value):
        self.setattr('link_type', value)

    @property
    def notes(self):
        """
         Movie.notes / Note.movies

         * Relationship Type: m2m
         * Primary Join:      Movie.id > Note.movies
         * Back Populates:    movies """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='movies',
                                         jointable='x_Note_Movie')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def path_base(self):
        return self.DATA['path_base']

    @path_base.setter
    def path_base(self, value):
        self.setattr('path_base', value)

    @property
    def path_root(self):
        return self.DATA['path_root']

    @path_root.setter
    def path_root(self, value):
        self.setattr('path_root', value)

    @property
    def project(self):
        """
         Movie.project / Project.movies

         * Relationship Type: m2o
         * Primary Join:      Movie.project_id > Project.id
         * Back Populates:    movies """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def ratio(self):
        return self.DATA['ratio']

    @ratio.setter
    def ratio(self, value):
        self.setattr('ratio', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def seqname(self):
        return self.DATA['seqname']

    @seqname.setter
    def seqname(self, value):
        self.setattr('seqname', value)

    @property
    def sequence(self):
        """
         Movie.sequence / Sequence.movies

         * Relationship Type: m2o
         * Primary Join:      Movie.sequence_id > Sequence.id
         * Back Populates:    movies """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shot(self):
        """
         Movie.shot / Shot.movies

         * Relationship Type: m2o
         * Primary Join:      Movie.shot_id > Shot.id
         * Back Populates:    movies """
        if 'shot' not in self.DATA:
            self.DATA['shot'] = self.fetch_m2o_single('Shot')
        return self.DATA['shot']

    @shot.setter
    def shot(self, value):
        self.setattr('shot', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def shotname(self):
        return self.DATA['shotname']

    @shotname.setter
    def shotname(self, value):
        self.setattr('shotname', value)

    @property
    def size_bytes(self):
        return self.DATA['size_bytes']

    @size_bytes.setter
    def size_bytes(self, value):
        self.setattr('size_bytes', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Movie.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Movie.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    # NOTIMPLEMENTED Movie.version - o2o entity_method -------------------------------------------

    @property
    def version_id(self):
        return self.DATA['version_id']

    @version_id.setter
    def version_id(self, value):
        self.setattr('version_id', value)

    @property
    def width(self):
        return self.DATA['width']

    @width.setter
    def width(self, value):
        self.setattr('width', value)


class NoteList(EntityList, _TaskMixin):
    _entity_type_ = 'Note' # stupid
    entity_type = 'Note'

    @property
    def assetfiles(self):
        """
         Note.assetfiles / Assetfile.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Assetfile.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Assetfile',
                                     here_backref='assetfiles',
                                     there_backref='notes',
                                     jointable='x_Note_Assetfile')
        return x

    @property
    def assets(self):
        """
         Note.assets / Asset.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Asset.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Asset',
                                     here_backref='assets',
                                     there_backref='notes',
                                     jointable='x_Note_Asset')
        return x

    @property
    def movies(self):
        """
         Note.movies / Movie.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Movie.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Movie',
                                     here_backref='movies',
                                     there_backref='notes',
                                     jointable='x_Note_Movie')
        return x

    @property
    def projects(self):
        """
         Note.project / Project.notes

         * Relationship Type: m2o
         * Primary Join:      Note.project_id > Project.id
         * Back Populates:    notes """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def replies(self):
        """
         Note.replies / Reply.note

         * Relationship Type: o2m
         * Primary Join:      Note.id > Reply.note_id
         * Back Populates:    note """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Reply',
		    relation_column = 'note_id',
		    backref_attr_on_parent = 'replies'
        ).RESULT # type: ReplyList

    @property
    def scenes(self):
        """
         Note.scenes / Scene.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Scene.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Scene',
                                     here_backref='scenes',
                                     there_backref='notes',
                                     jointable='x_Note_Scene')
        return x

    @property
    def sequences(self):
        """
         Note.sequences / Sequence.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Sequence.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Sequence',
                                     here_backref='sequences',
                                     there_backref='notes',
                                     jointable='x_Note_Sequence')
        return x

    @property
    def shots(self):
        """
         Note.shots / Shot.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Shot.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Shot',
                                     here_backref='shots',
                                     there_backref='notes',
                                     jointable='x_Note_Shot')
        return x

    @property
    def slates(self):
        """
         Note.slates / Slate.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Slate.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Slate',
                                     here_backref='slates',
                                     there_backref='notes',
                                     jointable='x_Slate_Note')
        return x

    @property
    def takes(self):
        """
         Note.takes / Take.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Take.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Take',
                                     here_backref='takes',
                                     there_backref='notes',
                                     jointable='x_Note_Take')
        return x

    @property
    def tasks(self):
        """
         Note.tasks / Task.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Task.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Task',
                                     here_backref='tasks',
                                     there_backref='notes',
                                     jointable='x_Note_Task')
        return x

    @property
    def versions(self):
        """
         Note.versions / Version.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Version.notes
         * Back Populates:    notes """
        x = self._fetch_many_to_many(other_type='Version',
                                     here_backref='versions',
                                     there_backref='notes',
                                     jointable='x_Note_Version')
        return x


class NoteEntity(Entity, _TaskMixin):
    _entity_type_ = 'Note' # stupid
    entity_type = 'Note'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def assetfiles(self):
        """
         Note.assetfiles / Assetfile.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Assetfile.notes
         * Back Populates:    notes """
        if 'assetfiles' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Assetfile',
                                         here_backref='assetfiles',
                                         there_backref='notes',
                                         jointable='x_Note_Assetfile')
            self.DATA['assetfiles'] = x
        return self.DATA['assetfiles']

    @assetfiles.setter
    def assetfiles(self, value):
        self.setattr('assetfiles', value)

    @property
    def assets(self):
        """
         Note.assets / Asset.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Asset.notes
         * Back Populates:    notes """
        if 'assets' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Asset',
                                         here_backref='assets',
                                         there_backref='notes',
                                         jointable='x_Note_Asset')
            self.DATA['assets'] = x
        return self.DATA['assets']

    @assets.setter
    def assets(self, value):
        self.setattr('assets', value)

    @property
    def attached_files(self):
        return self.DATA['attached_files']

    @attached_files.setter
    def attached_files(self, value):
        self.setattr('attached_files', value)

    @property
    def attachment(self):
        return self.DATA['attachment']

    @attachment.setter
    def attachment(self, value):
        self.setattr('attachment', value)

    @property
    def author(self):
        return self.DATA['author']

    @author.setter
    def author(self, value):
        self.setattr('author', value)

    @property
    def closed(self):
        return self.DATA['closed']

    @closed.setter
    def closed(self, value):
        self.setattr('closed', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def content(self):
        return self.DATA['content']

    @content.setter
    def content(self, value):
        self.setattr('content', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Note.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Note.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def link_code(self):
        return self.DATA['link_code']

    @link_code.setter
    def link_code(self, value):
        self.setattr('link_code', value)

    @property
    def linked_entity_type(self):
        return self.DATA['linked_entity_type']

    @linked_entity_type.setter
    def linked_entity_type(self, value):
        self.setattr('linked_entity_type', value)

    @property
    def movies(self):
        """
         Note.movies / Movie.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Movie.notes
         * Back Populates:    notes """
        if 'movies' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Movie',
                                         here_backref='movies',
                                         there_backref='notes',
                                         jointable='x_Note_Movie')
            self.DATA['movies'] = x
        return self.DATA['movies']

    @movies.setter
    def movies(self, value):
        self.setattr('movies', value)

    @property
    def project(self):
        """
         Note.project / Project.notes

         * Relationship Type: m2o
         * Primary Join:      Note.project_id > Project.id
         * Back Populates:    notes """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def replies(self):
        """
         Note.replies / Reply.note

         * Relationship Type: o2m
         * Primary Join:      Note.id > Reply.note_id
         * Back Populates:    note """
        if 'replies' not in self.DATA:
            x = self._fetch_one_to_many('Reply',
                                     relation_column='note_id',
                                     backref_attr_on_parent='replies')
            self.DATA['replies'] = x
        return self.DATA['replies']

    @replies.setter
    def replies(self, value):
        self.setattr('replies', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def scenes(self):
        """
         Note.scenes / Scene.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Scene.notes
         * Back Populates:    notes """
        if 'scenes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Scene',
                                         here_backref='scenes',
                                         there_backref='notes',
                                         jointable='x_Note_Scene')
            self.DATA['scenes'] = x
        return self.DATA['scenes']

    @scenes.setter
    def scenes(self, value):
        self.setattr('scenes', value)

    @property
    def sequences(self):
        """
         Note.sequences / Sequence.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Sequence.notes
         * Back Populates:    notes """
        if 'sequences' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Sequence',
                                         here_backref='sequences',
                                         there_backref='notes',
                                         jointable='x_Note_Sequence')
            self.DATA['sequences'] = x
        return self.DATA['sequences']

    @sequences.setter
    def sequences(self, value):
        self.setattr('sequences', value)

    @property
    def shots(self):
        """
         Note.shots / Shot.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Shot.notes
         * Back Populates:    notes """
        if 'shots' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Shot',
                                         here_backref='shots',
                                         there_backref='notes',
                                         jointable='x_Note_Shot')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def slates(self):
        """
         Note.slates / Slate.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Slate.notes
         * Back Populates:    notes """
        if 'slates' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Slate',
                                         here_backref='slates',
                                         there_backref='notes',
                                         jointable='x_Slate_Note')
            self.DATA['slates'] = x
        return self.DATA['slates']

    @slates.setter
    def slates(self, value):
        self.setattr('slates', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def subject(self):
        return self.DATA['subject']

    @subject.setter
    def subject(self, value):
        self.setattr('subject', value)

    @property
    def takes(self):
        """
         Note.takes / Take.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Take.notes
         * Back Populates:    notes """
        if 'takes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Take',
                                         here_backref='takes',
                                         there_backref='notes',
                                         jointable='x_Note_Take')
            self.DATA['takes'] = x
        return self.DATA['takes']

    @takes.setter
    def takes(self, value):
        self.setattr('takes', value)

    @property
    def tasks(self):
        """
         Note.tasks / Task.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Task.notes
         * Back Populates:    notes """
        if 'tasks' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Task',
                                         here_backref='tasks',
                                         there_backref='notes',
                                         jointable='x_Note_Task')
            self.DATA['tasks'] = x
        return self.DATA['tasks']

    @tasks.setter
    def tasks(self, value):
        self.setattr('tasks', value)

    @property
    def type(self):
        return self.DATA['type']

    @type.setter
    def type(self, value):
        self.setattr('type', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Note.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Note.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def versions(self):
        """
         Note.versions / Version.notes

         * Relationship Type: m2m
         * Primary Join:      Note.id > Version.notes
         * Back Populates:    notes """
        if 'versions' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Version',
                                         here_backref='versions',
                                         there_backref='notes',
                                         jointable='x_Note_Version')
            self.DATA['versions'] = x
        return self.DATA['versions']

    @versions.setter
    def versions(self, value):
        self.setattr('versions', value)


class PlayItemList(EntityList):
    _entity_type_ = 'PlayItem' # stupid
    entity_type = 'PlayItem'

    # NOTIMPLEMENTED PlayItem.cut - o2o entitylist_method -------------------------------------------

    @property
    def cutlists(self):
        """
         PlayItem.cutlist / Cutlist.play_items

         * Relationship Type: m2o
         * Primary Join:      PlayItem.cutlist_id > Cutlist.id
         * Back Populates:    play_items """
        return self._fetch_child_links_m2o('Cutlist', 'cutlist_id')

    @property
    def playlists(self):
        """
         PlayItem.playlist / Playlist.play_items

         * Relationship Type: m2o
         * Primary Join:      PlayItem.playlist_id > Playlist.id
         * Back Populates:    play_items """
        return self._fetch_child_links_m2o('Playlist', 'playlist_id')

    @property
    def projects(self):
        """
         PlayItem.project / Project.playitems

         * Relationship Type: m2o
         * Primary Join:      PlayItem.project_id > Project.id
         * Back Populates:    playitems """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def sequences(self):
        """
         PlayItem.sequence / Sequence.playitems

         * Relationship Type: m2o
         * Primary Join:      PlayItem.sequence_id > Sequence.id
         * Back Populates:    playitems """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shots(self):
        """
         PlayItem.shot / Shot.playitems

         * Relationship Type: m2o
         * Primary Join:      PlayItem.shot_id > Shot.id
         * Back Populates:    playitems """
        return self._fetch_child_links_m2o('Shot', 'shot_id')

    @property
    def versions(self):
        """
         PlayItem.version / Version.play_items

         * Relationship Type: m2o
         * Primary Join:      PlayItem.version_id > Version.id
         * Back Populates:    play_items """
        return self._fetch_child_links_m2o('Version', 'version_id')


class PlayItemEntity(Entity):
    _entity_type_ = 'PlayItem' # stupid
    entity_type = 'PlayItem'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def audio(self):
        return self.DATA['audio']

    @audio.setter
    def audio(self, value):
        self.setattr('audio', value)

    @property
    def audio_offset(self):
        return self.DATA['audio_offset']

    @audio_offset.setter
    def audio_offset(self, value):
        self.setattr('audio_offset', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         PlayItem.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      PlayItem.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    # NOTIMPLEMENTED PlayItem.cut - o2o entity_method -------------------------------------------

    @property
    def cut_in(self):
        return self.DATA['cut_in']

    @cut_in.setter
    def cut_in(self, value):
        self.setattr('cut_in', value)

    @property
    def cut_out(self):
        return self.DATA['cut_out']

    @cut_out.setter
    def cut_out(self, value):
        self.setattr('cut_out', value)

    @property
    def cutlist(self):
        """
         PlayItem.cutlist / Cutlist.play_items

         * Relationship Type: m2o
         * Primary Join:      PlayItem.cutlist_id > Cutlist.id
         * Back Populates:    play_items """
        if 'cutlist' not in self.DATA:
            self.DATA['cutlist'] = self.fetch_m2o_single('Cutlist')
        return self.DATA['cutlist']

    @cutlist.setter
    def cutlist(self, value):
        self.setattr('cutlist', value)

    @property
    def cutlist_id(self):
        return self.DATA['cutlist_id']

    @cutlist_id.setter
    def cutlist_id(self, value):
        self.setattr('cutlist_id', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def duration(self):
        return self.DATA['duration']

    @duration.setter
    def duration(self, value):
        self.setattr('duration', value)

    @property
    def edit_in(self):
        return self.DATA['edit_in']

    @edit_in.setter
    def edit_in(self, value):
        self.setattr('edit_in', value)

    @property
    def edit_out(self):
        return self.DATA['edit_out']

    @edit_out.setter
    def edit_out(self, value):
        self.setattr('edit_out', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def link_type(self):
        return self.DATA['link_type']

    @link_type.setter
    def link_type(self, value):
        self.setattr('link_type', value)

    @property
    def order(self):
        return self.DATA['order']

    @order.setter
    def order(self, value):
        self.setattr('order', value)

    @property
    def playlist(self):
        """
         PlayItem.playlist / Playlist.play_items

         * Relationship Type: m2o
         * Primary Join:      PlayItem.playlist_id > Playlist.id
         * Back Populates:    play_items """
        if 'playlist' not in self.DATA:
            self.DATA['playlist'] = self.fetch_m2o_single('Playlist')
        return self.DATA['playlist']

    @playlist.setter
    def playlist(self, value):
        self.setattr('playlist', value)

    @property
    def playlist_id(self):
        return self.DATA['playlist_id']

    @playlist_id.setter
    def playlist_id(self, value):
        self.setattr('playlist_id', value)

    @property
    def project(self):
        """
         PlayItem.project / Project.playitems

         * Relationship Type: m2o
         * Primary Join:      PlayItem.project_id > Project.id
         * Back Populates:    playitems """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def seqname(self):
        return self.DATA['seqname']

    @seqname.setter
    def seqname(self, value):
        self.setattr('seqname', value)

    @property
    def sequence(self):
        """
         PlayItem.sequence / Sequence.playitems

         * Relationship Type: m2o
         * Primary Join:      PlayItem.sequence_id > Sequence.id
         * Back Populates:    playitems """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shot(self):
        """
         PlayItem.shot / Shot.playitems

         * Relationship Type: m2o
         * Primary Join:      PlayItem.shot_id > Shot.id
         * Back Populates:    playitems """
        if 'shot' not in self.DATA:
            self.DATA['shot'] = self.fetch_m2o_single('Shot')
        return self.DATA['shot']

    @shot.setter
    def shot(self, value):
        self.setattr('shot', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def shotname(self):
        return self.DATA['shotname']

    @shotname.setter
    def shotname(self, value):
        self.setattr('shotname', value)

    @property
    def source_in(self):
        return self.DATA['source_in']

    @source_in.setter
    def source_in(self, value):
        self.setattr('source_in', value)

    @property
    def source_out(self):
        return self.DATA['source_out']

    @source_out.setter
    def source_out(self, value):
        self.setattr('source_out', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         PlayItem.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      PlayItem.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def version(self):
        """
         PlayItem.version / Version.play_items

         * Relationship Type: m2o
         * Primary Join:      PlayItem.version_id > Version.id
         * Back Populates:    play_items """
        if 'version' not in self.DATA:
            self.DATA['version'] = self.fetch_m2o_single('Version')
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)

    @property
    def version_id(self):
        return self.DATA['version_id']

    @version_id.setter
    def version_id(self, value):
        self.setattr('version_id', value)


class PlaylistList(EntityList):
    _entity_type_ = 'Playlist' # stupid
    entity_type = 'Playlist'

    @property
    def cut_items(self):
        """
         Playlist.cut_items / CutItem.playlist

         * Relationship Type: o2m
         * Primary Join:      Playlist.id > CutItem.playlist_id
         * Back Populates:    playlist """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CutItem',
		    relation_column = 'playlist_id',
		    backref_attr_on_parent = 'cut_items'
        ).RESULT # type: CutItemList

    # NOTIMPLEMENTED Playlist.cutlist - o2o entitylist_method -------------------------------------------

    @property
    def play_items(self):
        """
         Playlist.play_items / PlayItem.playlist

         * Relationship Type: o2m
         * Primary Join:      Playlist.id > PlayItem.playlist_id
         * Back Populates:    playlist """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'PlayItem',
		    relation_column = 'playlist_id',
		    backref_attr_on_parent = 'play_items'
        ).RESULT # type: PlayItemList

    @property
    def projects(self):
        """
         Playlist.project / Project.playlists

         * Relationship Type: m2o
         * Primary Join:      Playlist.project_id > Project.id
         * Back Populates:    playlists """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def sequences(self):
        """
         Playlist.sequences / Sequence.playlists

         * Relationship Type: m2m
         * Primary Join:      Playlist.id > Sequence.playlists
         * Back Populates:    playlists """
        x = self._fetch_many_to_many(other_type='Sequence',
                                     here_backref='sequences',
                                     there_backref='playlists',
                                     jointable='x_Sequence_Playlist')
        return x

    @property
    def shots(self):
        """
         Playlist.shots / Shot.playlists

         * Relationship Type: m2m
         * Primary Join:      Playlist.id > Shot.playlists
         * Back Populates:    playlists """
        x = self._fetch_many_to_many(other_type='Shot',
                                     here_backref='shots',
                                     there_backref='playlists',
                                     jointable='x_Shot_Playlist')
        return x

    @property
    def versions(self):
        """
         Playlist.versions / Version.playlists

         * Relationship Type: m2m
         * Primary Join:      Playlist.id > Version.playlists
         * Back Populates:    playlists """
        x = self._fetch_many_to_many(other_type='Version',
                                     here_backref='versions',
                                     there_backref='playlists',
                                     jointable='x_Version_Playlist')
        return x


class PlaylistEntity(Entity):
    _entity_type_ = 'Playlist' # stupid
    entity_type = 'Playlist'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Playlist.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Playlist.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def cut_items(self):
        """
         Playlist.cut_items / CutItem.playlist

         * Relationship Type: o2m
         * Primary Join:      Playlist.id > CutItem.playlist_id
         * Back Populates:    playlist """
        if 'cut_items' not in self.DATA:
            x = self._fetch_one_to_many('CutItem',
                                     relation_column='playlist_id',
                                     backref_attr_on_parent='cut_items')
            self.DATA['cut_items'] = x
        return self.DATA['cut_items']

    @cut_items.setter
    def cut_items(self, value):
        self.setattr('cut_items', value)

    # NOTIMPLEMENTED Playlist.cutlist - o2o entity_method -------------------------------------------

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def duration(self):
        return self.DATA['duration']

    @duration.setter
    def duration(self, value):
        self.setattr('duration', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def play_items(self):
        """
         Playlist.play_items / PlayItem.playlist

         * Relationship Type: o2m
         * Primary Join:      Playlist.id > PlayItem.playlist_id
         * Back Populates:    playlist """
        if 'play_items' not in self.DATA:
            x = self._fetch_one_to_many('PlayItem',
                                     relation_column='playlist_id',
                                     backref_attr_on_parent='play_items')
            self.DATA['play_items'] = x
        return self.DATA['play_items']

    @play_items.setter
    def play_items(self, value):
        self.setattr('play_items', value)

    @property
    def playlist_type(self):
        return self.DATA['playlist_type']

    @playlist_type.setter
    def playlist_type(self, value):
        self.setattr('playlist_type', value)

    @property
    def project(self):
        """
         Playlist.project / Project.playlists

         * Relationship Type: m2o
         * Primary Join:      Playlist.project_id > Project.id
         * Back Populates:    playlists """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def sequences(self):
        """
         Playlist.sequences / Sequence.playlists

         * Relationship Type: m2m
         * Primary Join:      Playlist.id > Sequence.playlists
         * Back Populates:    playlists """
        if 'sequences' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Sequence',
                                         here_backref='sequences',
                                         there_backref='playlists',
                                         jointable='x_Sequence_Playlist')
            self.DATA['sequences'] = x
        return self.DATA['sequences']

    @sequences.setter
    def sequences(self, value):
        self.setattr('sequences', value)

    @property
    def shots(self):
        """
         Playlist.shots / Shot.playlists

         * Relationship Type: m2m
         * Primary Join:      Playlist.id > Shot.playlists
         * Back Populates:    playlists """
        if 'shots' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Shot',
                                         here_backref='shots',
                                         there_backref='playlists',
                                         jointable='x_Shot_Playlist')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Playlist.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Playlist.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def versions(self):
        """
         Playlist.versions / Version.playlists

         * Relationship Type: m2m
         * Primary Join:      Playlist.id > Version.playlists
         * Back Populates:    playlists """
        if 'versions' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Version',
                                         here_backref='versions',
                                         there_backref='playlists',
                                         jointable='x_Version_Playlist')
            self.DATA['versions'] = x
        return self.DATA['versions']

    @versions.setter
    def versions(self, value):
        self.setattr('versions', value)


class PositionList(EntityList):
    _entity_type_ = 'Position' # stupid
    entity_type = 'Position'

    @property
    def departments(self):
        """
         Position.department / Department.positions

         * Relationship Type: m2o
         * Primary Join:      Position.department_id > Department.id
         * Back Populates:    positions """
        return self._fetch_child_links_m2o('Department', 'department_id')

    @property
    def projects(self):
        """
         Position.project / Project.positions

         * Relationship Type: m2o
         * Primary Join:      Position.project_id > Project.id
         * Back Populates:    positions """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def roles(self):
        """
         Position.role / Role.positions

         * Relationship Type: m2o
         * Primary Join:      Position.role_id > Role.id
         * Back Populates:    positions """
        return self._fetch_child_links_m2o('Role', 'role_id')

    @property
    def users(self):
        """
         Position.user / User.positions

         * Relationship Type: m2o
         * Primary Join:      Position.user_id > User.id
         * Back Populates:    positions """
        return self._fetch_child_links_m2o('User', 'user_id')


class PositionEntity(Entity):
    _entity_type_ = 'Position' # stupid
    entity_type = 'Position'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Position.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Position.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def department(self):
        """
         Position.department / Department.positions

         * Relationship Type: m2o
         * Primary Join:      Position.department_id > Department.id
         * Back Populates:    positions """
        if 'department' not in self.DATA:
            self.DATA['department'] = self.fetch_m2o_single('Department')
        return self.DATA['department']

    @department.setter
    def department(self, value):
        self.setattr('department', value)

    @property
    def department_id(self):
        return self.DATA['department_id']

    @department_id.setter
    def department_id(self, value):
        self.setattr('department_id', value)

    @property
    def department_placeholder(self):
        return self.DATA['department_placeholder']

    @department_placeholder.setter
    def department_placeholder(self, value):
        self.setattr('department_placeholder', value)

    @property
    def departmentname(self):
        return self.DATA['departmentname']

    @departmentname.setter
    def departmentname(self, value):
        self.setattr('departmentname', value)

    @property
    def employment_type(self):
        return self.DATA['employment_type']

    @employment_type.setter
    def employment_type(self, value):
        self.setattr('employment_type', value)

    @property
    def end_date(self):
        return self.DATA['end_date']

    @end_date.setter
    def end_date(self, value):
        self.setattr('end_date', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def location_override(self):
        return self.DATA['location_override']

    @location_override.setter
    def location_override(self, value):
        self.setattr('location_override', value)

    @property
    def name_cached(self):
        return self.DATA['name_cached']

    @name_cached.setter
    def name_cached(self, value):
        self.setattr('name_cached', value)

    @property
    def name_override(self):
        return self.DATA['name_override']

    @name_override.setter
    def name_override(self, value):
        self.setattr('name_override', value)

    @property
    def order(self):
        return self.DATA['order']

    @order.setter
    def order(self, value):
        self.setattr('order', value)

    @property
    def primary_position(self):
        return self.DATA['primary_position']

    @primary_position.setter
    def primary_position(self, value):
        self.setattr('primary_position', value)

    @property
    def project(self):
        """
         Position.project / Project.positions

         * Relationship Type: m2o
         * Primary Join:      Position.project_id > Project.id
         * Back Populates:    positions """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def project_placeholder(self):
        return self.DATA['project_placeholder']

    @project_placeholder.setter
    def project_placeholder(self, value):
        self.setattr('project_placeholder', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def responsibility_override(self):
        return self.DATA['responsibility_override']

    @responsibility_override.setter
    def responsibility_override(self, value):
        self.setattr('responsibility_override', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def role(self):
        """
         Position.role / Role.positions

         * Relationship Type: m2o
         * Primary Join:      Position.role_id > Role.id
         * Back Populates:    positions """
        if 'role' not in self.DATA:
            self.DATA['role'] = self.fetch_m2o_single('Role')
        return self.DATA['role']

    @role.setter
    def role(self, value):
        self.setattr('role', value)

    @property
    def role_id(self):
        return self.DATA['role_id']

    @role_id.setter
    def role_id(self, value):
        self.setattr('role_id', value)

    @property
    def role_placeholder(self):
        return self.DATA['role_placeholder']

    @role_placeholder.setter
    def role_placeholder(self, value):
        self.setattr('role_placeholder', value)

    @property
    def rolename(self):
        return self.DATA['rolename']

    @rolename.setter
    def rolename(self, value):
        self.setattr('rolename', value)

    @property
    def start_date(self):
        return self.DATA['start_date']

    @start_date.setter
    def start_date(self, value):
        self.setattr('start_date', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def sync_status(self):
        return self.DATA['sync_status']

    @sync_status.setter
    def sync_status(self, value):
        self.setattr('sync_status', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Position.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Position.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user(self):
        """
         Position.user / User.positions

         * Relationship Type: m2o
         * Primary Join:      Position.user_id > User.id
         * Back Populates:    positions """
        if 'user' not in self.DATA:
            self.DATA['user'] = self.fetch_m2o_single('User')
        return self.DATA['user']

    @user.setter
    def user(self, value):
        self.setattr('user', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)

    @property
    def user_placeholder(self):
        return self.DATA['user_placeholder']

    @user_placeholder.setter
    def user_placeholder(self, value):
        self.setattr('user_placeholder', value)

    @property
    def username(self):
        return self.DATA['username']

    @username.setter
    def username(self, value):
        self.setattr('username', value)

    @property
    def workload(self):
        return self.DATA['workload']

    @workload.setter
    def workload(self, value):
        self.setattr('workload', value)


class ProcessedEventList(EntityList):
    _entity_type_ = 'ProcessedEvent' # stupid
    entity_type = 'ProcessedEvent'


class ProcessedEventEntity(Entity):
    _entity_type_ = 'ProcessedEvent' # stupid
    entity_type = 'ProcessedEvent'

    @property
    def action(self):
        return self.DATA['action']

    @action.setter
    def action(self, value):
        self.setattr('action', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         ProcessedEvent.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ProcessedEvent.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def entity_id(self):
        return self.DATA['entity_id']

    @entity_id.setter
    def entity_id(self, value):
        self.setattr('entity_id', value)

    @property
    def entity_type(self):
        return self.DATA['entity_type']

    @entity_type.setter
    def entity_type(self, value):
        self.setattr('entity_type', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def reason(self):
        return self.DATA['reason']

    @reason.setter
    def reason(self, value):
        self.setattr('reason', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         ProcessedEvent.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ProcessedEvent.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class ProjectList(EntityList, _TaskMixin):
    _entity_type_ = 'Project' # stupid
    entity_type = 'Project'

    @property
    def assetfiles(self):
        """
         Project.assetfiles / Assetfile.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Assetfile.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Assetfile',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'assetfiles'
        ).RESULT # type: AssetfileList

    @property
    def assets(self):
        """
         Project.assets / Asset.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Asset.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Asset',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'assets'
        ).RESULT # type: AssetList

    @property
    def columnschemas(self):
        """
         Project.columnschemas / ColumnSchema.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > ColumnSchema.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'ColumnSchema',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'columnschemas'
        ).RESULT # type: ColumnSchemaList

    @property
    def customcolumns(self):
        """
         Project.customcolumns / CustomColumn.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > CustomColumn.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CustomColumn',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'customcolumns'
        ).RESULT # type: CustomColumnList

    @property
    def cutitems(self):
        """
         Project.cutitems / CutItem.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > CutItem.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CutItem',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'cutitems'
        ).RESULT # type: CutItemList

    @property
    def cutlists(self):
        """
         Project.cutlists / Cutlist.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Cutlist.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Cutlist',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'cutlists'
        ).RESULT # type: CutlistList

    @property
    def dconfig(self):
        """
         Project.dconfig / Config.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Config.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Config',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'dconfig'
        ).RESULT # type: ConfigList

    @property
    def medias(self):
        """
         Project.medias / Media.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Media.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Media',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'medias'
        ).RESULT # type: MediaList

    @property
    def movies(self):
        """
         Project.movies / Movie.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Movie.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Movie',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'movies'
        ).RESULT # type: MovieList

    @property
    def notes(self):
        """
         Project.notes / Note.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Note.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Note',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'notes'
        ).RESULT # type: NoteList

    @property
    def playitems(self):
        """
         Project.playitems / PlayItem.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > PlayItem.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'PlayItem',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'playitems'
        ).RESULT # type: PlayItemList

    @property
    def playlists(self):
        """
         Project.playlists / Playlist.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Playlist.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Playlist',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'playlists'
        ).RESULT # type: PlaylistList

    @property
    def positions(self):
        """
         Project.positions / Position.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Position.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Position',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'positions'
        ).RESULT # type: PositionList

    @property
    def project_costs(self):
        """
         Project.project_costs / ProjectCost.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > ProjectCost.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'ProjectCost',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'project_costs'
        ).RESULT # type: ProjectCostList

    @property
    def projectfiles(self):
        """
         Project.projectfiles / ProjectFile.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > ProjectFile.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'ProjectFile',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'projectfiles'
        ).RESULT # type: ProjectFileList

    @property
    def publishevents(self):
        """
         Project.publishevents / PublishEvent.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > PublishEvent.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'PublishEvent',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'publishevents'
        ).RESULT # type: PublishEventList

    @property
    def scenes(self):
        """
         Project.scenes / Scene.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Scene.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Scene',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'scenes'
        ).RESULT # type: SceneList

    @property
    def schemacolumndefaults(self):
        """
         Project.schemacolumndefaults / SchemaColumnDefault.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > SchemaColumnDefault.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'SchemaColumnDefault',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'schemacolumndefaults'
        ).RESULT # type: SchemaColumnDefaultList

    @property
    def sequences(self):
        """
         Project.sequences / Sequence.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Sequence.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Sequence',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'sequences'
        ).RESULT # type: SequenceList

    @property
    def services(self):
        """
         Project.services / ProjectService.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > ProjectService.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'ProjectService',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'services'
        ).RESULT # type: ProjectServiceList

    @property
    def shotgroups(self):
        """
         Project.shotgroups / Shotgroup.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Shotgroup.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Shotgroup',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'shotgroups'
        ).RESULT # type: ShotgroupList

    @property
    def shots(self):
        """
         Project.shots / Shot.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Shot.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Shot',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'shots'
        ).RESULT # type: ShotList

    @property
    def slates(self):
        """
         Project.slates / Slate.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Slate.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Slate',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'slates'
        ).RESULT # type: SlateList

    @property
    def smlightsetups(self):
        """
         Project.smlightsetups / SmLightSetup.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > SmLightSetup.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'SmLightSetup',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'smlightsetups'
        ).RESULT # type: SmLightSetupList

    @property
    def stuffs(self):
        """
         Project.stuffs / Stuff.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Stuff.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Stuff',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'stuffs'
        ).RESULT # type: StuffList

    @property
    def takes(self):
        """
         Project.takes / Take.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Take.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Take',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'takes'
        ).RESULT # type: TakeList

    @property
    def taskgroups(self):
        """
         Project.taskgroups / TaskGroup.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > TaskGroup.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'TaskGroup',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'taskgroups'
        ).RESULT # type: TaskGroupList

    @property
    def tasks(self):
        """
         Project.tasks / Task.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Task.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Task',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'tasks'
        ).RESULT # type: TaskList

    @property
    def taskworks(self):
        """
         Project.taskworks / TaskWork.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > TaskWork.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'TaskWork',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'taskworks'
        ).RESULT # type: TaskWorkList

    @property
    def versions(self):
        """
         Project.versions / Version.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Version.project_id
         * Back Populates:    project """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Version',
		    relation_column = 'project_id',
		    backref_attr_on_parent = 'versions'
        ).RESULT # type: VersionList


class ProjectEntity(Entity, _TaskMixin):
    _entity_type_ = 'Project' # stupid
    entity_type = 'Project'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def agency(self):
        return self.DATA['agency']

    @agency.setter
    def agency(self, value):
        self.setattr('agency', value)

    @property
    def assetfiles(self):
        """
         Project.assetfiles / Assetfile.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Assetfile.project_id
         * Back Populates:    project """
        if 'assetfiles' not in self.DATA:
            x = self._fetch_one_to_many('Assetfile',
                                     relation_column='project_id',
                                     backref_attr_on_parent='assetfiles')
            self.DATA['assetfiles'] = x
        return self.DATA['assetfiles']

    @assetfiles.setter
    def assetfiles(self, value):
        self.setattr('assetfiles', value)

    @property
    def assets(self):
        """
         Project.assets / Asset.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Asset.project_id
         * Back Populates:    project """
        if 'assets' not in self.DATA:
            x = self._fetch_one_to_many('Asset',
                                     relation_column='project_id',
                                     backref_attr_on_parent='assets')
            self.DATA['assets'] = x
        return self.DATA['assets']

    @assets.setter
    def assets(self, value):
        self.setattr('assets', value)

    @property
    def brand(self):
        return self.DATA['brand']

    @brand.setter
    def brand(self, value):
        self.setattr('brand', value)

    @property
    def campaign(self):
        return self.DATA['campaign']

    @campaign.setter
    def campaign(self, value):
        self.setattr('campaign', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def columnschemas(self):
        """
         Project.columnschemas / ColumnSchema.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > ColumnSchema.project_id
         * Back Populates:    project """
        if 'columnschemas' not in self.DATA:
            x = self._fetch_one_to_many('ColumnSchema',
                                     relation_column='project_id',
                                     backref_attr_on_parent='columnschemas')
            self.DATA['columnschemas'] = x
        return self.DATA['columnschemas']

    @columnschemas.setter
    def columnschemas(self, value):
        self.setattr('columnschemas', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Project.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Project.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def customcolumns(self):
        """
         Project.customcolumns / CustomColumn.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > CustomColumn.project_id
         * Back Populates:    project """
        if 'customcolumns' not in self.DATA:
            x = self._fetch_one_to_many('CustomColumn',
                                     relation_column='project_id',
                                     backref_attr_on_parent='customcolumns')
            self.DATA['customcolumns'] = x
        return self.DATA['customcolumns']

    @customcolumns.setter
    def customcolumns(self, value):
        self.setattr('customcolumns', value)

    @property
    def cutitems(self):
        """
         Project.cutitems / CutItem.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > CutItem.project_id
         * Back Populates:    project """
        if 'cutitems' not in self.DATA:
            x = self._fetch_one_to_many('CutItem',
                                     relation_column='project_id',
                                     backref_attr_on_parent='cutitems')
            self.DATA['cutitems'] = x
        return self.DATA['cutitems']

    @cutitems.setter
    def cutitems(self, value):
        self.setattr('cutitems', value)

    @property
    def cutlists(self):
        """
         Project.cutlists / Cutlist.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Cutlist.project_id
         * Back Populates:    project """
        if 'cutlists' not in self.DATA:
            x = self._fetch_one_to_many('Cutlist',
                                     relation_column='project_id',
                                     backref_attr_on_parent='cutlists')
            self.DATA['cutlists'] = x
        return self.DATA['cutlists']

    @cutlists.setter
    def cutlists(self, value):
        self.setattr('cutlists', value)

    @property
    def dconfig(self):
        """
         Project.dconfig / Config.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Config.project_id
         * Back Populates:    project """
        if 'dconfig' not in self.DATA:
            x = self._fetch_one_to_many('Config',
                                     relation_column='project_id',
                                     backref_attr_on_parent='dconfig')
            self.DATA['dconfig'] = x
        return self.DATA['dconfig']

    @dconfig.setter
    def dconfig(self, value):
        self.setattr('dconfig', value)

    @property
    def department(self):
        return self.DATA['department']

    @department.setter
    def department(self, value):
        self.setattr('department', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def due_date(self):
        return self.DATA['due_date']

    @due_date.setter
    def due_date(self, value):
        self.setattr('due_date', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def fps(self):
        return self.DATA['fps']

    @fps.setter
    def fps(self, value):
        self.setattr('fps', value)

    @property
    def has_server_folder(self):
        return self.DATA['has_server_folder']

    @has_server_folder.setter
    def has_server_folder(self, value):
        self.setattr('has_server_folder', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def medias(self):
        """
         Project.medias / Media.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Media.project_id
         * Back Populates:    project """
        if 'medias' not in self.DATA:
            x = self._fetch_one_to_many('Media',
                                     relation_column='project_id',
                                     backref_attr_on_parent='medias')
            self.DATA['medias'] = x
        return self.DATA['medias']

    @medias.setter
    def medias(self, value):
        self.setattr('medias', value)

    @property
    def movies(self):
        """
         Project.movies / Movie.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Movie.project_id
         * Back Populates:    project """
        if 'movies' not in self.DATA:
            x = self._fetch_one_to_many('Movie',
                                     relation_column='project_id',
                                     backref_attr_on_parent='movies')
            self.DATA['movies'] = x
        return self.DATA['movies']

    @movies.setter
    def movies(self, value):
        self.setattr('movies', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def notes(self):
        """
         Project.notes / Note.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Note.project_id
         * Back Populates:    project """
        if 'notes' not in self.DATA:
            x = self._fetch_one_to_many('Note',
                                     relation_column='project_id',
                                     backref_attr_on_parent='notes')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def path_movie(self):
        return self.DATA['path_movie']

    @path_movie.setter
    def path_movie(self, value):
        self.setattr('path_movie', value)

    @property
    def path_movie_exists(self):
        return self.DATA['path_movie_exists']

    @path_movie_exists.setter
    def path_movie_exists(self, value):
        self.setattr('path_movie_exists', value)

    @property
    def path_offline(self):
        return self.DATA['path_offline']

    @path_offline.setter
    def path_offline(self, value):
        self.setattr('path_offline', value)

    @property
    def path_online(self):
        return self.DATA['path_online']

    @path_online.setter
    def path_online(self, value):
        self.setattr('path_online', value)

    @property
    def path_root(self):
        return self.DATA['path_root']

    @path_root.setter
    def path_root(self, value):
        self.setattr('path_root', value)

    @property
    def path_root_exists(self):
        return self.DATA['path_root_exists']

    @path_root_exists.setter
    def path_root_exists(self, value):
        self.setattr('path_root_exists', value)

    @property
    def path_template(self):
        return self.DATA['path_template']

    @path_template.setter
    def path_template(self, value):
        self.setattr('path_template', value)

    @property
    def path_unc(self):
        return self.DATA['path_unc']

    @path_unc.setter
    def path_unc(self, value):
        self.setattr('path_unc', value)

    @property
    def pitch(self):
        return self.DATA['pitch']

    @pitch.setter
    def pitch(self, value):
        self.setattr('pitch', value)

    @property
    def playitems(self):
        """
         Project.playitems / PlayItem.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > PlayItem.project_id
         * Back Populates:    project """
        if 'playitems' not in self.DATA:
            x = self._fetch_one_to_many('PlayItem',
                                     relation_column='project_id',
                                     backref_attr_on_parent='playitems')
            self.DATA['playitems'] = x
        return self.DATA['playitems']

    @playitems.setter
    def playitems(self, value):
        self.setattr('playitems', value)

    @property
    def playlists(self):
        """
         Project.playlists / Playlist.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Playlist.project_id
         * Back Populates:    project """
        if 'playlists' not in self.DATA:
            x = self._fetch_one_to_many('Playlist',
                                     relation_column='project_id',
                                     backref_attr_on_parent='playlists')
            self.DATA['playlists'] = x
        return self.DATA['playlists']

    @playlists.setter
    def playlists(self, value):
        self.setattr('playlists', value)

    @property
    def positions(self):
        """
         Project.positions / Position.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Position.project_id
         * Back Populates:    project """
        if 'positions' not in self.DATA:
            x = self._fetch_one_to_many('Position',
                                     relation_column='project_id',
                                     backref_attr_on_parent='positions')
            self.DATA['positions'] = x
        return self.DATA['positions']

    @positions.setter
    def positions(self, value):
        self.setattr('positions', value)

    @property
    def project_costs(self):
        """
         Project.project_costs / ProjectCost.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > ProjectCost.project_id
         * Back Populates:    project """
        if 'project_costs' not in self.DATA:
            x = self._fetch_one_to_many('ProjectCost',
                                     relation_column='project_id',
                                     backref_attr_on_parent='project_costs')
            self.DATA['project_costs'] = x
        return self.DATA['project_costs']

    @project_costs.setter
    def project_costs(self, value):
        self.setattr('project_costs', value)

    @property
    def project_type(self):
        return self.DATA['project_type']

    @project_type.setter
    def project_type(self, value):
        self.setattr('project_type', value)

    @property
    def projectfiles(self):
        """
         Project.projectfiles / ProjectFile.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > ProjectFile.project_id
         * Back Populates:    project """
        if 'projectfiles' not in self.DATA:
            x = self._fetch_one_to_many('ProjectFile',
                                     relation_column='project_id',
                                     backref_attr_on_parent='projectfiles')
            self.DATA['projectfiles'] = x
        return self.DATA['projectfiles']

    @projectfiles.setter
    def projectfiles(self, value):
        self.setattr('projectfiles', value)

    @property
    def properties(self):
        return self.DATA['properties']

    @properties.setter
    def properties(self, value):
        self.setattr('properties', value)

    @property
    def publishevents(self):
        """
         Project.publishevents / PublishEvent.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > PublishEvent.project_id
         * Back Populates:    project """
        if 'publishevents' not in self.DATA:
            x = self._fetch_one_to_many('PublishEvent',
                                     relation_column='project_id',
                                     backref_attr_on_parent='publishevents')
            self.DATA['publishevents'] = x
        return self.DATA['publishevents']

    @publishevents.setter
    def publishevents(self, value):
        self.setattr('publishevents', value)

    @property
    def qshot(self):
        return self.DATA['qshot']

    @qshot.setter
    def qshot(self, value):
        self.setattr('qshot', value)

    @property
    def resolution(self):
        return self.DATA['resolution']

    @resolution.setter
    def resolution(self, value):
        self.setattr('resolution', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def scenes(self):
        """
         Project.scenes / Scene.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Scene.project_id
         * Back Populates:    project """
        if 'scenes' not in self.DATA:
            x = self._fetch_one_to_many('Scene',
                                     relation_column='project_id',
                                     backref_attr_on_parent='scenes')
            self.DATA['scenes'] = x
        return self.DATA['scenes']

    @scenes.setter
    def scenes(self, value):
        self.setattr('scenes', value)

    @property
    def schemacolumndefaults(self):
        """
         Project.schemacolumndefaults / SchemaColumnDefault.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > SchemaColumnDefault.project_id
         * Back Populates:    project """
        if 'schemacolumndefaults' not in self.DATA:
            x = self._fetch_one_to_many('SchemaColumnDefault',
                                     relation_column='project_id',
                                     backref_attr_on_parent='schemacolumndefaults')
            self.DATA['schemacolumndefaults'] = x
        return self.DATA['schemacolumndefaults']

    @schemacolumndefaults.setter
    def schemacolumndefaults(self, value):
        self.setattr('schemacolumndefaults', value)

    @property
    def sequences(self):
        """
         Project.sequences / Sequence.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Sequence.project_id
         * Back Populates:    project """
        if 'sequences' not in self.DATA:
            x = self._fetch_one_to_many('Sequence',
                                     relation_column='project_id',
                                     backref_attr_on_parent='sequences')
            self.DATA['sequences'] = x
        return self.DATA['sequences']

    @sequences.setter
    def sequences(self, value):
        self.setattr('sequences', value)

    @property
    def services(self):
        """
         Project.services / ProjectService.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > ProjectService.project_id
         * Back Populates:    project """
        if 'services' not in self.DATA:
            x = self._fetch_one_to_many('ProjectService',
                                     relation_column='project_id',
                                     backref_attr_on_parent='services')
            self.DATA['services'] = x
        return self.DATA['services']

    @services.setter
    def services(self, value):
        self.setattr('services', value)

    @property
    def shotgroups(self):
        """
         Project.shotgroups / Shotgroup.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Shotgroup.project_id
         * Back Populates:    project """
        if 'shotgroups' not in self.DATA:
            x = self._fetch_one_to_many('Shotgroup',
                                     relation_column='project_id',
                                     backref_attr_on_parent='shotgroups')
            self.DATA['shotgroups'] = x
        return self.DATA['shotgroups']

    @shotgroups.setter
    def shotgroups(self, value):
        self.setattr('shotgroups', value)

    @property
    def shots(self):
        """
         Project.shots / Shot.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Shot.project_id
         * Back Populates:    project """
        if 'shots' not in self.DATA:
            x = self._fetch_one_to_many('Shot',
                                     relation_column='project_id',
                                     backref_attr_on_parent='shots')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def slates(self):
        """
         Project.slates / Slate.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Slate.project_id
         * Back Populates:    project """
        if 'slates' not in self.DATA:
            x = self._fetch_one_to_many('Slate',
                                     relation_column='project_id',
                                     backref_attr_on_parent='slates')
            self.DATA['slates'] = x
        return self.DATA['slates']

    @slates.setter
    def slates(self, value):
        self.setattr('slates', value)

    @property
    def smlightsetups(self):
        """
         Project.smlightsetups / SmLightSetup.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > SmLightSetup.project_id
         * Back Populates:    project """
        if 'smlightsetups' not in self.DATA:
            x = self._fetch_one_to_many('SmLightSetup',
                                     relation_column='project_id',
                                     backref_attr_on_parent='smlightsetups')
            self.DATA['smlightsetups'] = x
        return self.DATA['smlightsetups']

    @smlightsetups.setter
    def smlightsetups(self, value):
        self.setattr('smlightsetups', value)

    @property
    def stage(self):
        return self.DATA['stage']

    @stage.setter
    def stage(self, value):
        self.setattr('stage', value)

    @property
    def start_date(self):
        return self.DATA['start_date']

    @start_date.setter
    def start_date(self, value):
        self.setattr('start_date', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def stuffs(self):
        """
         Project.stuffs / Stuff.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Stuff.project_id
         * Back Populates:    project """
        if 'stuffs' not in self.DATA:
            x = self._fetch_one_to_many('Stuff',
                                     relation_column='project_id',
                                     backref_attr_on_parent='stuffs')
            self.DATA['stuffs'] = x
        return self.DATA['stuffs']

    @stuffs.setter
    def stuffs(self, value):
        self.setattr('stuffs', value)

    @property
    def tag_str(self):
        return self.DATA['tag_str']

    @tag_str.setter
    def tag_str(self, value):
        self.setattr('tag_str', value)

    @property
    def takes(self):
        """
         Project.takes / Take.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Take.project_id
         * Back Populates:    project """
        if 'takes' not in self.DATA:
            x = self._fetch_one_to_many('Take',
                                     relation_column='project_id',
                                     backref_attr_on_parent='takes')
            self.DATA['takes'] = x
        return self.DATA['takes']

    @takes.setter
    def takes(self, value):
        self.setattr('takes', value)

    @property
    def taskgroups(self):
        """
         Project.taskgroups / TaskGroup.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > TaskGroup.project_id
         * Back Populates:    project """
        if 'taskgroups' not in self.DATA:
            x = self._fetch_one_to_many('TaskGroup',
                                     relation_column='project_id',
                                     backref_attr_on_parent='taskgroups')
            self.DATA['taskgroups'] = x
        return self.DATA['taskgroups']

    @taskgroups.setter
    def taskgroups(self, value):
        self.setattr('taskgroups', value)

    @property
    def tasks(self):
        """
         Project.tasks / Task.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Task.project_id
         * Back Populates:    project """
        if 'tasks' not in self.DATA:
            x = self._fetch_one_to_many('Task',
                                     relation_column='project_id',
                                     backref_attr_on_parent='tasks')
            self.DATA['tasks'] = x
        return self.DATA['tasks']

    @tasks.setter
    def tasks(self, value):
        self.setattr('tasks', value)

    @property
    def taskworks(self):
        """
         Project.taskworks / TaskWork.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > TaskWork.project_id
         * Back Populates:    project """
        if 'taskworks' not in self.DATA:
            x = self._fetch_one_to_many('TaskWork',
                                     relation_column='project_id',
                                     backref_attr_on_parent='taskworks')
            self.DATA['taskworks'] = x
        return self.DATA['taskworks']

    @taskworks.setter
    def taskworks(self, value):
        self.setattr('taskworks', value)

    @property
    def tb(self):
        return self.DATA['tb']

    @tb.setter
    def tb(self, value):
        self.setattr('tb', value)

    @property
    def technique(self):
        return self.DATA['technique']

    @technique.setter
    def technique(self, value):
        self.setattr('technique', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Project.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Project.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def url(self):
        return self.DATA['url']

    @url.setter
    def url(self, value):
        self.setattr('url', value)

    @property
    def versions(self):
        """
         Project.versions / Version.project

         * Relationship Type: o2m
         * Primary Join:      Project.id > Version.project_id
         * Back Populates:    project """
        if 'versions' not in self.DATA:
            x = self._fetch_one_to_many('Version',
                                     relation_column='project_id',
                                     backref_attr_on_parent='versions')
            self.DATA['versions'] = x
        return self.DATA['versions']

    @versions.setter
    def versions(self, value):
        self.setattr('versions', value)

    @property
    def year(self):
        return self.DATA['year']

    @year.setter
    def year(self, value):
        self.setattr('year', value)


class ProjectCostList(EntityList):
    _entity_type_ = 'ProjectCost' # stupid
    entity_type = 'ProjectCost'

    @property
    def projects(self):
        """
         ProjectCost.project / Project.project_costs

         * Relationship Type: m2o
         * Primary Join:      ProjectCost.project_id > Project.id
         * Back Populates:    project_costs """
        return self._fetch_child_links_m2o('Project', 'project_id')


class ProjectCostEntity(Entity):
    _entity_type_ = 'ProjectCost' # stupid
    entity_type = 'ProjectCost'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def cost_per_tb(self):
        return self.DATA['cost_per_tb']

    @cost_per_tb.setter
    def cost_per_tb(self, value):
        self.setattr('cost_per_tb', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         ProjectCost.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ProjectCost.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def details(self):
        return self.DATA['details']

    @details.setter
    def details(self, value):
        self.setattr('details', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def project(self):
        """
         ProjectCost.project / Project.project_costs

         * Relationship Type: m2o
         * Primary Join:      ProjectCost.project_id > Project.id
         * Back Populates:    project_costs """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def project_placeholder(self):
        return self.DATA['project_placeholder']

    @project_placeholder.setter
    def project_placeholder(self, value):
        self.setattr('project_placeholder', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def storage_tb(self):
        return self.DATA['storage_tb']

    @storage_tb.setter
    def storage_tb(self, value):
        self.setattr('storage_tb', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def sync_status(self):
        return self.DATA['sync_status']

    @sync_status.setter
    def sync_status(self, value):
        self.setattr('sync_status', value)

    @property
    def total_cost(self):
        return self.DATA['total_cost']

    @total_cost.setter
    def total_cost(self, value):
        self.setattr('total_cost', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         ProjectCost.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ProjectCost.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class ProjectFileList(EntityList):
    _entity_type_ = 'ProjectFile' # stupid
    entity_type = 'ProjectFile'

    @property
    def assets(self):
        """
         ProjectFile.assets / Asset.project_files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > Asset.project_files
         * Back Populates:    project_files """
        x = self._fetch_many_to_many(other_type='Asset',
                                     here_backref='assets',
                                     there_backref='project_files',
                                     jointable='x_Asset_ProjectFile')
        return x

    @property
    def children(self):
        """
         ProjectFile.children / ProjectFile.parents

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > ProjectFile.parents
         * Back Populates:    parents """
        x = self._fetch_many_to_many(other_type='ProjectFile',
                                     here_backref='children',
                                     there_backref='parents',
                                     jointable='x_projectfile_self')
        return x

    @property
    def parents(self):
        """
         ProjectFile.parents / ProjectFile.children

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > ProjectFile.children
         * Back Populates:    children """
        x = self._fetch_many_to_many(other_type='ProjectFile',
                                     here_backref='parents',
                                     there_backref='children',
                                     jointable='x_projectfile_self')
        return x

    @property
    def projects(self):
        """
         ProjectFile.project / Project.projectfiles

         * Relationship Type: m2o
         * Primary Join:      ProjectFile.project_id > Project.id
         * Back Populates:    projectfiles """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def publish_events(self):
        """
         ProjectFile.publish_events / PublishEvent.files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > PublishEvent.files
         * Back Populates:    files """
        x = self._fetch_many_to_many(other_type='PublishEvent',
                                     here_backref='publish_events',
                                     there_backref='files',
                                     jointable='x_PublishEvent_ProjectFile')
        return x

    @property
    def scenes(self):
        """
         ProjectFile.scenes / Scene.project_files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > Scene.project_files
         * Back Populates:    project_files """
        x = self._fetch_many_to_many(other_type='Scene',
                                     here_backref='scenes',
                                     there_backref='project_files',
                                     jointable='x_Scene_ProjectFile')
        return x

    @property
    def sequences(self):
        """
         ProjectFile.sequences / Sequence.project_files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > Sequence.project_files
         * Back Populates:    project_files """
        x = self._fetch_many_to_many(other_type='Sequence',
                                     here_backref='sequences',
                                     there_backref='project_files',
                                     jointable='x_Sequence_ProjectFile')
        return x

    @property
    def shots(self):
        """
         ProjectFile.shots / Shot.project_files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > Shot.project_files
         * Back Populates:    project_files """
        x = self._fetch_many_to_many(other_type='Shot',
                                     here_backref='shots',
                                     there_backref='project_files',
                                     jointable='x_Shot_ProjectFile')
        return x


class ProjectFileEntity(Entity):
    _entity_type_ = 'ProjectFile' # stupid
    entity_type = 'ProjectFile'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def assets(self):
        """
         ProjectFile.assets / Asset.project_files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > Asset.project_files
         * Back Populates:    project_files """
        if 'assets' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Asset',
                                         here_backref='assets',
                                         there_backref='project_files',
                                         jointable='x_Asset_ProjectFile')
            self.DATA['assets'] = x
        return self.DATA['assets']

    @assets.setter
    def assets(self, value):
        self.setattr('assets', value)

    @property
    def audit(self):
        return self.DATA['audit']

    @audit.setter
    def audit(self, value):
        self.setattr('audit', value)

    @property
    def category(self):
        return self.DATA['category']

    @category.setter
    def category(self, value):
        self.setattr('category', value)

    @property
    def children(self):
        """
         ProjectFile.children / ProjectFile.parents

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > ProjectFile.parents
         * Back Populates:    parents """
        if 'children' not in self.DATA:
            x = self._fetch_many_to_many(other_type='ProjectFile',
                                         here_backref='children',
                                         there_backref='parents',
                                         jointable='x_projectfile_self')
            self.DATA['children'] = x
        return self.DATA['children']

    @children.setter
    def children(self, value):
        self.setattr('children', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comments(self):
        return self.DATA['comments']

    @comments.setter
    def comments(self, value):
        self.setattr('comments', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         ProjectFile.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ProjectFile.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def file_created(self):
        return self.DATA['file_created']

    @file_created.setter
    def file_created(self, value):
        self.setattr('file_created', value)

    @property
    def file_exists(self):
        return self.DATA['file_exists']

    @file_exists.setter
    def file_exists(self, value):
        self.setattr('file_exists', value)

    @property
    def file_ext(self):
        return self.DATA['file_ext']

    @file_ext.setter
    def file_ext(self, value):
        self.setattr('file_ext', value)

    @property
    def file_last_seen(self):
        return self.DATA['file_last_seen']

    @file_last_seen.setter
    def file_last_seen(self, value):
        self.setattr('file_last_seen', value)

    @property
    def file_modified(self):
        return self.DATA['file_modified']

    @file_modified.setter
    def file_modified(self, value):
        self.setattr('file_modified', value)

    @property
    def file_name(self):
        return self.DATA['file_name']

    @file_name.setter
    def file_name(self, value):
        self.setattr('file_name', value)

    @property
    def file_size_bytes(self):
        return self.DATA['file_size_bytes']

    @file_size_bytes.setter
    def file_size_bytes(self, value):
        self.setattr('file_size_bytes', value)

    @property
    def file_size_mb(self):
        return self.DATA['file_size_mb']

    @file_size_mb.setter
    def file_size_mb(self, value):
        self.setattr('file_size_mb', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def link_code(self):
        return self.DATA['link_code']

    @link_code.setter
    def link_code(self, value):
        self.setattr('link_code', value)

    @property
    def link_type(self):
        return self.DATA['link_type']

    @link_type.setter
    def link_type(self, value):
        self.setattr('link_type', value)

    @property
    def master(self):
        return self.DATA['master']

    @master.setter
    def master(self, value):
        self.setattr('master', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def parents(self):
        """
         ProjectFile.parents / ProjectFile.children

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > ProjectFile.children
         * Back Populates:    children """
        if 'parents' not in self.DATA:
            x = self._fetch_many_to_many(other_type='ProjectFile',
                                         here_backref='parents',
                                         there_backref='children',
                                         jointable='x_projectfile_self')
            self.DATA['parents'] = x
        return self.DATA['parents']

    @parents.setter
    def parents(self, value):
        self.setattr('parents', value)

    @property
    def path_base(self):
        return self.DATA['path_base']

    @path_base.setter
    def path_base(self, value):
        self.setattr('path_base', value)

    @property
    def project(self):
        """
         ProjectFile.project / Project.projectfiles

         * Relationship Type: m2o
         * Primary Join:      ProjectFile.project_id > Project.id
         * Back Populates:    projectfiles """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def publish_events(self):
        """
         ProjectFile.publish_events / PublishEvent.files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > PublishEvent.files
         * Back Populates:    files """
        if 'publish_events' not in self.DATA:
            x = self._fetch_many_to_many(other_type='PublishEvent',
                                         here_backref='publish_events',
                                         there_backref='files',
                                         jointable='x_PublishEvent_ProjectFile')
            self.DATA['publish_events'] = x
        return self.DATA['publish_events']

    @publish_events.setter
    def publish_events(self, value):
        self.setattr('publish_events', value)

    @property
    def published(self):
        return self.DATA['published']

    @published.setter
    def published(self, value):
        self.setattr('published', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def scenes(self):
        """
         ProjectFile.scenes / Scene.project_files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > Scene.project_files
         * Back Populates:    project_files """
        if 'scenes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Scene',
                                         here_backref='scenes',
                                         there_backref='project_files',
                                         jointable='x_Scene_ProjectFile')
            self.DATA['scenes'] = x
        return self.DATA['scenes']

    @scenes.setter
    def scenes(self, value):
        self.setattr('scenes', value)

    @property
    def sequences(self):
        """
         ProjectFile.sequences / Sequence.project_files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > Sequence.project_files
         * Back Populates:    project_files """
        if 'sequences' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Sequence',
                                         here_backref='sequences',
                                         there_backref='project_files',
                                         jointable='x_Sequence_ProjectFile')
            self.DATA['sequences'] = x
        return self.DATA['sequences']

    @sequences.setter
    def sequences(self, value):
        self.setattr('sequences', value)

    @property
    def shots(self):
        """
         ProjectFile.shots / Shot.project_files

         * Relationship Type: m2m
         * Primary Join:      ProjectFile.id > Shot.project_files
         * Back Populates:    project_files """
        if 'shots' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Shot',
                                         here_backref='shots',
                                         there_backref='project_files',
                                         jointable='x_Shot_ProjectFile')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         ProjectFile.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ProjectFile.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def variation(self):
        return self.DATA['variation']

    @variation.setter
    def variation(self, value):
        self.setattr('variation', value)

    @property
    def version(self):
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)


class ProjectServiceList(EntityList):
    _entity_type_ = 'ProjectService' # stupid
    entity_type = 'ProjectService'

    @property
    def projects(self):
        """
         ProjectService.project / Project.services

         * Relationship Type: m2o
         * Primary Join:      ProjectService.project_id > Project.id
         * Back Populates:    services """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def services(self):
        """
         ProjectService.service / Service.prject_service

         * Relationship Type: m2o
         * Primary Join:      ProjectService.service_id > Service.id
         * Back Populates:    prject_service """
        return self._fetch_child_links_m2o('Service', 'service_id')


class ProjectServiceEntity(Entity):
    _entity_type_ = 'ProjectService' # stupid
    entity_type = 'ProjectService'

    @property
    def _projectname(self):
        return self.DATA['_projectname']

    @_projectname.setter
    def _projectname(self, value):
        self.setattr('_projectname', value)

    @property
    def _servicename(self):
        return self.DATA['_servicename']

    @_servicename.setter
    def _servicename(self, value):
        self.setattr('_servicename', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         ProjectService.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ProjectService.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def groupname(self):
        return self.DATA['groupname']

    @groupname.setter
    def groupname(self, value):
        self.setattr('groupname', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def mail_body(self):
        return self.DATA['mail_body']

    @mail_body.setter
    def mail_body(self, value):
        self.setattr('mail_body', value)

    @property
    def mail_cc(self):
        return self.DATA['mail_cc']

    @mail_cc.setter
    def mail_cc(self, value):
        self.setattr('mail_cc', value)

    @property
    def mail_subject(self):
        return self.DATA['mail_subject']

    @mail_subject.setter
    def mail_subject(self, value):
        self.setattr('mail_subject', value)

    @property
    def mail_support(self):
        return self.DATA['mail_support']

    @mail_support.setter
    def mail_support(self, value):
        self.setattr('mail_support', value)

    @property
    def note(self):
        return self.DATA['note']

    @note.setter
    def note(self, value):
        self.setattr('note', value)

    @property
    def project(self):
        """
         ProjectService.project / Project.services

         * Relationship Type: m2o
         * Primary Join:      ProjectService.project_id > Project.id
         * Back Populates:    services """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_fm(self):
        return self.DATA['project_fm']

    @project_fm.setter
    def project_fm(self, value):
        self.setattr('project_fm', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def service(self):
        """
         ProjectService.service / Service.prject_service

         * Relationship Type: m2o
         * Primary Join:      ProjectService.service_id > Service.id
         * Back Populates:    prject_service """
        if 'service' not in self.DATA:
            self.DATA['service'] = self.fetch_m2o_single('Service')
        return self.DATA['service']

    @service.setter
    def service(self, value):
        self.setattr('service', value)

    @property
    def service_id(self):
        return self.DATA['service_id']

    @service_id.setter
    def service_id(self, value):
        self.setattr('service_id', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def sync_status(self):
        return self.DATA['sync_status']

    @sync_status.setter
    def sync_status(self, value):
        self.setattr('sync_status', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         ProjectService.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      ProjectService.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class PublishEventList(EntityList):
    _entity_type_ = 'PublishEvent' # stupid
    entity_type = 'PublishEvent'

    @property
    def assets(self):
        """
         PublishEvent.assets / Asset.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > Asset.publish_events
         * Back Populates:    publish_events """
        x = self._fetch_many_to_many(other_type='Asset',
                                     here_backref='assets',
                                     there_backref='publish_events',
                                     jointable='x_Asset_PublishEvent')
        return x

    @property
    def files(self):
        """
         PublishEvent.files / ProjectFile.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > ProjectFile.publish_events
         * Back Populates:    publish_events """
        x = self._fetch_many_to_many(other_type='ProjectFile',
                                     here_backref='files',
                                     there_backref='publish_events',
                                     jointable='x_PublishEvent_ProjectFile')
        return x

    @property
    def projects(self):
        """
         PublishEvent.project / Project.publishevents

         * Relationship Type: m2o
         * Primary Join:      PublishEvent.project_id > Project.id
         * Back Populates:    publishevents """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def scenes(self):
        """
         PublishEvent.scenes / Scene.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > Scene.publish_events
         * Back Populates:    publish_events """
        x = self._fetch_many_to_many(other_type='Scene',
                                     here_backref='scenes',
                                     there_backref='publish_events',
                                     jointable='x_Scene_PublishEvent')
        return x

    @property
    def sequences(self):
        """
         PublishEvent.sequences / Sequence.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > Sequence.publish_events
         * Back Populates:    publish_events """
        x = self._fetch_many_to_many(other_type='Sequence',
                                     here_backref='sequences',
                                     there_backref='publish_events',
                                     jointable='x_Sequence_PublishEvent')
        return x

    @property
    def shots(self):
        """
         PublishEvent.shots / Shot.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > Shot.publish_events
         * Back Populates:    publish_events """
        x = self._fetch_many_to_many(other_type='Shot',
                                     here_backref='shots',
                                     there_backref='publish_events',
                                     jointable='x_Shot_PublishEvent')
        return x


class PublishEventEntity(Entity):
    _entity_type_ = 'PublishEvent' # stupid
    entity_type = 'PublishEvent'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def assets(self):
        """
         PublishEvent.assets / Asset.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > Asset.publish_events
         * Back Populates:    publish_events """
        if 'assets' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Asset',
                                         here_backref='assets',
                                         there_backref='publish_events',
                                         jointable='x_Asset_PublishEvent')
            self.DATA['assets'] = x
        return self.DATA['assets']

    @assets.setter
    def assets(self, value):
        self.setattr('assets', value)

    @property
    def audit(self):
        return self.DATA['audit']

    @audit.setter
    def audit(self, value):
        self.setattr('audit', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         PublishEvent.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      PublishEvent.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def filename(self):
        return self.DATA['filename']

    @filename.setter
    def filename(self, value):
        self.setattr('filename', value)

    @property
    def files(self):
        """
         PublishEvent.files / ProjectFile.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > ProjectFile.publish_events
         * Back Populates:    publish_events """
        if 'files' not in self.DATA:
            x = self._fetch_many_to_many(other_type='ProjectFile',
                                         here_backref='files',
                                         there_backref='publish_events',
                                         jointable='x_PublishEvent_ProjectFile')
            self.DATA['files'] = x
        return self.DATA['files']

    @files.setter
    def files(self, value):
        self.setattr('files', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def link_code(self):
        return self.DATA['link_code']

    @link_code.setter
    def link_code(self, value):
        self.setattr('link_code', value)

    @property
    def link_type(self):
        return self.DATA['link_type']

    @link_type.setter
    def link_type(self, value):
        self.setattr('link_type', value)

    @property
    def master(self):
        return self.DATA['master']

    @master.setter
    def master(self, value):
        self.setattr('master', value)

    @property
    def message(self):
        return self.DATA['message']

    @message.setter
    def message(self, value):
        self.setattr('message', value)

    @property
    def path_base(self):
        return self.DATA['path_base']

    @path_base.setter
    def path_base(self, value):
        self.setattr('path_base', value)

    @property
    def path_full(self):
        return self.DATA['path_full']

    @path_full.setter
    def path_full(self, value):
        self.setattr('path_full', value)

    @property
    def project(self):
        """
         PublishEvent.project / Project.publishevents

         * Relationship Type: m2o
         * Primary Join:      PublishEvent.project_id > Project.id
         * Back Populates:    publishevents """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def public(self):
        return self.DATA['public']

    @public.setter
    def public(self, value):
        self.setattr('public', value)

    @property
    def publish(self):
        return self.DATA['publish']

    @publish.setter
    def publish(self, value):
        self.setattr('publish', value)

    @property
    def qshot_version(self):
        return self.DATA['qshot_version']

    @qshot_version.setter
    def qshot_version(self, value):
        self.setattr('qshot_version', value)

    @property
    def release(self):
        return self.DATA['release']

    @release.setter
    def release(self, value):
        self.setattr('release', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def scenes(self):
        """
         PublishEvent.scenes / Scene.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > Scene.publish_events
         * Back Populates:    publish_events """
        if 'scenes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Scene',
                                         here_backref='scenes',
                                         there_backref='publish_events',
                                         jointable='x_Scene_PublishEvent')
            self.DATA['scenes'] = x
        return self.DATA['scenes']

    @scenes.setter
    def scenes(self, value):
        self.setattr('scenes', value)

    @property
    def sequences(self):
        """
         PublishEvent.sequences / Sequence.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > Sequence.publish_events
         * Back Populates:    publish_events """
        if 'sequences' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Sequence',
                                         here_backref='sequences',
                                         there_backref='publish_events',
                                         jointable='x_Sequence_PublishEvent')
            self.DATA['sequences'] = x
        return self.DATA['sequences']

    @sequences.setter
    def sequences(self, value):
        self.setattr('sequences', value)

    @property
    def shots(self):
        """
         PublishEvent.shots / Shot.publish_events

         * Relationship Type: m2m
         * Primary Join:      PublishEvent.id > Shot.publish_events
         * Back Populates:    publish_events """
        if 'shots' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Shot',
                                         here_backref='shots',
                                         there_backref='publish_events',
                                         jointable='x_Shot_PublishEvent')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def snapshot(self):
        return self.DATA['snapshot']

    @snapshot.setter
    def snapshot(self, value):
        self.setattr('snapshot', value)

    @property
    def snapshot_date(self):
        return self.DATA['snapshot_date']

    @snapshot_date.setter
    def snapshot_date(self, value):
        self.setattr('snapshot_date', value)

    @property
    def snapshot_dir(self):
        return self.DATA['snapshot_dir']

    @snapshot_dir.setter
    def snapshot_dir(self, value):
        self.setattr('snapshot_dir', value)

    @property
    def snapshot_file(self):
        return self.DATA['snapshot_file']

    @snapshot_file.setter
    def snapshot_file(self, value):
        self.setattr('snapshot_file', value)

    @property
    def software(self):
        return self.DATA['software']

    @software.setter
    def software(self, value):
        self.setattr('software', value)

    @property
    def sourcefile_date(self):
        return self.DATA['sourcefile_date']

    @sourcefile_date.setter
    def sourcefile_date(self, value):
        self.setattr('sourcefile_date', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         PublishEvent.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      PublishEvent.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def variation(self):
        return self.DATA['variation']

    @variation.setter
    def variation(self, value):
        self.setattr('variation', value)

    @property
    def version(self):
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)


class RenderjobList(EntityList):
    _entity_type_ = 'Renderjob' # stupid
    entity_type = 'Renderjob'

    @property
    def shots(self):
        """
         Renderjob.shot / Shot.renderjobs

         * Relationship Type: m2o
         * Primary Join:      Renderjob.shot_id > Shot.id
         * Back Populates:    renderjobs """
        return self._fetch_child_links_m2o('Shot', 'shot_id')

    @property
    def versions(self):
        """
         Renderjob.version / Version.renderjobs

         * Relationship Type: m2o
         * Primary Join:      Renderjob.version_id > Version.id
         * Back Populates:    renderjobs """
        return self._fetch_child_links_m2o('Version', 'version_id')


class RenderjobEntity(Entity):
    _entity_type_ = 'Renderjob' # stupid
    entity_type = 'Renderjob'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def api(self):
        return self.DATA['api']

    @api.setter
    def api(self, value):
        self.setattr('api', value)

    @property
    def arnold_log(self):
        return self.DATA['arnold_log']

    @arnold_log.setter
    def arnold_log(self, value):
        self.setattr('arnold_log', value)

    @property
    def chunks(self):
        return self.DATA['chunks']

    @chunks.setter
    def chunks(self, value):
        self.setattr('chunks', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def complete(self):
        return self.DATA['complete']

    @complete.setter
    def complete(self, value):
        self.setattr('complete', value)

    @property
    def cpu_use(self):
        return self.DATA['cpu_use']

    @cpu_use.setter
    def cpu_use(self, value):
        self.setattr('cpu_use', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Renderjob.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Renderjob.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def deleted(self):
        return self.DATA['deleted']

    @deleted.setter
    def deleted(self, value):
        self.setattr('deleted', value)

    @property
    def dirty(self):
        return self.DATA['dirty']

    @dirty.setter
    def dirty(self, value):
        self.setattr('dirty', value)

    @property
    def fucked(self):
        return self.DATA['fucked']

    @fucked.setter
    def fucked(self, value):
        self.setattr('fucked', value)

    @property
    def groups(self):
        return self.DATA['groups']

    @groups.setter
    def groups(self, value):
        self.setattr('groups', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def lastupdate(self):
        return self.DATA['lastupdate']

    @lastupdate.setter
    def lastupdate(self, value):
        self.setattr('lastupdate', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def peak(self):
        return self.DATA['peak']

    @peak.setter
    def peak(self, value):
        self.setattr('peak', value)

    @property
    def priority(self):
        return self.DATA['priority']

    @priority.setter
    def priority(self, value):
        self.setattr('priority', value)

    @property
    def project_done(self):
        return self.DATA['project_done']

    @project_done.setter
    def project_done(self, value):
        self.setattr('project_done', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def rendertype(self):
        return self.DATA['rendertype']

    @rendertype.setter
    def rendertype(self, value):
        self.setattr('rendertype', value)

    @property
    def rendertype_override(self):
        return self.DATA['rendertype_override']

    @rendertype_override.setter
    def rendertype_override(self, value):
        self.setattr('rendertype_override', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def running(self):
        return self.DATA['running']

    @running.setter
    def running(self, value):
        self.setattr('running', value)

    @property
    def shot(self):
        """
         Renderjob.shot / Shot.renderjobs

         * Relationship Type: m2o
         * Primary Join:      Renderjob.shot_id > Shot.id
         * Back Populates:    renderjobs """
        if 'shot' not in self.DATA:
            self.DATA['shot'] = self.fetch_m2o_single('Shot')
        return self.DATA['shot']

    @shot.setter
    def shot(self, value):
        self.setattr('shot', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def status_override(self):
        return self.DATA['status_override']

    @status_override.setter
    def status_override(self, value):
        self.setattr('status_override', value)

    @property
    def timecomplete(self):
        return self.DATA['timecomplete']

    @timecomplete.setter
    def timecomplete(self, value):
        self.setattr('timecomplete', value)

    @property
    def timestart(self):
        return self.DATA['timestart']

    @timestart.setter
    def timestart(self, value):
        self.setattr('timestart', value)

    @property
    def timesubmit(self):
        return self.DATA['timesubmit']

    @timesubmit.setter
    def timesubmit(self, value):
        self.setattr('timesubmit', value)

    @property
    def tm_timecomplete(self):
        return self.DATA['tm_timecomplete']

    @tm_timecomplete.setter
    def tm_timecomplete(self, value):
        self.setattr('tm_timecomplete', value)

    @property
    def tm_timestart(self):
        return self.DATA['tm_timestart']

    @tm_timestart.setter
    def tm_timestart(self, value):
        self.setattr('tm_timestart', value)

    @property
    def tm_timesubmit(self):
        return self.DATA['tm_timesubmit']

    @tm_timesubmit.setter
    def tm_timesubmit(self, value):
        self.setattr('tm_timesubmit', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Renderjob.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Renderjob.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user(self):
        return self.DATA['user']

    @user.setter
    def user(self, value):
        self.setattr('user', value)

    @property
    def version(self):
        """
         Renderjob.version / Version.renderjobs

         * Relationship Type: m2o
         * Primary Join:      Renderjob.version_id > Version.id
         * Back Populates:    renderjobs """
        if 'version' not in self.DATA:
            self.DATA['version'] = self.fetch_m2o_single('Version')
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)

    @property
    def version_id(self):
        return self.DATA['version_id']

    @version_id.setter
    def version_id(self, value):
        self.setattr('version_id', value)

    @property
    def waiting(self):
        return self.DATA['waiting']

    @waiting.setter
    def waiting(self, value):
        self.setattr('waiting', value)


class ReplyList(EntityList):
    _entity_type_ = 'Reply' # stupid
    entity_type = 'Reply'

    @property
    def notes(self):
        """
         Reply.note / Note.replies

         * Relationship Type: m2o
         * Primary Join:      Reply.note_id > Note.id
         * Back Populates:    replies """
        return self._fetch_child_links_m2o('Note', 'note_id')


class ReplyEntity(Entity):
    _entity_type_ = 'Reply' # stupid
    entity_type = 'Reply'

    @property
    def author(self):
        return self.DATA['author']

    @author.setter
    def author(self, value):
        self.setattr('author', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def content(self):
        return self.DATA['content']

    @content.setter
    def content(self, value):
        self.setattr('content', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Reply.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Reply.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def mail_sent(self):
        return self.DATA['mail_sent']

    @mail_sent.setter
    def mail_sent(self, value):
        self.setattr('mail_sent', value)

    @property
    def note(self):
        """
         Reply.note / Note.replies

         * Relationship Type: m2o
         * Primary Join:      Reply.note_id > Note.id
         * Back Populates:    replies """
        if 'note' not in self.DATA:
            self.DATA['note'] = self.fetch_m2o_single('Note')
        return self.DATA['note']

    @note.setter
    def note(self, value):
        self.setattr('note', value)

    @property
    def note_id(self):
        return self.DATA['note_id']

    @note_id.setter
    def note_id(self, value):
        self.setattr('note_id', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Reply.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Reply.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def written_by(self):
        return self.DATA['written_by']

    @written_by.setter
    def written_by(self, value):
        self.setattr('written_by', value)


class RetiredList(EntityList):
    _entity_type_ = 'Retired' # stupid
    entity_type = 'Retired'


class RetiredEntity(Entity):
    _entity_type_ = 'Retired' # stupid
    entity_type = 'Retired'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Retired.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Retired.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def entity_id(self):
        return self.DATA['entity_id']

    @entity_id.setter
    def entity_id(self, value):
        self.setattr('entity_id', value)

    @property
    def entity_type(self):
        return self.DATA['entity_type']

    @entity_type.setter
    def entity_type(self, value):
        self.setattr('entity_type', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def restored(self):
        return self.DATA['restored']

    @restored.setter
    def restored(self, value):
        self.setattr('restored', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Retired.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Retired.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class RoleList(EntityList):
    _entity_type_ = 'Role' # stupid
    entity_type = 'Role'

    @property
    def departments(self):
        """
         Role.department / Department.roles

         * Relationship Type: m2o
         * Primary Join:      Role.department_id > Department.id
         * Back Populates:    roles """
        return self._fetch_child_links_m2o('Department', 'department_id')

    @property
    def positions(self):
        """
         Role.positions / Position.role

         * Relationship Type: o2m
         * Primary Join:      Role.id > Position.role_id
         * Back Populates:    role """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Position',
		    relation_column = 'role_id',
		    backref_attr_on_parent = 'positions'
        ).RESULT # type: PositionList


class RoleEntity(Entity):
    _entity_type_ = 'Role' # stupid
    entity_type = 'Role'

    @property
    def bonus(self):
        return self.DATA['bonus']

    @bonus.setter
    def bonus(self, value):
        self.setattr('bonus', value)

    @property
    def category(self):
        return self.DATA['category']

    @category.setter
    def category(self, value):
        self.setattr('category', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def cost_day(self):
        return self.DATA['cost_day']

    @cost_day.setter
    def cost_day(self, value):
        self.setattr('cost_day', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Role.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Role.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def department(self):
        """
         Role.department / Department.roles

         * Relationship Type: m2o
         * Primary Join:      Role.department_id > Department.id
         * Back Populates:    roles """
        if 'department' not in self.DATA:
            self.DATA['department'] = self.fetch_m2o_single('Department')
        return self.DATA['department']

    @department.setter
    def department(self, value):
        self.setattr('department', value)

    @property
    def department_id(self):
        return self.DATA['department_id']

    @department_id.setter
    def department_id(self, value):
        self.setattr('department_id', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def label_en(self):
        return self.DATA['label_en']

    @label_en.setter
    def label_en(self, value):
        self.setattr('label_en', value)

    @property
    def label_no(self):
        return self.DATA['label_no']

    @label_no.setter
    def label_no(self, value):
        self.setattr('label_no', value)

    @property
    def location(self):
        return self.DATA['location']

    @location.setter
    def location(self, value):
        self.setattr('location', value)

    @property
    def order(self):
        return self.DATA['order']

    @order.setter
    def order(self, value):
        self.setattr('order', value)

    @property
    def positions(self):
        """
         Role.positions / Position.role

         * Relationship Type: o2m
         * Primary Join:      Role.id > Position.role_id
         * Back Populates:    role """
        if 'positions' not in self.DATA:
            x = self._fetch_one_to_many('Position',
                                     relation_column='role_id',
                                     backref_attr_on_parent='positions')
            self.DATA['positions'] = x
        return self.DATA['positions']

    @positions.setter
    def positions(self, value):
        self.setattr('positions', value)

    @property
    def requirements(self):
        return self.DATA['requirements']

    @requirements.setter
    def requirements(self, value):
        self.setattr('requirements', value)

    @property
    def responsibility(self):
        return self.DATA['responsibility']

    @responsibility.setter
    def responsibility(self, value):
        self.setattr('responsibility', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def sync_status(self):
        return self.DATA['sync_status']

    @sync_status.setter
    def sync_status(self, value):
        self.setattr('sync_status', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Role.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Role.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class SceneList(EntityList, _TaskMixin):
    _entity_type_ = 'Scene' # stupid
    entity_type = 'Scene'

    @property
    def assets(self):
        """
         Scene.assets / Asset.scenes

         * Relationship Type: m2m
         * Primary Join:      Scene.id > Asset.scenes
         * Back Populates:    scenes """
        x = self._fetch_many_to_many(other_type='Asset',
                                     here_backref='assets',
                                     there_backref='scenes',
                                     jointable='x_Scene_Asset')
        return x

    @property
    def notes(self):
        """
         Scene.notes / Note.scenes

         * Relationship Type: m2m
         * Primary Join:      Scene.id > Note.scenes
         * Back Populates:    scenes """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='scenes',
                                     jointable='x_Note_Scene')
        return x

    @property
    def projects(self):
        """
         Scene.project / Project.scenes

         * Relationship Type: m2o
         * Primary Join:      Scene.project_id > Project.id
         * Back Populates:    scenes """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def project_files(self):
        """
         Scene.project_files / ProjectFile.scenes

         * Relationship Type: m2m
         * Primary Join:      Scene.id > ProjectFile.scenes
         * Back Populates:    scenes """
        x = self._fetch_many_to_many(other_type='ProjectFile',
                                     here_backref='project_files',
                                     there_backref='scenes',
                                     jointable='x_Scene_ProjectFile')
        return x

    @property
    def publish_events(self):
        """
         Scene.publish_events / PublishEvent.scenes

         * Relationship Type: m2m
         * Primary Join:      Scene.id > PublishEvent.scenes
         * Back Populates:    scenes """
        x = self._fetch_many_to_many(other_type='PublishEvent',
                                     here_backref='publish_events',
                                     there_backref='scenes',
                                     jointable='x_Scene_PublishEvent')
        return x

    @property
    def sequences(self):
        """
         Scene.sequence / Sequence.scenes

         * Relationship Type: m2o
         * Primary Join:      Scene.sequence_id > Sequence.id
         * Back Populates:    scenes """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shots(self):
        """
         Scene.shots / Shot.scene

         * Relationship Type: o2m
         * Primary Join:      Scene.id > Shot.scene_id
         * Back Populates:    scene """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Shot',
		    relation_column = 'scene_id',
		    backref_attr_on_parent = 'shots'
        ).RESULT # type: ShotList

    @property
    def tasks(self):
        """
         Scene.tasks / Task.scene

         * Relationship Type: o2m
         * Primary Join:      Scene.id > Task.scene_id
         * Back Populates:    scene """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Task',
		    relation_column = 'scene_id',
		    backref_attr_on_parent = 'tasks'
        ).RESULT # type: TaskList


class SceneEntity(Entity, _TaskMixin):
    _entity_type_ = 'Scene' # stupid
    entity_type = 'Scene'

    @property
    def assets(self):
        """
         Scene.assets / Asset.scenes

         * Relationship Type: m2m
         * Primary Join:      Scene.id > Asset.scenes
         * Back Populates:    scenes """
        if 'assets' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Asset',
                                         here_backref='assets',
                                         there_backref='scenes',
                                         jointable='x_Scene_Asset')
            self.DATA['assets'] = x
        return self.DATA['assets']

    @assets.setter
    def assets(self, value):
        self.setattr('assets', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Scene.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Scene.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def notes(self):
        """
         Scene.notes / Note.scenes

         * Relationship Type: m2m
         * Primary Join:      Scene.id > Note.scenes
         * Back Populates:    scenes """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='scenes',
                                         jointable='x_Note_Scene')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def path_base(self):
        return self.DATA['path_base']

    @path_base.setter
    def path_base(self, value):
        self.setattr('path_base', value)

    @property
    def path_root(self):
        return self.DATA['path_root']

    @path_root.setter
    def path_root(self, value):
        self.setattr('path_root', value)

    @property
    def project(self):
        """
         Scene.project / Project.scenes

         * Relationship Type: m2o
         * Primary Join:      Scene.project_id > Project.id
         * Back Populates:    scenes """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_files(self):
        """
         Scene.project_files / ProjectFile.scenes

         * Relationship Type: m2m
         * Primary Join:      Scene.id > ProjectFile.scenes
         * Back Populates:    scenes """
        if 'project_files' not in self.DATA:
            x = self._fetch_many_to_many(other_type='ProjectFile',
                                         here_backref='project_files',
                                         there_backref='scenes',
                                         jointable='x_Scene_ProjectFile')
            self.DATA['project_files'] = x
        return self.DATA['project_files']

    @project_files.setter
    def project_files(self, value):
        self.setattr('project_files', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def publish_events(self):
        """
         Scene.publish_events / PublishEvent.scenes

         * Relationship Type: m2m
         * Primary Join:      Scene.id > PublishEvent.scenes
         * Back Populates:    scenes """
        if 'publish_events' not in self.DATA:
            x = self._fetch_many_to_many(other_type='PublishEvent',
                                         here_backref='publish_events',
                                         there_backref='scenes',
                                         jointable='x_Scene_PublishEvent')
            self.DATA['publish_events'] = x
        return self.DATA['publish_events']

    @publish_events.setter
    def publish_events(self, value):
        self.setattr('publish_events', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def seqname(self):
        return self.DATA['seqname']

    @seqname.setter
    def seqname(self, value):
        self.setattr('seqname', value)

    @property
    def sequence(self):
        """
         Scene.sequence / Sequence.scenes

         * Relationship Type: m2o
         * Primary Join:      Scene.sequence_id > Sequence.id
         * Back Populates:    scenes """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shots(self):
        """
         Scene.shots / Shot.scene

         * Relationship Type: o2m
         * Primary Join:      Scene.id > Shot.scene_id
         * Back Populates:    scene """
        if 'shots' not in self.DATA:
            x = self._fetch_one_to_many('Shot',
                                     relation_column='scene_id',
                                     backref_attr_on_parent='shots')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def tasks(self):
        """
         Scene.tasks / Task.scene

         * Relationship Type: o2m
         * Primary Join:      Scene.id > Task.scene_id
         * Back Populates:    scene """
        if 'tasks' not in self.DATA:
            x = self._fetch_one_to_many('Task',
                                     relation_column='scene_id',
                                     backref_attr_on_parent='tasks')
            self.DATA['tasks'] = x
        return self.DATA['tasks']

    @tasks.setter
    def tasks(self, value):
        self.setattr('tasks', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Scene.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Scene.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class SchemaColumnDefaultList(EntityList):
    _entity_type_ = 'SchemaColumnDefault' # stupid
    entity_type = 'SchemaColumnDefault'

    @property
    def projects(self):
        """
         SchemaColumnDefault.project / Project.schemacolumndefaults

         * Relationship Type: m2o
         * Primary Join:      SchemaColumnDefault.project_id > Project.id
         * Back Populates:    schemacolumndefaults """
        return self._fetch_child_links_m2o('Project', 'project_id')


class SchemaColumnDefaultEntity(Entity):
    _entity_type_ = 'SchemaColumnDefault' # stupid
    entity_type = 'SchemaColumnDefault'

    @property
    def column_name(self):
        return self.DATA['column_name']

    @column_name.setter
    def column_name(self, value):
        self.setattr('column_name', value)

    @property
    def datatype(self):
        return self.DATA['datatype']

    @datatype.setter
    def datatype(self, value):
        self.setattr('datatype', value)

    @property
    def entity_type(self):
        return self.DATA['entity_type']

    @entity_type.setter
    def entity_type(self, value):
        self.setattr('entity_type', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def project(self):
        """
         SchemaColumnDefault.project / Project.schemacolumndefaults

         * Relationship Type: m2o
         * Primary Join:      SchemaColumnDefault.project_id > Project.id
         * Back Populates:    schemacolumndefaults """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def values(self):
        return self.DATA['values']

    @values.setter
    def values(self, value):
        self.setattr('values', value)


class SequenceList(EntityList, _TaskMixin):
    _entity_type_ = 'Sequence' # stupid
    entity_type = 'Sequence'

    # NOTIMPLEMENTED Sequence._thumbnail_data - o2o entitylist_method -------------------------------------------

    @property
    def assets(self):
        """
         Sequence.assets / Asset.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Asset.sequences
         * Back Populates:    sequences """
        x = self._fetch_many_to_many(other_type='Asset',
                                     here_backref='assets',
                                     there_backref='sequences',
                                     jointable='x_Sequence_Asset')
        return x

    @property
    def customcolumns(self):
        """
         Sequence.customcolumns / CustomColumn.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > CustomColumn.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CustomColumn',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'customcolumns'
        ).RESULT # type: CustomColumnList

    @property
    def cutitems(self):
        """
         Sequence.cutitems / CutItem.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > CutItem.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CutItem',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'cutitems'
        ).RESULT # type: CutItemList

    @property
    def cutlists(self):
        """
         Sequence.cutlists / Cutlist.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Cutlist.sequences
         * Back Populates:    sequences """
        x = self._fetch_many_to_many(other_type='Cutlist',
                                     here_backref='cutlists',
                                     there_backref='sequences',
                                     jointable='x_Sequence_Cutlist')
        return x

    @property
    def files(self):
        """
         Sequence.files / Assetfile.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Assetfile.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Assetfile',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'files'
        ).RESULT # type: AssetfileList

    @property
    def movies(self):
        """
         Sequence.movies / Movie.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Movie.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Movie',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'movies'
        ).RESULT # type: MovieList

    @property
    def notes(self):
        """
         Sequence.notes / Note.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Note.sequences
         * Back Populates:    sequences """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='sequences',
                                     jointable='x_Note_Sequence')
        return x

    @property
    def playitems(self):
        """
         Sequence.playitems / PlayItem.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > PlayItem.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'PlayItem',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'playitems'
        ).RESULT # type: PlayItemList

    @property
    def playlists(self):
        """
         Sequence.playlists / Playlist.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Playlist.sequences
         * Back Populates:    sequences """
        x = self._fetch_many_to_many(other_type='Playlist',
                                     here_backref='playlists',
                                     there_backref='sequences',
                                     jointable='x_Sequence_Playlist')
        return x

    @property
    def projects(self):
        """
         Sequence.project / Project.sequences

         * Relationship Type: m2o
         * Primary Join:      Sequence.project_id > Project.id
         * Back Populates:    sequences """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def project_files(self):
        """
         Sequence.project_files / ProjectFile.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > ProjectFile.sequences
         * Back Populates:    sequences """
        x = self._fetch_many_to_many(other_type='ProjectFile',
                                     here_backref='project_files',
                                     there_backref='sequences',
                                     jointable='x_Sequence_ProjectFile')
        return x

    @property
    def publish_events(self):
        """
         Sequence.publish_events / PublishEvent.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > PublishEvent.sequences
         * Back Populates:    sequences """
        x = self._fetch_many_to_many(other_type='PublishEvent',
                                     here_backref='publish_events',
                                     there_backref='sequences',
                                     jointable='x_Sequence_PublishEvent')
        return x

    @property
    def scenes(self):
        """
         Sequence.scenes / Scene.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Scene.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Scene',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'scenes'
        ).RESULT # type: SceneList

    @property
    def shots(self):
        """
         Sequence.shots / Shot.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Shot.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Shot',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'shots'
        ).RESULT # type: ShotList

    @property
    def slates(self):
        """
         Sequence.slates / Slate.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Slate.sequences
         * Back Populates:    sequences """
        x = self._fetch_many_to_many(other_type='Slate',
                                     here_backref='slates',
                                     there_backref='sequences',
                                     jointable='x_Slate_Sequence')
        return x

    @property
    def takes(self):
        """
         Sequence.takes / Take.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Take.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Take',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'takes'
        ).RESULT # type: TakeList

    @property
    def tasks(self):
        """
         Sequence.tasks / Task.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Task.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Task',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'tasks'
        ).RESULT # type: TaskList

    @property
    def versions(self):
        """
         Sequence.versions / Version.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Version.sequence_id
         * Back Populates:    sequence """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Version',
		    relation_column = 'sequence_id',
		    backref_attr_on_parent = 'versions'
        ).RESULT # type: VersionList


class SequenceEntity(Entity, _TaskMixin):
    _entity_type_ = 'Sequence' # stupid
    entity_type = 'Sequence'

    @property
    def _note_count(self):
        return self.DATA['_note_count']

    @_note_count.setter
    def _note_count(self, value):
        self.setattr('_note_count', value)

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    # NOTIMPLEMENTED Sequence._thumbnail_data - o2o entity_method -------------------------------------------

    @property
    def assets(self):
        """
         Sequence.assets / Asset.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Asset.sequences
         * Back Populates:    sequences """
        if 'assets' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Asset',
                                         here_backref='assets',
                                         there_backref='sequences',
                                         jointable='x_Sequence_Asset')
            self.DATA['assets'] = x
        return self.DATA['assets']

    @assets.setter
    def assets(self, value):
        self.setattr('assets', value)

    @property
    def audio(self):
        return self.DATA['audio']

    @audio.setter
    def audio(self, value):
        self.setattr('audio', value)

    @property
    def char_names(self):
        return self.DATA['char_names']

    @char_names.setter
    def char_names(self, value):
        self.setattr('char_names', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Sequence.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Sequence.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def current_step(self):
        return self.DATA['current_step']

    @current_step.setter
    def current_step(self, value):
        self.setattr('current_step', value)

    @property
    def customcolumns(self):
        """
         Sequence.customcolumns / CustomColumn.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > CustomColumn.sequence_id
         * Back Populates:    sequence """
        if 'customcolumns' not in self.DATA:
            x = self._fetch_one_to_many('CustomColumn',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='customcolumns')
            self.DATA['customcolumns'] = x
        return self.DATA['customcolumns']

    @customcolumns.setter
    def customcolumns(self, value):
        self.setattr('customcolumns', value)

    @property
    def cut_duration(self):
        return self.DATA['cut_duration']

    @cut_duration.setter
    def cut_duration(self, value):
        self.setattr('cut_duration', value)

    @property
    def cutitems(self):
        """
         Sequence.cutitems / CutItem.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > CutItem.sequence_id
         * Back Populates:    sequence """
        if 'cutitems' not in self.DATA:
            x = self._fetch_one_to_many('CutItem',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='cutitems')
            self.DATA['cutitems'] = x
        return self.DATA['cutitems']

    @cutitems.setter
    def cutitems(self, value):
        self.setattr('cutitems', value)

    @property
    def cutlists(self):
        """
         Sequence.cutlists / Cutlist.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Cutlist.sequences
         * Back Populates:    sequences """
        if 'cutlists' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Cutlist',
                                         here_backref='cutlists',
                                         there_backref='sequences',
                                         jointable='x_Sequence_Cutlist')
            self.DATA['cutlists'] = x
        return self.DATA['cutlists']

    @cutlists.setter
    def cutlists(self, value):
        self.setattr('cutlists', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def files(self):
        """
         Sequence.files / Assetfile.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Assetfile.sequence_id
         * Back Populates:    sequence """
        if 'files' not in self.DATA:
            x = self._fetch_one_to_many('Assetfile',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='files')
            self.DATA['files'] = x
        return self.DATA['files']

    @files.setter
    def files(self, value):
        self.setattr('files', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def location(self):
        return self.DATA['location']

    @location.setter
    def location(self, value):
        self.setattr('location', value)

    @property
    def movies(self):
        """
         Sequence.movies / Movie.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Movie.sequence_id
         * Back Populates:    sequence """
        if 'movies' not in self.DATA:
            x = self._fetch_one_to_many('Movie',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='movies')
            self.DATA['movies'] = x
        return self.DATA['movies']

    @movies.setter
    def movies(self, value):
        self.setattr('movies', value)

    @property
    def notes(self):
        """
         Sequence.notes / Note.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Note.sequences
         * Back Populates:    sequences """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='sequences',
                                         jointable='x_Note_Sequence')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def playitems(self):
        """
         Sequence.playitems / PlayItem.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > PlayItem.sequence_id
         * Back Populates:    sequence """
        if 'playitems' not in self.DATA:
            x = self._fetch_one_to_many('PlayItem',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='playitems')
            self.DATA['playitems'] = x
        return self.DATA['playitems']

    @playitems.setter
    def playitems(self, value):
        self.setattr('playitems', value)

    @property
    def playlists(self):
        """
         Sequence.playlists / Playlist.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Playlist.sequences
         * Back Populates:    sequences """
        if 'playlists' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Playlist',
                                         here_backref='playlists',
                                         there_backref='sequences',
                                         jointable='x_Sequence_Playlist')
            self.DATA['playlists'] = x
        return self.DATA['playlists']

    @playlists.setter
    def playlists(self, value):
        self.setattr('playlists', value)

    @property
    def production_order(self):
        return self.DATA['production_order']

    @production_order.setter
    def production_order(self, value):
        self.setattr('production_order', value)

    @property
    def project(self):
        """
         Sequence.project / Project.sequences

         * Relationship Type: m2o
         * Primary Join:      Sequence.project_id > Project.id
         * Back Populates:    sequences """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_files(self):
        """
         Sequence.project_files / ProjectFile.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > ProjectFile.sequences
         * Back Populates:    sequences """
        if 'project_files' not in self.DATA:
            x = self._fetch_many_to_many(other_type='ProjectFile',
                                         here_backref='project_files',
                                         there_backref='sequences',
                                         jointable='x_Sequence_ProjectFile')
            self.DATA['project_files'] = x
        return self.DATA['project_files']

    @project_files.setter
    def project_files(self, value):
        self.setattr('project_files', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def publish_events(self):
        """
         Sequence.publish_events / PublishEvent.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > PublishEvent.sequences
         * Back Populates:    sequences """
        if 'publish_events' not in self.DATA:
            x = self._fetch_many_to_many(other_type='PublishEvent',
                                         here_backref='publish_events',
                                         there_backref='sequences',
                                         jointable='x_Sequence_PublishEvent')
            self.DATA['publish_events'] = x
        return self.DATA['publish_events']

    @publish_events.setter
    def publish_events(self, value):
        self.setattr('publish_events', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def scenes(self):
        """
         Sequence.scenes / Scene.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Scene.sequence_id
         * Back Populates:    sequence """
        if 'scenes' not in self.DATA:
            x = self._fetch_one_to_many('Scene',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='scenes')
            self.DATA['scenes'] = x
        return self.DATA['scenes']

    @scenes.setter
    def scenes(self, value):
        self.setattr('scenes', value)

    @property
    def seconds(self):
        return self.DATA['seconds']

    @seconds.setter
    def seconds(self, value):
        self.setattr('seconds', value)

    @property
    def seq_grouping(self):
        return self.DATA['seq_grouping']

    @seq_grouping.setter
    def seq_grouping(self, value):
        self.setattr('seq_grouping', value)

    @property
    def sequence_type(self):
        return self.DATA['sequence_type']

    @sequence_type.setter
    def sequence_type(self, value):
        self.setattr('sequence_type', value)

    @property
    def shot_count(self):
        return self.DATA['shot_count']

    @shot_count.setter
    def shot_count(self, value):
        self.setattr('shot_count', value)

    @property
    def shots(self):
        """
         Sequence.shots / Shot.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Shot.sequence_id
         * Back Populates:    sequence """
        if 'shots' not in self.DATA:
            x = self._fetch_one_to_many('Shot',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='shots')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def slates(self):
        """
         Sequence.slates / Slate.sequences

         * Relationship Type: m2m
         * Primary Join:      Sequence.id > Slate.sequences
         * Back Populates:    sequences """
        if 'slates' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Slate',
                                         here_backref='slates',
                                         there_backref='sequences',
                                         jointable='x_Slate_Sequence')
            self.DATA['slates'] = x
        return self.DATA['slates']

    @slates.setter
    def slates(self, value):
        self.setattr('slates', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def takes(self):
        """
         Sequence.takes / Take.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Take.sequence_id
         * Back Populates:    sequence """
        if 'takes' not in self.DATA:
            x = self._fetch_one_to_many('Take',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='takes')
            self.DATA['takes'] = x
        return self.DATA['takes']

    @takes.setter
    def takes(self, value):
        self.setattr('takes', value)

    @property
    def tasks(self):
        """
         Sequence.tasks / Task.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Task.sequence_id
         * Back Populates:    sequence """
        if 'tasks' not in self.DATA:
            x = self._fetch_one_to_many('Task',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='tasks')
            self.DATA['tasks'] = x
        return self.DATA['tasks']

    @tasks.setter
    def tasks(self, value):
        self.setattr('tasks', value)

    @property
    def time_of_day(self):
        return self.DATA['time_of_day']

    @time_of_day.setter
    def time_of_day(self, value):
        self.setattr('time_of_day', value)

    @property
    def title(self):
        return self.DATA['title']

    @title.setter
    def title(self, value):
        self.setattr('title', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Sequence.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Sequence.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def versions(self):
        """
         Sequence.versions / Version.sequence

         * Relationship Type: o2m
         * Primary Join:      Sequence.id > Version.sequence_id
         * Back Populates:    sequence """
        if 'versions' not in self.DATA:
            x = self._fetch_one_to_many('Version',
                                     relation_column='sequence_id',
                                     backref_attr_on_parent='versions')
            self.DATA['versions'] = x
        return self.DATA['versions']

    @versions.setter
    def versions(self, value):
        self.setattr('versions', value)


class ServiceList(EntityList):
    _entity_type_ = 'Service' # stupid
    entity_type = 'Service'

    @property
    def prject_service(self):
        """
         Service.prject_service / ProjectService.service

         * Relationship Type: o2m
         * Primary Join:      Service.id > ProjectService.service_id
         * Back Populates:    service """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'ProjectService',
		    relation_column = 'service_id',
		    backref_attr_on_parent = 'prject_service'
        ).RESULT # type: ProjectServiceList

    @property
    def user_service(self):
        """
         Service.user_service / UserService.service

         * Relationship Type: o2m
         * Primary Join:      Service.id > UserService.service_id
         * Back Populates:    service """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'UserService',
		    relation_column = 'service_id',
		    backref_attr_on_parent = 'user_service'
        ).RESULT # type: UserServiceList


class ServiceEntity(Entity):
    _entity_type_ = 'Service' # stupid
    entity_type = 'Service'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Service.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Service.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def mail_cc(self):
        return self.DATA['mail_cc']

    @mail_cc.setter
    def mail_cc(self, value):
        self.setattr('mail_cc', value)

    @property
    def mail_subject(self):
        return self.DATA['mail_subject']

    @mail_subject.setter
    def mail_subject(self, value):
        self.setattr('mail_subject', value)

    @property
    def mail_support(self):
        return self.DATA['mail_support']

    @mail_support.setter
    def mail_support(self, value):
        self.setattr('mail_support', value)

    @property
    def order(self):
        return self.DATA['order']

    @order.setter
    def order(self, value):
        self.setattr('order', value)

    @property
    def prject_service(self):
        """
         Service.prject_service / ProjectService.service

         * Relationship Type: o2m
         * Primary Join:      Service.id > ProjectService.service_id
         * Back Populates:    service """
        if 'prject_service' not in self.DATA:
            x = self._fetch_one_to_many('ProjectService',
                                     relation_column='service_id',
                                     backref_attr_on_parent='prject_service')
            self.DATA['prject_service'] = x
        return self.DATA['prject_service']

    @prject_service.setter
    def prject_service(self, value):
        self.setattr('prject_service', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def sync_status(self):
        return self.DATA['sync_status']

    @sync_status.setter
    def sync_status(self, value):
        self.setattr('sync_status', value)

    @property
    def type(self):
        return self.DATA['type']

    @type.setter
    def type(self, value):
        self.setattr('type', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Service.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Service.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user_service(self):
        """
         Service.user_service / UserService.service

         * Relationship Type: o2m
         * Primary Join:      Service.id > UserService.service_id
         * Back Populates:    service """
        if 'user_service' not in self.DATA:
            x = self._fetch_one_to_many('UserService',
                                     relation_column='service_id',
                                     backref_attr_on_parent='user_service')
            self.DATA['user_service'] = x
        return self.DATA['user_service']

    @user_service.setter
    def user_service(self, value):
        self.setattr('user_service', value)


class ShotList(EntityList, _TaskMixin):
    _entity_type_ = 'Shot' # stupid
    entity_type = 'Shot'

    # NOTIMPLEMENTED Shot._thumbnail_data - o2o entitylist_method -------------------------------------------

    @property
    def assets(self):
        """
         Shot.assets / Asset.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Asset.shots
         * Back Populates:    shots """
        x = self._fetch_many_to_many(other_type='Asset',
                                     here_backref='assets',
                                     there_backref='shots',
                                     jointable='x_Shot_Asset')
        return x

    # NOTIMPLEMENTED Shot.audio_file - o2o entitylist_method -------------------------------------------

    @property
    def customcolumns(self):
        """
         Shot.customcolumns / CustomColumn.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > CustomColumn.shot_id
         * Back Populates:    shot """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CustomColumn',
		    relation_column = 'shot_id',
		    backref_attr_on_parent = 'customcolumns'
        ).RESULT # type: CustomColumnList

    @property
    def cutitems(self):
        """
         Shot.cutitems / CutItem.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > CutItem.shot_id
         * Back Populates:    shot """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CutItem',
		    relation_column = 'shot_id',
		    backref_attr_on_parent = 'cutitems'
        ).RESULT # type: CutItemList

    @property
    def cutlists(self):
        """
         Shot.cutlists / Cutlist.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Cutlist.shots
         * Back Populates:    shots """
        x = self._fetch_many_to_many(other_type='Cutlist',
                                     here_backref='cutlists',
                                     there_backref='shots',
                                     jointable='x_Shot_Cutlist')
        return x

    @property
    def files(self):
        """
         Shot.files / Assetfile.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Assetfile.shot_id
         * Back Populates:    shot """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Assetfile',
		    relation_column = 'shot_id',
		    backref_attr_on_parent = 'files'
        ).RESULT # type: AssetfileList

    @property
    def media(self):
        """
         Shot.media / Media.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Media.shot_id
         * Back Populates:    shot """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Media',
		    relation_column = 'shot_id',
		    backref_attr_on_parent = 'media'
        ).RESULT # type: MediaList

    @property
    def movies(self):
        """
         Shot.movies / Movie.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Movie.shot_id
         * Back Populates:    shot """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Movie',
		    relation_column = 'shot_id',
		    backref_attr_on_parent = 'movies'
        ).RESULT # type: MovieList

    @property
    def notes(self):
        """
         Shot.notes / Note.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Note.shots
         * Back Populates:    shots """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='shots',
                                     jointable='x_Note_Shot')
        return x

    @property
    def playitems(self):
        """
         Shot.playitems / PlayItem.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > PlayItem.shot_id
         * Back Populates:    shot """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'PlayItem',
		    relation_column = 'shot_id',
		    backref_attr_on_parent = 'playitems'
        ).RESULT # type: PlayItemList

    @property
    def playlists(self):
        """
         Shot.playlists / Playlist.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Playlist.shots
         * Back Populates:    shots """
        x = self._fetch_many_to_many(other_type='Playlist',
                                     here_backref='playlists',
                                     there_backref='shots',
                                     jointable='x_Shot_Playlist')
        return x

    @property
    def projects(self):
        """
         Shot.project / Project.shots

         * Relationship Type: m2o
         * Primary Join:      Shot.project_id > Project.id
         * Back Populates:    shots """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def project_files(self):
        """
         Shot.project_files / ProjectFile.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > ProjectFile.shots
         * Back Populates:    shots """
        x = self._fetch_many_to_many(other_type='ProjectFile',
                                     here_backref='project_files',
                                     there_backref='shots',
                                     jointable='x_Shot_ProjectFile')
        return x

    @property
    def publish_events(self):
        """
         Shot.publish_events / PublishEvent.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > PublishEvent.shots
         * Back Populates:    shots """
        x = self._fetch_many_to_many(other_type='PublishEvent',
                                     here_backref='publish_events',
                                     there_backref='shots',
                                     jointable='x_Shot_PublishEvent')
        return x

    @property
    def renderjobs(self):
        """
         Shot.renderjobs / Renderjob.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Renderjob.shot_id
         * Back Populates:    shot """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Renderjob',
		    relation_column = 'shot_id',
		    backref_attr_on_parent = 'renderjobs'
        ).RESULT # type: RenderjobList

    @property
    def scenes(self):
        """
         Shot.scene / Scene.shots

         * Relationship Type: m2o
         * Primary Join:      Shot.scene_id > Scene.id
         * Back Populates:    shots """
        return self._fetch_child_links_m2o('Scene', 'scene_id')

    @property
    def sequences(self):
        """
         Shot.sequence / Sequence.shots

         * Relationship Type: m2o
         * Primary Join:      Shot.sequence_id > Sequence.id
         * Back Populates:    shots """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shotgroups(self):
        """
         Shot.shotgroup / Shotgroup.shots

         * Relationship Type: m2o
         * Primary Join:      Shot.shotgroup_id > Shotgroup.id
         * Back Populates:    shots """
        return self._fetch_child_links_m2o('Shotgroup', 'shotgroup_id')

    @property
    def slates(self):
        """
         Shot.slates / Slate.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Slate.shots
         * Back Populates:    shots """
        x = self._fetch_many_to_many(other_type='Slate',
                                     here_backref='slates',
                                     there_backref='shots',
                                     jointable='x_Slate_Shot')
        return x

    @property
    def takes(self):
        """
         Shot.takes / Take.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Take.shots
         * Back Populates:    shots """
        x = self._fetch_many_to_many(other_type='Take',
                                     here_backref='takes',
                                     there_backref='shots',
                                     jointable='x_Shot_Take')
        return x

    @property
    def tasks(self):
        """
         Shot.tasks / Task.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Task.shot_id
         * Back Populates:    shot """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Task',
		    relation_column = 'shot_id',
		    backref_attr_on_parent = 'tasks'
        ).RESULT # type: TaskList

    @property
    def versions(self):
        """
         Shot.versions / Version.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Version.shot_id
         * Back Populates:    shot """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Version',
		    relation_column = 'shot_id',
		    backref_attr_on_parent = 'versions'
        ).RESULT # type: VersionList


class ShotEntity(Entity, _TaskMixin):
    _entity_type_ = 'Shot' # stupid
    entity_type = 'Shot'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    # NOTIMPLEMENTED Shot._thumbnail_data - o2o entity_method -------------------------------------------

    @property
    def assets(self):
        """
         Shot.assets / Asset.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Asset.shots
         * Back Populates:    shots """
        if 'assets' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Asset',
                                         here_backref='assets',
                                         there_backref='shots',
                                         jointable='x_Shot_Asset')
            self.DATA['assets'] = x
        return self.DATA['assets']

    @assets.setter
    def assets(self, value):
        self.setattr('assets', value)

    @property
    def audio(self):
        return self.DATA['audio']

    @audio.setter
    def audio(self, value):
        self.setattr('audio', value)

    # NOTIMPLEMENTED Shot.audio_file - o2o entity_method -------------------------------------------

    @property
    def audio_offset(self):
        return self.DATA['audio_offset']

    @audio_offset.setter
    def audio_offset(self, value):
        self.setattr('audio_offset', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Shot.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Shot.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def customcolumns(self):
        """
         Shot.customcolumns / CustomColumn.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > CustomColumn.shot_id
         * Back Populates:    shot """
        if 'customcolumns' not in self.DATA:
            x = self._fetch_one_to_many('CustomColumn',
                                     relation_column='shot_id',
                                     backref_attr_on_parent='customcolumns')
            self.DATA['customcolumns'] = x
        return self.DATA['customcolumns']

    @customcolumns.setter
    def customcolumns(self, value):
        self.setattr('customcolumns', value)

    @property
    def cut_data(self):
        return self.DATA['cut_data']

    @cut_data.setter
    def cut_data(self, value):
        self.setattr('cut_data', value)

    @property
    def cut_duration(self):
        return self.DATA['cut_duration']

    @cut_duration.setter
    def cut_duration(self, value):
        self.setattr('cut_duration', value)

    @property
    def cut_in(self):
        return self.DATA['cut_in']

    @cut_in.setter
    def cut_in(self, value):
        self.setattr('cut_in', value)

    @property
    def cut_order(self):
        return self.DATA['cut_order']

    @cut_order.setter
    def cut_order(self, value):
        self.setattr('cut_order', value)

    @property
    def cut_out(self):
        return self.DATA['cut_out']

    @cut_out.setter
    def cut_out(self, value):
        self.setattr('cut_out', value)

    @property
    def cutitems(self):
        """
         Shot.cutitems / CutItem.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > CutItem.shot_id
         * Back Populates:    shot """
        if 'cutitems' not in self.DATA:
            x = self._fetch_one_to_many('CutItem',
                                     relation_column='shot_id',
                                     backref_attr_on_parent='cutitems')
            self.DATA['cutitems'] = x
        return self.DATA['cutitems']

    @cutitems.setter
    def cutitems(self, value):
        self.setattr('cutitems', value)

    @property
    def cutlists(self):
        """
         Shot.cutlists / Cutlist.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Cutlist.shots
         * Back Populates:    shots """
        if 'cutlists' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Cutlist',
                                         here_backref='cutlists',
                                         there_backref='shots',
                                         jointable='x_Shot_Cutlist')
            self.DATA['cutlists'] = x
        return self.DATA['cutlists']

    @cutlists.setter
    def cutlists(self, value):
        self.setattr('cutlists', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def dialogue(self):
        return self.DATA['dialogue']

    @dialogue.setter
    def dialogue(self, value):
        self.setattr('dialogue', value)

    @property
    def dialogue_english(self):
        return self.DATA['dialogue_english']

    @dialogue_english.setter
    def dialogue_english(self, value):
        self.setattr('dialogue_english', value)

    @property
    def edit_in(self):
        return self.DATA['edit_in']

    @edit_in.setter
    def edit_in(self, value):
        self.setattr('edit_in', value)

    @property
    def edit_out(self):
        return self.DATA['edit_out']

    @edit_out.setter
    def edit_out(self, value):
        self.setattr('edit_out', value)

    @property
    def files(self):
        """
         Shot.files / Assetfile.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Assetfile.shot_id
         * Back Populates:    shot """
        if 'files' not in self.DATA:
            x = self._fetch_one_to_many('Assetfile',
                                     relation_column='shot_id',
                                     backref_attr_on_parent='files')
            self.DATA['files'] = x
        return self.DATA['files']

    @files.setter
    def files(self, value):
        self.setattr('files', value)

    @property
    def fps(self):
        return self.DATA['fps']

    @fps.setter
    def fps(self, value):
        self.setattr('fps', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def location(self):
        return self.DATA['location']

    @location.setter
    def location(self, value):
        self.setattr('location', value)

    @property
    def media(self):
        """
         Shot.media / Media.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Media.shot_id
         * Back Populates:    shot """
        if 'media' not in self.DATA:
            x = self._fetch_one_to_many('Media',
                                     relation_column='shot_id',
                                     backref_attr_on_parent='media')
            self.DATA['media'] = x
        return self.DATA['media']

    @media.setter
    def media(self, value):
        self.setattr('media', value)

    @property
    def movies(self):
        """
         Shot.movies / Movie.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Movie.shot_id
         * Back Populates:    shot """
        if 'movies' not in self.DATA:
            x = self._fetch_one_to_many('Movie',
                                     relation_column='shot_id',
                                     backref_attr_on_parent='movies')
            self.DATA['movies'] = x
        return self.DATA['movies']

    @movies.setter
    def movies(self, value):
        self.setattr('movies', value)

    @property
    def notes(self):
        """
         Shot.notes / Note.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Note.shots
         * Back Populates:    shots """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='shots',
                                         jointable='x_Note_Shot')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def playitems(self):
        """
         Shot.playitems / PlayItem.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > PlayItem.shot_id
         * Back Populates:    shot """
        if 'playitems' not in self.DATA:
            x = self._fetch_one_to_many('PlayItem',
                                     relation_column='shot_id',
                                     backref_attr_on_parent='playitems')
            self.DATA['playitems'] = x
        return self.DATA['playitems']

    @playitems.setter
    def playitems(self, value):
        self.setattr('playitems', value)

    @property
    def playlists(self):
        """
         Shot.playlists / Playlist.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Playlist.shots
         * Back Populates:    shots """
        if 'playlists' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Playlist',
                                         here_backref='playlists',
                                         there_backref='shots',
                                         jointable='x_Shot_Playlist')
            self.DATA['playlists'] = x
        return self.DATA['playlists']

    @playlists.setter
    def playlists(self, value):
        self.setattr('playlists', value)

    @property
    def priority(self):
        return self.DATA['priority']

    @priority.setter
    def priority(self, value):
        self.setattr('priority', value)

    @property
    def project(self):
        """
         Shot.project / Project.shots

         * Relationship Type: m2o
         * Primary Join:      Shot.project_id > Project.id
         * Back Populates:    shots """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_files(self):
        """
         Shot.project_files / ProjectFile.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > ProjectFile.shots
         * Back Populates:    shots """
        if 'project_files' not in self.DATA:
            x = self._fetch_many_to_many(other_type='ProjectFile',
                                         here_backref='project_files',
                                         there_backref='shots',
                                         jointable='x_Shot_ProjectFile')
            self.DATA['project_files'] = x
        return self.DATA['project_files']

    @project_files.setter
    def project_files(self, value):
        self.setattr('project_files', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def publish_events(self):
        """
         Shot.publish_events / PublishEvent.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > PublishEvent.shots
         * Back Populates:    shots """
        if 'publish_events' not in self.DATA:
            x = self._fetch_many_to_many(other_type='PublishEvent',
                                         here_backref='publish_events',
                                         there_backref='shots',
                                         jointable='x_Shot_PublishEvent')
            self.DATA['publish_events'] = x
        return self.DATA['publish_events']

    @publish_events.setter
    def publish_events(self, value):
        self.setattr('publish_events', value)

    @property
    def renderjobs(self):
        """
         Shot.renderjobs / Renderjob.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Renderjob.shot_id
         * Back Populates:    shot """
        if 'renderjobs' not in self.DATA:
            x = self._fetch_one_to_many('Renderjob',
                                     relation_column='shot_id',
                                     backref_attr_on_parent='renderjobs')
            self.DATA['renderjobs'] = x
        return self.DATA['renderjobs']

    @renderjobs.setter
    def renderjobs(self, value):
        self.setattr('renderjobs', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def rotate(self):
        return self.DATA['rotate']

    @rotate.setter
    def rotate(self, value):
        self.setattr('rotate', value)

    @property
    def scene(self):
        """
         Shot.scene / Scene.shots

         * Relationship Type: m2o
         * Primary Join:      Shot.scene_id > Scene.id
         * Back Populates:    shots """
        if 'scene' not in self.DATA:
            self.DATA['scene'] = self.fetch_m2o_single('Scene')
        return self.DATA['scene']

    @scene.setter
    def scene(self, value):
        self.setattr('scene', value)

    @property
    def scene_id(self):
        return self.DATA['scene_id']

    @scene_id.setter
    def scene_id(self, value):
        self.setattr('scene_id', value)

    @property
    def scenename(self):
        return self.DATA['scenename']

    @scenename.setter
    def scenename(self, value):
        self.setattr('scenename', value)

    @property
    def screenplay(self):
        return self.DATA['screenplay']

    @screenplay.setter
    def screenplay(self, value):
        self.setattr('screenplay', value)

    @property
    def sec_per_day(self):
        return self.DATA['sec_per_day']

    @sec_per_day.setter
    def sec_per_day(self, value):
        self.setattr('sec_per_day', value)

    @property
    def seqname(self):
        return self.DATA['seqname']

    @seqname.setter
    def seqname(self, value):
        self.setattr('seqname', value)

    @property
    def sequence(self):
        """
         Shot.sequence / Sequence.shots

         * Relationship Type: m2o
         * Primary Join:      Shot.sequence_id > Sequence.id
         * Back Populates:    shots """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shotgroup(self):
        """
         Shot.shotgroup / Shotgroup.shots

         * Relationship Type: m2o
         * Primary Join:      Shot.shotgroup_id > Shotgroup.id
         * Back Populates:    shots """
        if 'shotgroup' not in self.DATA:
            self.DATA['shotgroup'] = self.fetch_m2o_single('Shotgroup')
        return self.DATA['shotgroup']

    @shotgroup.setter
    def shotgroup(self, value):
        self.setattr('shotgroup', value)

    @property
    def shotgroup_id(self):
        return self.DATA['shotgroup_id']

    @shotgroup_id.setter
    def shotgroup_id(self, value):
        self.setattr('shotgroup_id', value)

    @property
    def slate_count(self):
        return self.DATA['slate_count']

    @slate_count.setter
    def slate_count(self, value):
        self.setattr('slate_count', value)

    @property
    def slatenames(self):
        return self.DATA['slatenames']

    @slatenames.setter
    def slatenames(self, value):
        self.setattr('slatenames', value)

    @property
    def slates(self):
        """
         Shot.slates / Slate.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Slate.shots
         * Back Populates:    shots """
        if 'slates' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Slate',
                                         here_backref='slates',
                                         there_backref='shots',
                                         jointable='x_Slate_Shot')
            self.DATA['slates'] = x
        return self.DATA['slates']

    @slates.setter
    def slates(self, value):
        self.setattr('slates', value)

    @property
    def sm_anim(self):
        return self.DATA['sm_anim']

    @sm_anim.setter
    def sm_anim(self, value):
        self.setattr('sm_anim', value)

    @property
    def sm_camera(self):
        return self.DATA['sm_camera']

    @sm_camera.setter
    def sm_camera(self, value):
        self.setattr('sm_camera', value)

    @property
    def sm_cameradata(self):
        return self.DATA['sm_cameradata']

    @sm_cameradata.setter
    def sm_cameradata(self, value):
        self.setattr('sm_cameradata', value)

    @property
    def sm_focallength(self):
        return self.DATA['sm_focallength']

    @sm_focallength.setter
    def sm_focallength(self, value):
        self.setattr('sm_focallength', value)

    @property
    def sm_focuspull(self):
        return self.DATA['sm_focuspull']

    @sm_focuspull.setter
    def sm_focuspull(self, value):
        self.setattr('sm_focuspull', value)

    @property
    def sm_framing(self):
        return self.DATA['sm_framing']

    @sm_framing.setter
    def sm_framing(self, value):
        self.setattr('sm_framing', value)

    @property
    def sm_mattepaint(self):
        return self.DATA['sm_mattepaint']

    @sm_mattepaint.setter
    def sm_mattepaint(self, value):
        self.setattr('sm_mattepaint', value)

    @property
    def sm_moco(self):
        return self.DATA['sm_moco']

    @sm_moco.setter
    def sm_moco(self, value):
        self.setattr('sm_moco', value)

    @property
    def sm_notes(self):
        return self.DATA['sm_notes']

    @sm_notes.setter
    def sm_notes(self, value):
        self.setattr('sm_notes', value)

    @property
    def sm_passes(self):
        return self.DATA['sm_passes']

    @sm_passes.setter
    def sm_passes(self, value):
        self.setattr('sm_passes', value)

    @property
    def sm_rig(self):
        return self.DATA['sm_rig']

    @sm_rig.setter
    def sm_rig(self, value):
        self.setattr('sm_rig', value)

    @property
    def sm_set(self):
        return self.DATA['sm_set']

    @sm_set.setter
    def sm_set(self, value):
        self.setattr('sm_set', value)

    @property
    def sm_vfx(self):
        return self.DATA['sm_vfx']

    @sm_vfx.setter
    def sm_vfx(self, value):
        self.setattr('sm_vfx', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def takes(self):
        """
         Shot.takes / Take.shots

         * Relationship Type: m2m
         * Primary Join:      Shot.id > Take.shots
         * Back Populates:    shots """
        if 'takes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Take',
                                         here_backref='takes',
                                         there_backref='shots',
                                         jointable='x_Shot_Take')
            self.DATA['takes'] = x
        return self.DATA['takes']

    @takes.setter
    def takes(self, value):
        self.setattr('takes', value)

    @property
    def tasks(self):
        """
         Shot.tasks / Task.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Task.shot_id
         * Back Populates:    shot """
        if 'tasks' not in self.DATA:
            x = self._fetch_one_to_many('Task',
                                     relation_column='shot_id',
                                     backref_attr_on_parent='tasks')
            self.DATA['tasks'] = x
        return self.DATA['tasks']

    @tasks.setter
    def tasks(self, value):
        self.setattr('tasks', value)

    @property
    def time_of_day(self):
        return self.DATA['time_of_day']

    @time_of_day.setter
    def time_of_day(self, value):
        self.setattr('time_of_day', value)

    @property
    def title(self):
        return self.DATA['title']

    @title.setter
    def title(self, value):
        self.setattr('title', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Shot.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Shot.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def var_groom(self):
        return self.DATA['var_groom']

    @var_groom.setter
    def var_groom(self, value):
        self.setattr('var_groom', value)

    @property
    def var_look(self):
        return self.DATA['var_look']

    @var_look.setter
    def var_look(self, value):
        self.setattr('var_look', value)

    @property
    def versions(self):
        """
         Shot.versions / Version.shot

         * Relationship Type: o2m
         * Primary Join:      Shot.id > Version.shot_id
         * Back Populates:    shot """
        if 'versions' not in self.DATA:
            x = self._fetch_one_to_many('Version',
                                     relation_column='shot_id',
                                     backref_attr_on_parent='versions')
            self.DATA['versions'] = x
        return self.DATA['versions']

    @versions.setter
    def versions(self, value):
        self.setattr('versions', value)

    @property
    def vfx_chromakey(self):
        return self.DATA['vfx_chromakey']

    @vfx_chromakey.setter
    def vfx_chromakey(self, value):
        self.setattr('vfx_chromakey', value)

    @property
    def vfx_mattepainting(self):
        return self.DATA['vfx_mattepainting']

    @vfx_mattepainting.setter
    def vfx_mattepainting(self, value):
        self.setattr('vfx_mattepainting', value)

    @property
    def vfx_rigremoval(self):
        return self.DATA['vfx_rigremoval']

    @vfx_rigremoval.setter
    def vfx_rigremoval(self, value):
        self.setattr('vfx_rigremoval', value)

    @property
    def vfx_roto(self):
        return self.DATA['vfx_roto']

    @vfx_roto.setter
    def vfx_roto(self, value):
        self.setattr('vfx_roto', value)

    @property
    def vfx_setextension(self):
        return self.DATA['vfx_setextension']

    @vfx_setextension.setter
    def vfx_setextension(self, value):
        self.setattr('vfx_setextension', value)

    @property
    def vfx_tracking(self):
        return self.DATA['vfx_tracking']

    @vfx_tracking.setter
    def vfx_tracking(self, value):
        self.setattr('vfx_tracking', value)


class ShotgroupList(EntityList):
    _entity_type_ = 'Shotgroup' # stupid
    entity_type = 'Shotgroup'

    @property
    def projects(self):
        """
         Shotgroup.project / Project.shotgroups

         * Relationship Type: m2o
         * Primary Join:      Shotgroup.project_id > Project.id
         * Back Populates:    shotgroups """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def shots(self):
        """
         Shotgroup.shots / Shot.shotgroup

         * Relationship Type: o2m
         * Primary Join:      Shotgroup.id > Shot.shotgroup_id
         * Back Populates:    shotgroup """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Shot',
		    relation_column = 'shotgroup_id',
		    backref_attr_on_parent = 'shots'
        ).RESULT # type: ShotList


class ShotgroupEntity(Entity):
    _entity_type_ = 'Shotgroup' # stupid
    entity_type = 'Shotgroup'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def count(self):
        return self.DATA['count']

    @count.setter
    def count(self, value):
        self.setattr('count', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Shotgroup.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Shotgroup.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def project(self):
        """
         Shotgroup.project / Project.shotgroups

         * Relationship Type: m2o
         * Primary Join:      Shotgroup.project_id > Project.id
         * Back Populates:    shotgroups """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def shotnames(self):
        return self.DATA['shotnames']

    @shotnames.setter
    def shotnames(self, value):
        self.setattr('shotnames', value)

    @property
    def shots(self):
        """
         Shotgroup.shots / Shot.shotgroup

         * Relationship Type: o2m
         * Primary Join:      Shotgroup.id > Shot.shotgroup_id
         * Back Populates:    shotgroup """
        if 'shots' not in self.DATA:
            x = self._fetch_one_to_many('Shot',
                                     relation_column='shotgroup_id',
                                     backref_attr_on_parent='shots')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Shotgroup.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Shotgroup.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class SkattefunnList(EntityList):
    _entity_type_ = 'Skattefunn' # stupid
    entity_type = 'Skattefunn'


class SkattefunnEntity(Entity):
    _entity_type_ = 'Skattefunn' # stupid
    entity_type = 'Skattefunn'

    @property
    def ac_category(self):
        return self.DATA['ac_category']

    @ac_category.setter
    def ac_category(self, value):
        self.setattr('ac_category', value)

    @property
    def ac_id(self):
        return self.DATA['ac_id']

    @ac_id.setter
    def ac_id(self, value):
        self.setattr('ac_id', value)

    @property
    def ac_label(self):
        return self.DATA['ac_label']

    @ac_label.setter
    def ac_label(self, value):
        self.setattr('ac_label', value)

    @property
    def ac_name(self):
        return self.DATA['ac_name']

    @ac_name.setter
    def ac_name(self, value):
        self.setattr('ac_name', value)

    @property
    def ac_number(self):
        return self.DATA['ac_number']

    @ac_number.setter
    def ac_number(self, value):
        self.setattr('ac_number', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def date(self):
        return self.DATA['date']

    @date.setter
    def date(self, value):
        self.setattr('date', value)

    @property
    def day(self):
        return self.DATA['day']

    @day.setter
    def day(self, value):
        self.setattr('day', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def fm_project_id(self):
        return self.DATA['fm_project_id']

    @fm_project_id.setter
    def fm_project_id(self, value):
        self.setattr('fm_project_id', value)

    @property
    def hours(self):
        return self.DATA['hours']

    @hours.setter
    def hours(self, value):
        self.setattr('hours', value)

    @property
    def hrs_label(self):
        return self.DATA['hrs_label']

    @hrs_label.setter
    def hrs_label(self, value):
        self.setattr('hrs_label', value)

    @property
    def hrs_name(self):
        return self.DATA['hrs_name']

    @hrs_name.setter
    def hrs_name(self, value):
        self.setattr('hrs_name', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def ignore(self):
        return self.DATA['ignore']

    @ignore.setter
    def ignore(self, value):
        self.setattr('ignore', value)

    @property
    def key(self):
        return self.DATA['key']

    @key.setter
    def key(self, value):
        self.setattr('key', value)

    @property
    def month(self):
        return self.DATA['month']

    @month.setter
    def month(self, value):
        self.setattr('month', value)

    @property
    def project_fm(self):
        return self.DATA['project_fm']

    @project_fm.setter
    def project_fm(self, value):
        self.setattr('project_fm', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def skatteactivity(self):
        return self.DATA['skatteactivity']

    @skatteactivity.setter
    def skatteactivity(self, value):
        self.setattr('skatteactivity', value)

    @property
    def skattecomment(self):
        return self.DATA['skattecomment']

    @skattecomment.setter
    def skattecomment(self, value):
        self.setattr('skattecomment', value)

    @property
    def skattefunny(self):
        return self.DATA['skattefunny']

    @skattefunny.setter
    def skattefunny(self, value):
        self.setattr('skattefunny', value)

    @property
    def skattehours(self):
        return self.DATA['skattehours']

    @skattehours.setter
    def skattehours(self, value):
        self.setattr('skattehours', value)

    @property
    def skatteproject(self):
        return self.DATA['skatteproject']

    @skatteproject.setter
    def skatteproject(self, value):
        self.setattr('skatteproject', value)

    @property
    def sourcedata(self):
        return self.DATA['sourcedata']

    @sourcedata.setter
    def sourcedata(self, value):
        self.setattr('sourcedata', value)

    @property
    def tt(self):
        return self.DATA['tt']

    @tt.setter
    def tt(self, value):
        self.setattr('tt', value)

    @property
    def user_fm(self):
        return self.DATA['user_fm']

    @user_fm.setter
    def user_fm(self, value):
        self.setattr('user_fm', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)

    @property
    def username(self):
        return self.DATA['username']

    @username.setter
    def username(self, value):
        self.setattr('username', value)

    @property
    def year(self):
        return self.DATA['year']

    @year.setter
    def year(self, value):
        self.setattr('year', value)


class SlateList(EntityList, _TaskMixin):
    _entity_type_ = 'Slate' # stupid
    entity_type = 'Slate'

    @property
    def assets(self):
        """
         Slate.assets / Asset.slates

         * Relationship Type: m2m
         * Primary Join:      Slate.id > Asset.slates
         * Back Populates:    slates """
        x = self._fetch_many_to_many(other_type='Asset',
                                     here_backref='assets',
                                     there_backref='slates',
                                     jointable='x_Slate_Asset')
        return x

    @property
    def files(self):
        """
         Slate.files / Assetfile.slate

         * Relationship Type: o2m
         * Primary Join:      Slate.id > Assetfile.slate_id
         * Back Populates:    slate """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Assetfile',
		    relation_column = 'slate_id',
		    backref_attr_on_parent = 'files'
        ).RESULT # type: AssetfileList

    @property
    def notes(self):
        """
         Slate.notes / Note.slates

         * Relationship Type: m2m
         * Primary Join:      Slate.id > Note.slates
         * Back Populates:    slates """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='slates',
                                     jointable='x_Slate_Note')
        return x

    @property
    def projects(self):
        """
         Slate.project / Project.slates

         * Relationship Type: m2o
         * Primary Join:      Slate.project_id > Project.id
         * Back Populates:    slates """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def sequences(self):
        """
         Slate.sequences / Sequence.slates

         * Relationship Type: m2m
         * Primary Join:      Slate.id > Sequence.slates
         * Back Populates:    slates """
        x = self._fetch_many_to_many(other_type='Sequence',
                                     here_backref='sequences',
                                     there_backref='slates',
                                     jointable='x_Slate_Sequence')
        return x

    @property
    def shots(self):
        """
         Slate.shots / Shot.slates

         * Relationship Type: m2m
         * Primary Join:      Slate.id > Shot.slates
         * Back Populates:    slates """
        x = self._fetch_many_to_many(other_type='Shot',
                                     here_backref='shots',
                                     there_backref='slates',
                                     jointable='x_Slate_Shot')
        return x

    @property
    def smlightsetups(self):
        """
         Slate.smlightsetup / SmLightSetup.slates

         * Relationship Type: m2o
         * Primary Join:      Slate.smlightsetup_id > SmLightSetup.id
         * Back Populates:    slates """
        return self._fetch_child_links_m2o('SmLightSetup', 'smlightsetup_id')

    @property
    def takes(self):
        """
         Slate.takes / Take.slate

         * Relationship Type: o2m
         * Primary Join:      Slate.id > Take.slate_id
         * Back Populates:    slate """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Take',
		    relation_column = 'slate_id',
		    backref_attr_on_parent = 'takes'
        ).RESULT # type: TakeList

    @property
    def tasks(self):
        """
         Slate.tasks / Task.slate

         * Relationship Type: o2m
         * Primary Join:      Slate.id > Task.slate_id
         * Back Populates:    slate """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Task',
		    relation_column = 'slate_id',
		    backref_attr_on_parent = 'tasks'
        ).RESULT # type: TaskList


class SlateEntity(Entity, _TaskMixin):
    _entity_type_ = 'Slate' # stupid
    entity_type = 'Slate'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def animator(self):
        return self.DATA['animator']

    @animator.setter
    def animator(self, value):
        self.setattr('animator', value)

    @property
    def aperture(self):
        return self.DATA['aperture']

    @aperture.setter
    def aperture(self, value):
        self.setattr('aperture', value)

    @property
    def assetnames(self):
        return self.DATA['assetnames']

    @assetnames.setter
    def assetnames(self, value):
        self.setattr('assetnames', value)

    @property
    def assets(self):
        """
         Slate.assets / Asset.slates

         * Relationship Type: m2m
         * Primary Join:      Slate.id > Asset.slates
         * Back Populates:    slates """
        if 'assets' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Asset',
                                         here_backref='assets',
                                         there_backref='slates',
                                         jointable='x_Slate_Asset')
            self.DATA['assets'] = x
        return self.DATA['assets']

    @assets.setter
    def assets(self, value):
        self.setattr('assets', value)

    @property
    def camera(self):
        return self.DATA['camera']

    @camera.setter
    def camera(self, value):
        self.setattr('camera', value)

    @property
    def camera_assistant(self):
        return self.DATA['camera_assistant']

    @camera_assistant.setter
    def camera_assistant(self, value):
        self.setattr('camera_assistant', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Slate.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Slate.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def files(self):
        """
         Slate.files / Assetfile.slate

         * Relationship Type: o2m
         * Primary Join:      Slate.id > Assetfile.slate_id
         * Back Populates:    slate """
        if 'files' not in self.DATA:
            x = self._fetch_one_to_many('Assetfile',
                                     relation_column='slate_id',
                                     backref_attr_on_parent='files')
            self.DATA['files'] = x
        return self.DATA['files']

    @files.setter
    def files(self, value):
        self.setattr('files', value)

    @property
    def focal_length(self):
        return self.DATA['focal_length']

    @focal_length.setter
    def focal_length(self, value):
        self.setattr('focal_length', value)

    @property
    def focus_dist(self):
        return self.DATA['focus_dist']

    @focus_dist.setter
    def focus_dist(self, value):
        self.setattr('focus_dist', value)

    @property
    def focus_pull(self):
        return self.DATA['focus_pull']

    @focus_pull.setter
    def focus_pull(self, value):
        self.setattr('focus_pull', value)

    @property
    def hdri(self):
        return self.DATA['hdri']

    @hdri.setter
    def hdri(self, value):
        self.setattr('hdri', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def lens(self):
        return self.DATA['lens']

    @lens.setter
    def lens(self, value):
        self.setattr('lens', value)

    @property
    def lighting_camera(self):
        return self.DATA['lighting_camera']

    @lighting_camera.setter
    def lighting_camera(self, value):
        self.setattr('lighting_camera', value)

    @property
    def machine(self):
        return self.DATA['machine']

    @machine.setter
    def machine(self, value):
        self.setattr('machine', value)

    @property
    def moco(self):
        return self.DATA['moco']

    @moco.setter
    def moco(self, value):
        self.setattr('moco', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def naming(self):
        return self.DATA['naming']

    @naming.setter
    def naming(self, value):
        self.setattr('naming', value)

    @property
    def notes(self):
        """
         Slate.notes / Note.slates

         * Relationship Type: m2m
         * Primary Join:      Slate.id > Note.slates
         * Back Populates:    slates """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='slates',
                                         jointable='x_Slate_Note')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def project(self):
        """
         Slate.project / Project.slates

         * Relationship Type: m2o
         * Primary Join:      Slate.project_id > Project.id
         * Back Populates:    slates """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def rotate(self):
        return self.DATA['rotate']

    @rotate.setter
    def rotate(self, value):
        self.setattr('rotate', value)

    @property
    def seqcount(self):
        return self.DATA['seqcount']

    @seqcount.setter
    def seqcount(self, value):
        self.setattr('seqcount', value)

    @property
    def seqnames(self):
        return self.DATA['seqnames']

    @seqnames.setter
    def seqnames(self, value):
        self.setattr('seqnames', value)

    @property
    def sequences(self):
        """
         Slate.sequences / Sequence.slates

         * Relationship Type: m2m
         * Primary Join:      Slate.id > Sequence.slates
         * Back Populates:    slates """
        if 'sequences' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Sequence',
                                         here_backref='sequences',
                                         there_backref='slates',
                                         jointable='x_Slate_Sequence')
            self.DATA['sequences'] = x
        return self.DATA['sequences']

    @sequences.setter
    def sequences(self, value):
        self.setattr('sequences', value)

    @property
    def setup(self):
        return self.DATA['setup']

    @setup.setter
    def setup(self, value):
        self.setattr('setup', value)

    @property
    def shoot_end(self):
        return self.DATA['shoot_end']

    @shoot_end.setter
    def shoot_end(self, value):
        self.setattr('shoot_end', value)

    @property
    def shoot_start(self):
        return self.DATA['shoot_start']

    @shoot_start.setter
    def shoot_start(self, value):
        self.setattr('shoot_start', value)

    @property
    def shortname(self):
        return self.DATA['shortname']

    @shortname.setter
    def shortname(self, value):
        self.setattr('shortname', value)

    @property
    def shot_tags(self):
        return self.DATA['shot_tags']

    @shot_tags.setter
    def shot_tags(self, value):
        self.setattr('shot_tags', value)

    @property
    def shotcount(self):
        return self.DATA['shotcount']

    @shotcount.setter
    def shotcount(self, value):
        self.setattr('shotcount', value)

    @property
    def shotnames(self):
        return self.DATA['shotnames']

    @shotnames.setter
    def shotnames(self, value):
        self.setattr('shotnames', value)

    @property
    def shots(self):
        """
         Slate.shots / Shot.slates

         * Relationship Type: m2m
         * Primary Join:      Slate.id > Shot.slates
         * Back Populates:    slates """
        if 'shots' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Shot',
                                         here_backref='shots',
                                         there_backref='slates',
                                         jointable='x_Slate_Shot')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def smlightsetup(self):
        """
         Slate.smlightsetup / SmLightSetup.slates

         * Relationship Type: m2o
         * Primary Join:      Slate.smlightsetup_id > SmLightSetup.id
         * Back Populates:    slates """
        if 'smlightsetup' not in self.DATA:
            self.DATA['smlightsetup'] = self.fetch_m2o_single('Smlightsetup')
        return self.DATA['smlightsetup']

    @smlightsetup.setter
    def smlightsetup(self, value):
        self.setattr('smlightsetup', value)

    @property
    def smlightsetup_id(self):
        return self.DATA['smlightsetup_id']

    @smlightsetup_id.setter
    def smlightsetup_id(self, value):
        self.setattr('smlightsetup_id', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def takecount(self):
        return self.DATA['takecount']

    @takecount.setter
    def takecount(self, value):
        self.setattr('takecount', value)

    @property
    def takenames(self):
        return self.DATA['takenames']

    @takenames.setter
    def takenames(self, value):
        self.setattr('takenames', value)

    @property
    def takes(self):
        """
         Slate.takes / Take.slate

         * Relationship Type: o2m
         * Primary Join:      Slate.id > Take.slate_id
         * Back Populates:    slate """
        if 'takes' not in self.DATA:
            x = self._fetch_one_to_many('Take',
                                     relation_column='slate_id',
                                     backref_attr_on_parent='takes')
            self.DATA['takes'] = x
        return self.DATA['takes']

    @takes.setter
    def takes(self, value):
        self.setattr('takes', value)

    @property
    def tasks(self):
        """
         Slate.tasks / Task.slate

         * Relationship Type: o2m
         * Primary Join:      Slate.id > Task.slate_id
         * Back Populates:    slate """
        if 'tasks' not in self.DATA:
            x = self._fetch_one_to_many('Task',
                                     relation_column='slate_id',
                                     backref_attr_on_parent='tasks')
            self.DATA['tasks'] = x
        return self.DATA['tasks']

    @tasks.setter
    def tasks(self, value):
        self.setattr('tasks', value)

    @property
    def time_of_day(self):
        return self.DATA['time_of_day']

    @time_of_day.setter
    def time_of_day(self, value):
        self.setattr('time_of_day', value)

    @property
    def unit(self):
        return self.DATA['unit']

    @unit.setter
    def unit(self, value):
        self.setattr('unit', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Slate.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Slate.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class SmLightSetupList(EntityList):
    _entity_type_ = 'SmLightSetup' # stupid
    entity_type = 'SmLightSetup'

    @property
    def files(self):
        """
         SmLightSetup.files / Assetfile.lightsetup

         * Relationship Type: o2m
         * Primary Join:      SmLightSetup.id > Assetfile.smlightsetup_id
         * Back Populates:    lightsetup """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Assetfile',
		    relation_column = 'smlightsetup_id',
		    backref_attr_on_parent = 'files'
        ).RESULT # type: AssetfileList

    @property
    def projects(self):
        """
         SmLightSetup.project / Project.smlightsetups

         * Relationship Type: m2o
         * Primary Join:      SmLightSetup.project_id > Project.id
         * Back Populates:    smlightsetups """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def slates(self):
        """
         SmLightSetup.slates / Slate.smlightsetup

         * Relationship Type: o2m
         * Primary Join:      SmLightSetup.id > Slate.smlightsetup_id
         * Back Populates:    smlightsetup """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Slate',
		    relation_column = 'smlightsetup_id',
		    backref_attr_on_parent = 'slates'
        ).RESULT # type: SlateList


class SmLightSetupEntity(Entity):
    _entity_type_ = 'SmLightSetup' # stupid
    entity_type = 'SmLightSetup'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comments(self):
        return self.DATA['comments']

    @comments.setter
    def comments(self, value):
        self.setattr('comments', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         SmLightSetup.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      SmLightSetup.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def files(self):
        """
         SmLightSetup.files / Assetfile.lightsetup

         * Relationship Type: o2m
         * Primary Join:      SmLightSetup.id > Assetfile.smlightsetup_id
         * Back Populates:    lightsetup """
        if 'files' not in self.DATA:
            x = self._fetch_one_to_many('Assetfile',
                                     relation_column='smlightsetup_id',
                                     backref_attr_on_parent='files')
            self.DATA['files'] = x
        return self.DATA['files']

    @files.setter
    def files(self, value):
        self.setattr('files', value)

    @property
    def hdri_path(self):
        return self.DATA['hdri_path']

    @hdri_path.setter
    def hdri_path(self, value):
        self.setattr('hdri_path', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def location(self):
        return self.DATA['location']

    @location.setter
    def location(self, value):
        self.setattr('location', value)

    @property
    def project(self):
        """
         SmLightSetup.project / Project.smlightsetups

         * Relationship Type: m2o
         * Primary Join:      SmLightSetup.project_id > Project.id
         * Back Populates:    smlightsetups """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def seqnames(self):
        return self.DATA['seqnames']

    @seqnames.setter
    def seqnames(self, value):
        self.setattr('seqnames', value)

    @property
    def slate_count(self):
        return self.DATA['slate_count']

    @slate_count.setter
    def slate_count(self, value):
        self.setattr('slate_count', value)

    @property
    def slatenames(self):
        return self.DATA['slatenames']

    @slatenames.setter
    def slatenames(self, value):
        self.setattr('slatenames', value)

    @property
    def slates(self):
        """
         SmLightSetup.slates / Slate.smlightsetup

         * Relationship Type: o2m
         * Primary Join:      SmLightSetup.id > Slate.smlightsetup_id
         * Back Populates:    smlightsetup """
        if 'slates' not in self.DATA:
            x = self._fetch_one_to_many('Slate',
                                     relation_column='smlightsetup_id',
                                     backref_attr_on_parent='slates')
            self.DATA['slates'] = x
        return self.DATA['slates']

    @slates.setter
    def slates(self, value):
        self.setattr('slates', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def time_of_day(self):
        return self.DATA['time_of_day']

    @time_of_day.setter
    def time_of_day(self, value):
        self.setattr('time_of_day', value)

    @property
    def unit(self):
        return self.DATA['unit']

    @unit.setter
    def unit(self, value):
        self.setattr('unit', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         SmLightSetup.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      SmLightSetup.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def version(self):
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)


class SoftwareList(EntityList):
    _entity_type_ = 'Software' # stupid
    entity_type = 'Software'

    @property
    def software(self):
        """
         Software.software / SoftwareAssignment.software

         * Relationship Type: o2m
         * Primary Join:      Software.id > SoftwareAssignment.software_id
         * Back Populates:    software """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'SoftwareAssignment',
		    relation_column = 'software_id',
		    backref_attr_on_parent = 'software'
        ).RESULT # type: SoftwareAssignmentList


class SoftwareEntity(Entity):
    _entity_type_ = 'Software' # stupid
    entity_type = 'Software'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def cost_nok(self):
        return self.DATA['cost_nok']

    @cost_nok.setter
    def cost_nok(self, value):
        self.setattr('cost_nok', value)

    @property
    def cost_per_tb(self):
        return self.DATA['cost_per_tb']

    @cost_per_tb.setter
    def cost_per_tb(self, value):
        self.setattr('cost_per_tb', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Software.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Software.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def software(self):
        """
         Software.software / SoftwareAssignment.software

         * Relationship Type: o2m
         * Primary Join:      Software.id > SoftwareAssignment.software_id
         * Back Populates:    software """
        if 'software' not in self.DATA:
            x = self._fetch_one_to_many('SoftwareAssignment',
                                     relation_column='software_id',
                                     backref_attr_on_parent='software')
            self.DATA['software'] = x
        return self.DATA['software']

    @software.setter
    def software(self, value):
        self.setattr('software', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def sync_status(self):
        return self.DATA['sync_status']

    @sync_status.setter
    def sync_status(self, value):
        self.setattr('sync_status', value)

    @property
    def type(self):
        return self.DATA['type']

    @type.setter
    def type(self, value):
        self.setattr('type', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Software.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Software.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def url(self):
        return self.DATA['url']

    @url.setter
    def url(self, value):
        self.setattr('url', value)


class SoftwareAssignmentList(EntityList):
    _entity_type_ = 'SoftwareAssignment' # stupid
    entity_type = 'SoftwareAssignment'

    @property
    def softwares(self):
        """
         SoftwareAssignment.software / Software.software

         * Relationship Type: m2o
         * Primary Join:      SoftwareAssignment.software_id > Software.id
         * Back Populates:    software """
        return self._fetch_child_links_m2o('Software', 'software_id')

    @property
    def users(self):
        """
         SoftwareAssignment.user / User.software

         * Relationship Type: m2o
         * Primary Join:      SoftwareAssignment.user_id > User.id
         * Back Populates:    software """
        return self._fetch_child_links_m2o('User', 'user_id')


class SoftwareAssignmentEntity(Entity):
    _entity_type_ = 'SoftwareAssignment' # stupid
    entity_type = 'SoftwareAssignment'

    @property
    def _softwarename(self):
        return self.DATA['_softwarename']

    @_softwarename.setter
    def _softwarename(self, value):
        self.setattr('_softwarename', value)

    @property
    def _username(self):
        return self.DATA['_username']

    @_username.setter
    def _username(self, value):
        self.setattr('_username', value)

    @property
    def active(self):
        return self.DATA['active']

    @active.setter
    def active(self, value):
        self.setattr('active', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         SoftwareAssignment.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      SoftwareAssignment.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def software(self):
        """
         SoftwareAssignment.software / Software.software

         * Relationship Type: m2o
         * Primary Join:      SoftwareAssignment.software_id > Software.id
         * Back Populates:    software """
        if 'software' not in self.DATA:
            self.DATA['software'] = self.fetch_m2o_single('Software')
        return self.DATA['software']

    @software.setter
    def software(self, value):
        self.setattr('software', value)

    @property
    def software_id(self):
        return self.DATA['software_id']

    @software_id.setter
    def software_id(self, value):
        self.setattr('software_id', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         SoftwareAssignment.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      SoftwareAssignment.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user(self):
        """
         SoftwareAssignment.user / User.software

         * Relationship Type: m2o
         * Primary Join:      SoftwareAssignment.user_id > User.id
         * Back Populates:    software """
        if 'user' not in self.DATA:
            self.DATA['user'] = self.fetch_m2o_single('User')
        return self.DATA['user']

    @user.setter
    def user(self, value):
        self.setattr('user', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)


class StuffList(EntityList):
    _entity_type_ = 'Stuff' # stupid
    entity_type = 'Stuff'

    @property
    def projects(self):
        """
         Stuff.project / Project.stuffs

         * Relationship Type: m2o
         * Primary Join:      Stuff.project_id > Project.id
         * Back Populates:    stuffs """
        return self._fetch_child_links_m2o('Project', 'project_id')


class StuffEntity(Entity):
    _entity_type_ = 'Stuff' # stupid
    entity_type = 'Stuff'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Stuff.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Stuff.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def entity_type(self):
        return self.DATA['entity_type']

    @entity_type.setter
    def entity_type(self, value):
        self.setattr('entity_type', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def number(self):
        return self.DATA['number']

    @number.setter
    def number(self, value):
        self.setattr('number', value)

    @property
    def project(self):
        """
         Stuff.project / Project.stuffs

         * Relationship Type: m2o
         * Primary Join:      Stuff.project_id > Project.id
         * Back Populates:    stuffs """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def text(self):
        return self.DATA['text']

    @text.setter
    def text(self, value):
        self.setattr('text', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Stuff.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Stuff.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class TakeList(EntityList):
    _entity_type_ = 'Take' # stupid
    entity_type = 'Take'

    # NOTIMPLEMENTED Take.audio_file - o2o entitylist_method -------------------------------------------

    @property
    def customcolumns(self):
        """
         Take.customcolumns / CustomColumn.take

         * Relationship Type: o2m
         * Primary Join:      Take.id > CustomColumn.take_id
         * Back Populates:    take """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CustomColumn',
		    relation_column = 'take_id',
		    backref_attr_on_parent = 'customcolumns'
        ).RESULT # type: CustomColumnList

    @property
    def files(self):
        """
         Take.files / Assetfile.take

         * Relationship Type: o2m
         * Primary Join:      Take.id > Assetfile.take_id
         * Back Populates:    take """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Assetfile',
		    relation_column = 'take_id',
		    backref_attr_on_parent = 'files'
        ).RESULT # type: AssetfileList

    @property
    def notes(self):
        """
         Take.notes / Note.takes

         * Relationship Type: m2m
         * Primary Join:      Take.id > Note.takes
         * Back Populates:    takes """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='takes',
                                     jointable='x_Note_Take')
        return x

    @property
    def projects(self):
        """
         Take.project / Project.takes

         * Relationship Type: m2o
         * Primary Join:      Take.project_id > Project.id
         * Back Populates:    takes """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def sequences(self):
        """
         Take.sequence / Sequence.takes

         * Relationship Type: m2o
         * Primary Join:      Take.sequence_id > Sequence.id
         * Back Populates:    takes """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shots(self):
        """
         Take.shots / Shot.takes

         * Relationship Type: m2m
         * Primary Join:      Take.id > Shot.takes
         * Back Populates:    takes """
        x = self._fetch_many_to_many(other_type='Shot',
                                     here_backref='shots',
                                     there_backref='takes',
                                     jointable='x_Shot_Take')
        return x

    @property
    def slates(self):
        """
         Take.slate / Slate.takes

         * Relationship Type: m2o
         * Primary Join:      Take.slate_id > Slate.id
         * Back Populates:    takes """
        return self._fetch_child_links_m2o('Slate', 'slate_id')

    @property
    def versions(self):
        """
         Take.versions / Version.take

         * Relationship Type: o2m
         * Primary Join:      Take.id > Version.take_id
         * Back Populates:    take """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Version',
		    relation_column = 'take_id',
		    backref_attr_on_parent = 'versions'
        ).RESULT # type: VersionList


class TakeEntity(Entity):
    _entity_type_ = 'Take' # stupid
    entity_type = 'Take'

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def animator(self):
        return self.DATA['animator']

    @animator.setter
    def animator(self, value):
        self.setattr('animator', value)

    @property
    def aperture(self):
        return self.DATA['aperture']

    @aperture.setter
    def aperture(self, value):
        self.setattr('aperture', value)

    @property
    def audio(self):
        return self.DATA['audio']

    @audio.setter
    def audio(self, value):
        self.setattr('audio', value)

    # NOTIMPLEMENTED Take.audio_file - o2o entity_method -------------------------------------------

    @property
    def audio_offset(self):
        return self.DATA['audio_offset']

    @audio_offset.setter
    def audio_offset(self, value):
        self.setattr('audio_offset', value)

    @property
    def camera(self):
        return self.DATA['camera']

    @camera.setter
    def camera(self, value):
        self.setattr('camera', value)

    @property
    def camera_assistant(self):
        return self.DATA['camera_assistant']

    @camera_assistant.setter
    def camera_assistant(self, value):
        self.setattr('camera_assistant', value)

    @property
    def camera_motion(self):
        return self.DATA['camera_motion']

    @camera_motion.setter
    def camera_motion(self, value):
        self.setattr('camera_motion', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created(self):
        return self.DATA['created']

    @created.setter
    def created(self, value):
        self.setattr('created', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Take.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Take.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def customcolumns(self):
        """
         Take.customcolumns / CustomColumn.take

         * Relationship Type: o2m
         * Primary Join:      Take.id > CustomColumn.take_id
         * Back Populates:    take """
        if 'customcolumns' not in self.DATA:
            x = self._fetch_one_to_many('CustomColumn',
                                     relation_column='take_id',
                                     backref_attr_on_parent='customcolumns')
            self.DATA['customcolumns'] = x
        return self.DATA['customcolumns']

    @customcolumns.setter
    def customcolumns(self, value):
        self.setattr('customcolumns', value)

    @property
    def cut_in(self):
        return self.DATA['cut_in']

    @cut_in.setter
    def cut_in(self, value):
        self.setattr('cut_in', value)

    @property
    def cut_in_tc(self):
        return self.DATA['cut_in_tc']

    @cut_in_tc.setter
    def cut_in_tc(self, value):
        self.setattr('cut_in_tc', value)

    @property
    def cut_out(self):
        return self.DATA['cut_out']

    @cut_out.setter
    def cut_out(self, value):
        self.setattr('cut_out', value)

    @property
    def cut_out_tc(self):
        return self.DATA['cut_out_tc']

    @cut_out_tc.setter
    def cut_out_tc(self, value):
        self.setattr('cut_out_tc', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def exposures(self):
        return self.DATA['exposures']

    @exposures.setter
    def exposures(self, value):
        self.setattr('exposures', value)

    @property
    def files(self):
        """
         Take.files / Assetfile.take

         * Relationship Type: o2m
         * Primary Join:      Take.id > Assetfile.take_id
         * Back Populates:    take """
        if 'files' not in self.DATA:
            x = self._fetch_one_to_many('Assetfile',
                                     relation_column='take_id',
                                     backref_attr_on_parent='files')
            self.DATA['files'] = x
        return self.DATA['files']

    @files.setter
    def files(self, value):
        self.setattr('files', value)

    @property
    def finished(self):
        return self.DATA['finished']

    @finished.setter
    def finished(self, value):
        self.setattr('finished', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def layer(self):
        return self.DATA['layer']

    @layer.setter
    def layer(self, value):
        self.setattr('layer', value)

    @property
    def length_full(self):
        return self.DATA['length_full']

    @length_full.setter
    def length_full(self, value):
        self.setattr('length_full', value)

    @property
    def length_real(self):
        return self.DATA['length_real']

    @length_real.setter
    def length_real(self, value):
        self.setattr('length_real', value)

    @property
    def length_xsheet(self):
        return self.DATA['length_xsheet']

    @length_xsheet.setter
    def length_xsheet(self, value):
        self.setattr('length_xsheet', value)

    @property
    def lens(self):
        return self.DATA['lens']

    @lens.setter
    def lens(self, value):
        self.setattr('lens', value)

    @property
    def lighting_camera(self):
        return self.DATA['lighting_camera']

    @lighting_camera.setter
    def lighting_camera(self, value):
        self.setattr('lighting_camera', value)

    @property
    def main(self):
        return self.DATA['main']

    @main.setter
    def main(self, value):
        self.setattr('main', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def notes(self):
        """
         Take.notes / Note.takes

         * Relationship Type: m2m
         * Primary Join:      Take.id > Note.takes
         * Back Populates:    takes """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='takes',
                                         jointable='x_Note_Take')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def oldest_frame(self):
        return self.DATA['oldest_frame']

    @oldest_frame.setter
    def oldest_frame(self, value):
        self.setattr('oldest_frame', value)

    @property
    def project(self):
        """
         Take.project / Project.takes

         * Relationship Type: m2o
         * Primary Join:      Take.project_id > Project.id
         * Back Populates:    takes """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def rotate(self):
        return self.DATA['rotate']

    @rotate.setter
    def rotate(self, value):
        self.setattr('rotate', value)

    @property
    def seqname(self):
        return self.DATA['seqname']

    @seqname.setter
    def seqname(self, value):
        self.setattr('seqname', value)

    @property
    def sequence(self):
        """
         Take.sequence / Sequence.takes

         * Relationship Type: m2o
         * Primary Join:      Take.sequence_id > Sequence.id
         * Back Populates:    takes """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shotname(self):
        return self.DATA['shotname']

    @shotname.setter
    def shotname(self, value):
        self.setattr('shotname', value)

    @property
    def shots(self):
        """
         Take.shots / Shot.takes

         * Relationship Type: m2m
         * Primary Join:      Take.id > Shot.takes
         * Back Populates:    takes """
        if 'shots' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Shot',
                                         here_backref='shots',
                                         there_backref='takes',
                                         jointable='x_Shot_Take')
            self.DATA['shots'] = x
        return self.DATA['shots']

    @shots.setter
    def shots(self, value):
        self.setattr('shots', value)

    @property
    def slate(self):
        """
         Take.slate / Slate.takes

         * Relationship Type: m2o
         * Primary Join:      Take.slate_id > Slate.id
         * Back Populates:    takes """
        if 'slate' not in self.DATA:
            self.DATA['slate'] = self.fetch_m2o_single('Slate')
        return self.DATA['slate']

    @slate.setter
    def slate(self, value):
        self.setattr('slate', value)

    @property
    def slate_id(self):
        return self.DATA['slate_id']

    @slate_id.setter
    def slate_id(self, value):
        self.setattr('slate_id', value)

    @property
    def slate_status(self):
        return self.DATA['slate_status']

    @slate_status.setter
    def slate_status(self, value):
        self.setattr('slate_status', value)

    @property
    def slatename(self):
        return self.DATA['slatename']

    @slatename.setter
    def slatename(self, value):
        self.setattr('slatename', value)

    @property
    def started(self):
        return self.DATA['started']

    @started.setter
    def started(self, value):
        self.setattr('started', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def takenum(self):
        return self.DATA['takenum']

    @takenum.setter
    def takenum(self, value):
        self.setattr('takenum', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Take.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Take.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def versions(self):
        """
         Take.versions / Version.take

         * Relationship Type: o2m
         * Primary Join:      Take.id > Version.take_id
         * Back Populates:    take """
        if 'versions' not in self.DATA:
            x = self._fetch_one_to_many('Version',
                                     relation_column='take_id',
                                     backref_attr_on_parent='versions')
            self.DATA['versions'] = x
        return self.DATA['versions']

    @versions.setter
    def versions(self, value):
        self.setattr('versions', value)


class TaskList(EntityList):
    _entity_type_ = 'Task' # stupid
    entity_type = 'Task'

    @property
    def assets(self):
        """
         Task.asset / Asset.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.asset_id > Asset.id
         * Back Populates:    tasks """
        return self._fetch_child_links_m2o('Asset', 'asset_id')

    @property
    def files(self):
        """
         Task.files / Assetfile.task

         * Relationship Type: o2m
         * Primary Join:      Task.id > Assetfile.task_id
         * Back Populates:    task """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Assetfile',
		    relation_column = 'task_id',
		    backref_attr_on_parent = 'files'
        ).RESULT # type: AssetfileList

    @property
    def notes(self):
        """
         Task.notes / Note.tasks

         * Relationship Type: m2m
         * Primary Join:      Task.id > Note.tasks
         * Back Populates:    tasks """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='tasks',
                                     jointable='x_Note_Task')
        return x

    @property
    def projects(self):
        """
         Task.project / Project.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.project_id > Project.id
         * Back Populates:    tasks """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def scenes(self):
        """
         Task.scene / Scene.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.scene_id > Scene.id
         * Back Populates:    tasks """
        return self._fetch_child_links_m2o('Scene', 'scene_id')

    @property
    def sequences(self):
        """
         Task.sequence / Sequence.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.sequence_id > Sequence.id
         * Back Populates:    tasks """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shots(self):
        """
         Task.shot / Shot.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.shot_id > Shot.id
         * Back Populates:    tasks """
        return self._fetch_child_links_m2o('Shot', 'shot_id')

    @property
    def slates(self):
        """
         Task.slate / Slate.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.slate_id > Slate.id
         * Back Populates:    tasks """
        return self._fetch_child_links_m2o('Slate', 'slate_id')

    @property
    def taskgroups(self):
        """
         Task.taskgroup / TaskGroup.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.taskgroup_id > TaskGroup.id
         * Back Populates:    tasks """
        return self._fetch_child_links_m2o('TaskGroup', 'taskgroup_id')

    @property
    def taskwork(self):
        """
         Task.taskwork / TaskWork.task

         * Relationship Type: o2m
         * Primary Join:      Task.id > TaskWork.task_id
         * Back Populates:    task """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'TaskWork',
		    relation_column = 'task_id',
		    backref_attr_on_parent = 'taskwork'
        ).RESULT # type: TaskWorkList

    @property
    def users(self):
        """
         Task.users / User.tasks

         * Relationship Type: m2m
         * Primary Join:      Task.id > User.tasks
         * Back Populates:    tasks """
        x = self._fetch_many_to_many(other_type='User',
                                     here_backref='users',
                                     there_backref='tasks',
                                     jointable='x_Task_User')
        return x


class TaskEntity(Entity):
    _entity_type_ = 'Task' # stupid
    entity_type = 'Task'

    @property
    def _metadata(self):
        return self.DATA['_metadata']

    @_metadata.setter
    def _metadata(self, value):
        self.setattr('_metadata', value)

    @property
    def _note_count(self):
        return self.DATA['_note_count']

    @_note_count.setter
    def _note_count(self, value):
        self.setattr('_note_count', value)

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def asset(self):
        """
         Task.asset / Asset.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.asset_id > Asset.id
         * Back Populates:    tasks """
        if 'asset' not in self.DATA:
            self.DATA['asset'] = self.fetch_m2o_single('Asset')
        return self.DATA['asset']

    @asset.setter
    def asset(self, value):
        self.setattr('asset', value)

    @property
    def asset_id(self):
        return self.DATA['asset_id']

    @asset_id.setter
    def asset_id(self, value):
        self.setattr('asset_id', value)

    @property
    def asset_type(self):
        return self.DATA['asset_type']

    @asset_type.setter
    def asset_type(self, value):
        self.setattr('asset_type', value)

    @property
    def bid_days(self):
        return self.DATA['bid_days']

    @bid_days.setter
    def bid_days(self, value):
        self.setattr('bid_days', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Task.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Task.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def custom_task(self):
        return self.DATA['custom_task']

    @custom_task.setter
    def custom_task(self, value):
        self.setattr('custom_task', value)

    @property
    def days_adjust(self):
        return self.DATA['days_adjust']

    @days_adjust.setter
    def days_adjust(self, value):
        self.setattr('days_adjust', value)

    @property
    def due_date(self):
        return self.DATA['due_date']

    @due_date.setter
    def due_date(self, value):
        self.setattr('due_date', value)

    @property
    def files(self):
        """
         Task.files / Assetfile.task

         * Relationship Type: o2m
         * Primary Join:      Task.id > Assetfile.task_id
         * Back Populates:    task """
        if 'files' not in self.DATA:
            x = self._fetch_one_to_many('Assetfile',
                                     relation_column='task_id',
                                     backref_attr_on_parent='files')
            self.DATA['files'] = x
        return self.DATA['files']

    @files.setter
    def files(self, value):
        self.setattr('files', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def link_type(self):
        return self.DATA['link_type']

    @link_type.setter
    def link_type(self, value):
        self.setattr('link_type', value)

    @property
    def master_task(self):
        return self.DATA['master_task']

    @master_task.setter
    def master_task(self, value):
        self.setattr('master_task', value)

    @property
    def notes(self):
        """
         Task.notes / Note.tasks

         * Relationship Type: m2m
         * Primary Join:      Task.id > Note.tasks
         * Back Populates:    tasks """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='tasks',
                                         jointable='x_Note_Task')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def priority(self):
        return self.DATA['priority']

    @priority.setter
    def priority(self, value):
        self.setattr('priority', value)

    @property
    def project(self):
        """
         Task.project / Project.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.project_id > Project.id
         * Back Populates:    tasks """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def remaining(self):
        return self.DATA['remaining']

    @remaining.setter
    def remaining(self, value):
        self.setattr('remaining', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def scene(self):
        """
         Task.scene / Scene.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.scene_id > Scene.id
         * Back Populates:    tasks """
        if 'scene' not in self.DATA:
            self.DATA['scene'] = self.fetch_m2o_single('Scene')
        return self.DATA['scene']

    @scene.setter
    def scene(self, value):
        self.setattr('scene', value)

    @property
    def scene_id(self):
        return self.DATA['scene_id']

    @scene_id.setter
    def scene_id(self, value):
        self.setattr('scene_id', value)

    @property
    def sequence(self):
        """
         Task.sequence / Sequence.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.sequence_id > Sequence.id
         * Back Populates:    tasks """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shot(self):
        """
         Task.shot / Shot.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.shot_id > Shot.id
         * Back Populates:    tasks """
        if 'shot' not in self.DATA:
            self.DATA['shot'] = self.fetch_m2o_single('Shot')
        return self.DATA['shot']

    @shot.setter
    def shot(self, value):
        self.setattr('shot', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def slate(self):
        """
         Task.slate / Slate.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.slate_id > Slate.id
         * Back Populates:    tasks """
        if 'slate' not in self.DATA:
            self.DATA['slate'] = self.fetch_m2o_single('Slate')
        return self.DATA['slate']

    @slate.setter
    def slate(self, value):
        self.setattr('slate', value)

    @property
    def slate_id(self):
        return self.DATA['slate_id']

    @slate_id.setter
    def slate_id(self, value):
        self.setattr('slate_id', value)

    @property
    def start_date(self):
        return self.DATA['start_date']

    @start_date.setter
    def start_date(self, value):
        self.setattr('start_date', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def status_changed(self):
        return self.DATA['status_changed']

    @status_changed.setter
    def status_changed(self, value):
        self.setattr('status_changed', value)

    @property
    def status_changed_by(self):
        return self.DATA['status_changed_by']

    @status_changed_by.setter
    def status_changed_by(self, value):
        self.setattr('status_changed_by', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def taskgroup(self):
        """
         Task.taskgroup / TaskGroup.tasks

         * Relationship Type: m2o
         * Primary Join:      Task.taskgroup_id > TaskGroup.id
         * Back Populates:    tasks """
        if 'taskgroup' not in self.DATA:
            self.DATA['taskgroup'] = self.fetch_m2o_single('Taskgroup')
        return self.DATA['taskgroup']

    @taskgroup.setter
    def taskgroup(self, value):
        self.setattr('taskgroup', value)

    @property
    def taskgroup_id(self):
        return self.DATA['taskgroup_id']

    @taskgroup_id.setter
    def taskgroup_id(self, value):
        self.setattr('taskgroup_id', value)

    @property
    def taskwork(self):
        """
         Task.taskwork / TaskWork.task

         * Relationship Type: o2m
         * Primary Join:      Task.id > TaskWork.task_id
         * Back Populates:    task """
        if 'taskwork' not in self.DATA:
            x = self._fetch_one_to_many('TaskWork',
                                     relation_column='task_id',
                                     backref_attr_on_parent='taskwork')
            self.DATA['taskwork'] = x
        return self.DATA['taskwork']

    @taskwork.setter
    def taskwork(self, value):
        self.setattr('taskwork', value)

    @property
    def tb(self):
        return self.DATA['tb']

    @tb.setter
    def tb(self, value):
        self.setattr('tb', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Task.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Task.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def usernames(self):
        return self.DATA['usernames']

    @usernames.setter
    def usernames(self, value):
        self.setattr('usernames', value)

    @property
    def users(self):
        """
         Task.users / User.tasks

         * Relationship Type: m2m
         * Primary Join:      Task.id > User.tasks
         * Back Populates:    tasks """
        if 'users' not in self.DATA:
            x = self._fetch_many_to_many(other_type='User',
                                         here_backref='users',
                                         there_backref='tasks',
                                         jointable='x_Task_User')
            self.DATA['users'] = x
        return self.DATA['users']

    @users.setter
    def users(self, value):
        self.setattr('users', value)

    @property
    def worked(self):
        return self.DATA['worked']

    @worked.setter
    def worked(self, value):
        self.setattr('worked', value)


class TaskGroupList(EntityList, _TaskMixin):
    _entity_type_ = 'TaskGroup' # stupid
    entity_type = 'TaskGroup'

    @property
    def projects(self):
        """
         TaskGroup.project / Project.taskgroups

         * Relationship Type: m2o
         * Primary Join:      TaskGroup.project_id > Project.id
         * Back Populates:    taskgroups """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def taskgroupdefaults(self):
        """
         TaskGroup.taskgroupdefault / TaskGroupDefault.taskgroups

         * Relationship Type: m2o
         * Primary Join:      TaskGroup.taskgroupdefault_id > TaskGroupDefault.id
         * Back Populates:    taskgroups """
        return self._fetch_child_links_m2o('TaskGroupDefault', 'taskgroupdefault_id')

    @property
    def tasks(self):
        """
         TaskGroup.tasks / Task.taskgroup

         * Relationship Type: o2m
         * Primary Join:      TaskGroup.id > Task.taskgroup_id
         * Back Populates:    taskgroup """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Task',
		    relation_column = 'taskgroup_id',
		    backref_attr_on_parent = 'tasks'
        ).RESULT # type: TaskList

    @property
    def taskwork(self):
        """
         TaskGroup.taskwork / TaskWork.taskgroup

         * Relationship Type: o2m
         * Primary Join:      TaskGroup.id > TaskWork.taskgroup_id
         * Back Populates:    taskgroup """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'TaskWork',
		    relation_column = 'taskgroup_id',
		    backref_attr_on_parent = 'taskwork'
        ).RESULT # type: TaskWorkList


class TaskGroupEntity(Entity, _TaskMixin):
    _entity_type_ = 'TaskGroup' # stupid
    entity_type = 'TaskGroup'

    @property
    def _nfi_category(self):
        return self.DATA['_nfi_category']

    @_nfi_category.setter
    def _nfi_category(self, value):
        self.setattr('_nfi_category', value)

    @property
    def _nfi_name(self):
        return self.DATA['_nfi_name']

    @_nfi_name.setter
    def _nfi_name(self, value):
        self.setattr('_nfi_name', value)

    @property
    def _nfi_number(self):
        return self.DATA['_nfi_number']

    @_nfi_number.setter
    def _nfi_number(self, value):
        self.setattr('_nfi_number', value)

    @property
    def asset_type(self):
        return self.DATA['asset_type']

    @asset_type.setter
    def asset_type(self, value):
        self.setattr('asset_type', value)

    @property
    def billable(self):
        return self.DATA['billable']

    @billable.setter
    def billable(self, value):
        self.setattr('billable', value)

    @property
    def category(self):
        return self.DATA['category']

    @category.setter
    def category(self, value):
        self.setattr('category', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def code2(self):
        return self.DATA['code2']

    @code2.setter
    def code2(self, value):
        self.setattr('code2', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         TaskGroup.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      TaskGroup.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def end_date(self):
        return self.DATA['end_date']

    @end_date.setter
    def end_date(self, value):
        self.setattr('end_date', value)

    @property
    def ended(self):
        return self.DATA['ended']

    @ended.setter
    def ended(self, value):
        self.setattr('ended', value)

    @property
    def errors(self):
        return self.DATA['errors']

    @errors.setter
    def errors(self, value):
        self.setattr('errors', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def label(self):
        return self.DATA['label']

    @label.setter
    def label(self, value):
        self.setattr('label', value)

    @property
    def order(self):
        return self.DATA['order']

    @order.setter
    def order(self, value):
        self.setattr('order', value)

    @property
    def project(self):
        """
         TaskGroup.project / Project.taskgroups

         * Relationship Type: m2o
         * Primary Join:      TaskGroup.project_id > Project.id
         * Back Populates:    taskgroups """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def qshot_type(self):
        return self.DATA['qshot_type']

    @qshot_type.setter
    def qshot_type(self, value):
        self.setattr('qshot_type', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def start_date(self):
        return self.DATA['start_date']

    @start_date.setter
    def start_date(self, value):
        self.setattr('start_date', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def sync_status(self):
        return self.DATA['sync_status']

    @sync_status.setter
    def sync_status(self, value):
        self.setattr('sync_status', value)

    @property
    def taskgroupdefault(self):
        """
         TaskGroup.taskgroupdefault / TaskGroupDefault.taskgroups

         * Relationship Type: m2o
         * Primary Join:      TaskGroup.taskgroupdefault_id > TaskGroupDefault.id
         * Back Populates:    taskgroups """
        if 'taskgroupdefault' not in self.DATA:
            self.DATA['taskgroupdefault'] = self.fetch_m2o_single('Taskgroupdefault')
        return self.DATA['taskgroupdefault']

    @taskgroupdefault.setter
    def taskgroupdefault(self, value):
        self.setattr('taskgroupdefault', value)

    @property
    def taskgroupdefault_id(self):
        return self.DATA['taskgroupdefault_id']

    @taskgroupdefault_id.setter
    def taskgroupdefault_id(self, value):
        self.setattr('taskgroupdefault_id', value)

    @property
    def tasks(self):
        """
         TaskGroup.tasks / Task.taskgroup

         * Relationship Type: o2m
         * Primary Join:      TaskGroup.id > Task.taskgroup_id
         * Back Populates:    taskgroup """
        if 'tasks' not in self.DATA:
            x = self._fetch_one_to_many('Task',
                                     relation_column='taskgroup_id',
                                     backref_attr_on_parent='tasks')
            self.DATA['tasks'] = x
        return self.DATA['tasks']

    @tasks.setter
    def tasks(self, value):
        self.setattr('tasks', value)

    @property
    def taskwork(self):
        """
         TaskGroup.taskwork / TaskWork.taskgroup

         * Relationship Type: o2m
         * Primary Join:      TaskGroup.id > TaskWork.taskgroup_id
         * Back Populates:    taskgroup """
        if 'taskwork' not in self.DATA:
            x = self._fetch_one_to_many('TaskWork',
                                     relation_column='taskgroup_id',
                                     backref_attr_on_parent='taskwork')
            self.DATA['taskwork'] = x
        return self.DATA['taskwork']

    @taskwork.setter
    def taskwork(self, value):
        self.setattr('taskwork', value)

    @property
    def taskwork_count(self):
        return self.DATA['taskwork_count']

    @taskwork_count.setter
    def taskwork_count(self, value):
        self.setattr('taskwork_count', value)

    @property
    def taskwork_total(self):
        return self.DATA['taskwork_total']

    @taskwork_total.setter
    def taskwork_total(self, value):
        self.setattr('taskwork_total', value)

    @property
    def tb(self):
        return self.DATA['tb']

    @tb.setter
    def tb(self, value):
        self.setattr('tb', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         TaskGroup.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      TaskGroup.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class TaskGroupDefaultList(EntityList):
    _entity_type_ = 'TaskGroupDefault' # stupid
    entity_type = 'TaskGroupDefault'

    @property
    def taskgroups(self):
        """
         TaskGroupDefault.taskgroups / TaskGroup.taskgroupdefault

         * Relationship Type: o2m
         * Primary Join:      TaskGroupDefault.id > TaskGroup.taskgroupdefault_id
         * Back Populates:    taskgroupdefault """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'TaskGroup',
		    relation_column = 'taskgroupdefault_id',
		    backref_attr_on_parent = 'taskgroups'
        ).RESULT # type: TaskGroupList


class TaskGroupDefaultEntity(Entity):
    _entity_type_ = 'TaskGroupDefault' # stupid
    entity_type = 'TaskGroupDefault'

    @property
    def asset_type(self):
        return self.DATA['asset_type']

    @asset_type.setter
    def asset_type(self, value):
        self.setattr('asset_type', value)

    @property
    def category(self):
        return self.DATA['category']

    @category.setter
    def category(self, value):
        self.setattr('category', value)

    @property
    def category_label(self):
        return self.DATA['category_label']

    @category_label.setter
    def category_label(self, value):
        self.setattr('category_label', value)

    @property
    def category_number(self):
        return self.DATA['category_number']

    @category_number.setter
    def category_number(self, value):
        self.setattr('category_number', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         TaskGroupDefault.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      TaskGroupDefault.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def description(self):
        return self.DATA['description']

    @description.setter
    def description(self, value):
        self.setattr('description', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def important(self):
        return self.DATA['important']

    @important.setter
    def important(self, value):
        self.setattr('important', value)

    @property
    def label(self):
        return self.DATA['label']

    @label.setter
    def label(self, value):
        self.setattr('label', value)

    @property
    def number(self):
        return self.DATA['number']

    @number.setter
    def number(self, value):
        self.setattr('number', value)

    @property
    def qshot_type(self):
        return self.DATA['qshot_type']

    @qshot_type.setter
    def qshot_type(self, value):
        self.setattr('qshot_type', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def taskgroup_count(self):
        return self.DATA['taskgroup_count']

    @taskgroup_count.setter
    def taskgroup_count(self, value):
        self.setattr('taskgroup_count', value)

    @property
    def taskgroups(self):
        """
         TaskGroupDefault.taskgroups / TaskGroup.taskgroupdefault

         * Relationship Type: o2m
         * Primary Join:      TaskGroupDefault.id > TaskGroup.taskgroupdefault_id
         * Back Populates:    taskgroupdefault """
        if 'taskgroups' not in self.DATA:
            x = self._fetch_one_to_many('TaskGroup',
                                     relation_column='taskgroupdefault_id',
                                     backref_attr_on_parent='taskgroups')
            self.DATA['taskgroups'] = x
        return self.DATA['taskgroups']

    @taskgroups.setter
    def taskgroups(self, value):
        self.setattr('taskgroups', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         TaskGroupDefault.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      TaskGroupDefault.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def version(self):
        return self.DATA['version']

    @version.setter
    def version(self, value):
        self.setattr('version', value)


class TaskWorkList(EntityList):
    _entity_type_ = 'TaskWork' # stupid
    entity_type = 'TaskWork'

    @property
    def projects(self):
        """
         TaskWork.project / Project.taskworks

         * Relationship Type: m2o
         * Primary Join:      TaskWork.project_id > Project.id
         * Back Populates:    taskworks """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def tasks(self):
        """
         TaskWork.task / Task.taskwork

         * Relationship Type: m2o
         * Primary Join:      TaskWork.task_id > Task.id
         * Back Populates:    taskwork """
        return self._fetch_child_links_m2o('Task', 'task_id')

    @property
    def taskgroups(self):
        """
         TaskWork.taskgroup / TaskGroup.taskwork

         * Relationship Type: m2o
         * Primary Join:      TaskWork.taskgroup_id > TaskGroup.id
         * Back Populates:    taskwork """
        return self._fetch_child_links_m2o('TaskGroup', 'taskgroup_id')

    @property
    def taskwork(self):
        """
         TaskWork.taskwork / TidsBiffen.taskwork

         * Relationship Type: o2m
         * Primary Join:      TaskWork.id > TidsBiffen.taskwork_id
         * Back Populates:    taskwork """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'TidsBiffen',
		    relation_column = 'taskwork_id',
		    backref_attr_on_parent = 'taskwork'
        ).RESULT # type: TidsBiffenList

    @property
    def users(self):
        """
         TaskWork.user / User.taskwork

         * Relationship Type: m2o
         * Primary Join:      TaskWork.user_id > User.id
         * Back Populates:    taskwork """
        return self._fetch_child_links_m2o('User', 'user_id')


class TaskWorkEntity(Entity):
    _entity_type_ = 'TaskWork' # stupid
    entity_type = 'TaskWork'

    @property
    def _metadata(self):
        return self.DATA['_metadata']

    @_metadata.setter
    def _metadata(self, value):
        self.setattr('_metadata', value)

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def asset_type(self):
        return self.DATA['asset_type']

    @asset_type.setter
    def asset_type(self, value):
        self.setattr('asset_type', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         TaskWork.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      TaskWork.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def date(self):
        return self.DATA['date']

    @date.setter
    def date(self, value):
        self.setattr('date', value)

    @property
    def debug(self):
        return self.DATA['debug']

    @debug.setter
    def debug(self, value):
        self.setattr('debug', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def groupname(self):
        return self.DATA['groupname']

    @groupname.setter
    def groupname(self, value):
        self.setattr('groupname', value)

    @property
    def hours(self):
        return self.DATA['hours']

    @hours.setter
    def hours(self, value):
        self.setattr('hours', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def link_type(self):
        return self.DATA['link_type']

    @link_type.setter
    def link_type(self, value):
        self.setattr('link_type', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def project(self):
        """
         TaskWork.project / Project.taskworks

         * Relationship Type: m2o
         * Primary Join:      TaskWork.project_id > Project.id
         * Back Populates:    taskworks """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def task(self):
        """
         TaskWork.task / Task.taskwork

         * Relationship Type: m2o
         * Primary Join:      TaskWork.task_id > Task.id
         * Back Populates:    taskwork """
        if 'task' not in self.DATA:
            self.DATA['task'] = self.fetch_m2o_single('Task')
        return self.DATA['task']

    @task.setter
    def task(self, value):
        self.setattr('task', value)

    @property
    def task_id(self):
        return self.DATA['task_id']

    @task_id.setter
    def task_id(self, value):
        self.setattr('task_id', value)

    @property
    def taskgroup(self):
        """
         TaskWork.taskgroup / TaskGroup.taskwork

         * Relationship Type: m2o
         * Primary Join:      TaskWork.taskgroup_id > TaskGroup.id
         * Back Populates:    taskwork """
        if 'taskgroup' not in self.DATA:
            self.DATA['taskgroup'] = self.fetch_m2o_single('Taskgroup')
        return self.DATA['taskgroup']

    @taskgroup.setter
    def taskgroup(self, value):
        self.setattr('taskgroup', value)

    @property
    def taskgroup_id(self):
        return self.DATA['taskgroup_id']

    @taskgroup_id.setter
    def taskgroup_id(self, value):
        self.setattr('taskgroup_id', value)

    @property
    def taskgroup_name(self):
        return self.DATA['taskgroup_name']

    @taskgroup_name.setter
    def taskgroup_name(self, value):
        self.setattr('taskgroup_name', value)

    @property
    def taskwork(self):
        """
         TaskWork.taskwork / TidsBiffen.taskwork

         * Relationship Type: o2m
         * Primary Join:      TaskWork.id > TidsBiffen.taskwork_id
         * Back Populates:    taskwork """
        if 'taskwork' not in self.DATA:
            x = self._fetch_one_to_many('TidsBiffen',
                                     relation_column='taskwork_id',
                                     backref_attr_on_parent='taskwork')
            self.DATA['taskwork'] = x
        return self.DATA['taskwork']

    @taskwork.setter
    def taskwork(self, value):
        self.setattr('taskwork', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         TaskWork.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      TaskWork.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user(self):
        """
         TaskWork.user / User.taskwork

         * Relationship Type: m2o
         * Primary Join:      TaskWork.user_id > User.id
         * Back Populates:    taskwork """
        if 'user' not in self.DATA:
            self.DATA['user'] = self.fetch_m2o_single('User')
        return self.DATA['user']

    @user.setter
    def user(self, value):
        self.setattr('user', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)

    @property
    def username(self):
        return self.DATA['username']

    @username.setter
    def username(self, value):
        self.setattr('username', value)


class ThumbnailList(EntityList):
    _entity_type_ = 'Thumbnail' # stupid
    entity_type = 'Thumbnail'

    # NOTIMPLEMENTED Thumbnail.asset - o2o entitylist_method -------------------------------------------

    # NOTIMPLEMENTED Thumbnail.sequence - o2o entitylist_method -------------------------------------------

    # NOTIMPLEMENTED Thumbnail.shot - o2o entitylist_method -------------------------------------------

    # NOTIMPLEMENTED Thumbnail.version - o2o entitylist_method -------------------------------------------


class ThumbnailEntity(Entity):
    _entity_type_ = 'Thumbnail' # stupid
    entity_type = 'Thumbnail'

    # NOTIMPLEMENTED Thumbnail.asset - o2o entity_method -------------------------------------------

    @property
    def asset_id(self):
        return self.DATA['asset_id']

    @asset_id.setter
    def asset_id(self, value):
        self.setattr('asset_id', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Thumbnail.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Thumbnail.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def entity_type(self):
        return self.DATA['entity_type']

    @entity_type.setter
    def entity_type(self, value):
        self.setattr('entity_type', value)

    @property
    def ext(self):
        return self.DATA['ext']

    @ext.setter
    def ext(self, value):
        self.setattr('ext', value)

    @property
    def f_created_at(self):
        return self.DATA['f_created_at']

    @f_created_at.setter
    def f_created_at(self, value):
        self.setattr('f_created_at', value)

    @property
    def f_error(self):
        return self.DATA['f_error']

    @f_error.setter
    def f_error(self, value):
        self.setattr('f_error', value)

    @property
    def f_framenums(self):
        return self.DATA['f_framenums']

    @f_framenums.setter
    def f_framenums(self, value):
        self.setattr('f_framenums', value)

    @property
    def f_frames(self):
        return self.DATA['f_frames']

    @f_frames.setter
    def f_frames(self, value):
        self.setattr('f_frames', value)

    @property
    def f_gapsize(self):
        return self.DATA['f_gapsize']

    @f_gapsize.setter
    def f_gapsize(self, value):
        self.setattr('f_gapsize', value)

    @property
    def f_path(self):
        return self.DATA['f_path']

    @f_path.setter
    def f_path(self, value):
        self.setattr('f_path', value)

    @property
    def f_sizes(self):
        return self.DATA['f_sizes']

    @f_sizes.setter
    def f_sizes(self, value):
        self.setattr('f_sizes', value)

    @property
    def gallery_id(self):
        return self.DATA['gallery_id']

    @gallery_id.setter
    def gallery_id(self, value):
        self.setattr('gallery_id', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def moved(self):
        return self.DATA['moved']

    @moved.setter
    def moved(self, value):
        self.setattr('moved', value)

    @property
    def movie(self):
        return self.DATA['movie']

    @movie.setter
    def movie(self, value):
        self.setattr('movie', value)

    @property
    def parent_project_id(self):
        return self.DATA['parent_project_id']

    @parent_project_id.setter
    def parent_project_id(self, value):
        self.setattr('parent_project_id', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    # NOTIMPLEMENTED Thumbnail.sequence - o2o entity_method -------------------------------------------

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    # NOTIMPLEMENTED Thumbnail.shot - o2o entity_method -------------------------------------------

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def source(self):
        return self.DATA['source']

    @source.setter
    def source(self, value):
        self.setattr('source', value)

    @property
    def source_in(self):
        return self.DATA['source_in']

    @source_in.setter
    def source_in(self, value):
        self.setattr('source_in', value)

    @property
    def source_out(self):
        return self.DATA['source_out']

    @source_out.setter
    def source_out(self, value):
        self.setattr('source_out', value)

    @property
    def t_created_at(self):
        return self.DATA['t_created_at']

    @t_created_at.setter
    def t_created_at(self, value):
        self.setattr('t_created_at', value)

    @property
    def t_date(self):
        return self.DATA['t_date']

    @t_date.setter
    def t_date(self, value):
        self.setattr('t_date', value)

    @property
    def t_fit(self):
        return self.DATA['t_fit']

    @t_fit.setter
    def t_fit(self, value):
        self.setattr('t_fit', value)

    @property
    def t_frames(self):
        return self.DATA['t_frames']

    @t_frames.setter
    def t_frames(self, value):
        self.setattr('t_frames', value)

    @property
    def t_origin(self):
        return self.DATA['t_origin']

    @t_origin.setter
    def t_origin(self, value):
        self.setattr('t_origin', value)

    @property
    def t_path(self):
        return self.DATA['t_path']

    @t_path.setter
    def t_path(self, value):
        self.setattr('t_path', value)

    @property
    def t_sizes(self):
        return self.DATA['t_sizes']

    @t_sizes.setter
    def t_sizes(self, value):
        self.setattr('t_sizes', value)

    @property
    def t_source(self):
        return self.DATA['t_source']

    @t_source.setter
    def t_source(self, value):
        self.setattr('t_source', value)

    @property
    def t_source_date(self):
        return self.DATA['t_source_date']

    @t_source_date.setter
    def t_source_date(self, value):
        self.setattr('t_source_date', value)

    @property
    def t_source_dimensions(self):
        return self.DATA['t_source_dimensions']

    @t_source_dimensions.setter
    def t_source_dimensions(self, value):
        self.setattr('t_source_dimensions', value)

    @property
    def t_source_filesize(self):
        return self.DATA['t_source_filesize']

    @t_source_filesize.setter
    def t_source_filesize(self, value):
        self.setattr('t_source_filesize', value)

    @property
    def t_sourceframe(self):
        return self.DATA['t_sourceframe']

    @t_sourceframe.setter
    def t_sourceframe(self, value):
        self.setattr('t_sourceframe', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Thumbnail.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Thumbnail.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)

    # NOTIMPLEMENTED Thumbnail.version - o2o entity_method -------------------------------------------

    @property
    def version_id(self):
        return self.DATA['version_id']

    @version_id.setter
    def version_id(self, value):
        self.setattr('version_id', value)


class TidsBiffenList(EntityList):
    _entity_type_ = 'TidsBiffen' # stupid
    entity_type = 'TidsBiffen'

    @property
    def taskworks(self):
        """
         TidsBiffen.taskwork / TaskWork.taskwork

         * Relationship Type: m2o
         * Primary Join:      TidsBiffen.taskwork_id > TaskWork.id
         * Back Populates:    taskwork """
        return self._fetch_child_links_m2o('TaskWork', 'taskwork_id')


class TidsBiffenEntity(Entity):
    _entity_type_ = 'TidsBiffen' # stupid
    entity_type = 'TidsBiffen'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def column(self):
        return self.DATA['column']

    @column.setter
    def column(self, value):
        self.setattr('column', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def sync_status(self):
        return self.DATA['sync_status']

    @sync_status.setter
    def sync_status(self, value):
        self.setattr('sync_status', value)

    @property
    def taskwork(self):
        """
         TidsBiffen.taskwork / TaskWork.taskwork

         * Relationship Type: m2o
         * Primary Join:      TidsBiffen.taskwork_id > TaskWork.id
         * Back Populates:    taskwork """
        if 'taskwork' not in self.DATA:
            self.DATA['taskwork'] = self.fetch_m2o_single('Taskwork')
        return self.DATA['taskwork']

    @taskwork.setter
    def taskwork(self, value):
        self.setattr('taskwork', value)

    @property
    def taskwork_id(self):
        return self.DATA['taskwork_id']

    @taskwork_id.setter
    def taskwork_id(self, value):
        self.setattr('taskwork_id', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)

    @property
    def value(self):
        return self.DATA['value']

    @value.setter
    def value(self, value):
        self.setattr('value', value)


class UserList(EntityList, _TaskMixin):
    _entity_type_ = 'User' # stupid
    entity_type = 'User'

    @property
    def computers(self):
        """
         User.computers / Computer.user

         * Relationship Type: o2m
         * Primary Join:      User.id > Computer.user_id
         * Back Populates:    user """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Computer',
		    relation_column = 'user_id',
		    backref_attr_on_parent = 'computers'
        ).RESULT # type: ComputerList

    @property
    def dconfig(self):
        """
         User.dconfig / Config.user

         * Relationship Type: o2m
         * Primary Join:      User.id > Config.user_id
         * Back Populates:    user """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Config',
		    relation_column = 'user_id',
		    backref_attr_on_parent = 'dconfig'
        ).RESULT # type: ConfigList

    @property
    def positions(self):
        """
         User.positions / Position.user

         * Relationship Type: o2m
         * Primary Join:      User.id > Position.user_id
         * Back Populates:    user """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Position',
		    relation_column = 'user_id',
		    backref_attr_on_parent = 'positions'
        ).RESULT # type: PositionList

    @property
    def services(self):
        """
         User.services / UserService.user

         * Relationship Type: o2m
         * Primary Join:      User.id > UserService.user_id
         * Back Populates:    user """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'UserService',
		    relation_column = 'user_id',
		    backref_attr_on_parent = 'services'
        ).RESULT # type: UserServiceList

    @property
    def software(self):
        """
         User.software / SoftwareAssignment.user

         * Relationship Type: o2m
         * Primary Join:      User.id > SoftwareAssignment.user_id
         * Back Populates:    user """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'SoftwareAssignment',
		    relation_column = 'user_id',
		    backref_attr_on_parent = 'software'
        ).RESULT # type: SoftwareAssignmentList

    @property
    def tasks(self):
        """
         User.tasks / Task.users

         * Relationship Type: m2m
         * Primary Join:      User.id > Task.users
         * Back Populates:    users """
        x = self._fetch_many_to_many(other_type='Task',
                                     here_backref='tasks',
                                     there_backref='users',
                                     jointable='x_Task_User')
        return x

    @property
    def taskwork(self):
        """
         User.taskwork / TaskWork.user

         * Relationship Type: o2m
         * Primary Join:      User.id > TaskWork.user_id
         * Back Populates:    user """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'TaskWork',
		    relation_column = 'user_id',
		    backref_attr_on_parent = 'taskwork'
        ).RESULT # type: TaskWorkList


class UserEntity(Entity, _TaskMixin):
    _entity_type_ = 'User' # stupid
    entity_type = 'User'

    @property
    def _read_notes(self):
        return self.DATA['_read_notes']

    @_read_notes.setter
    def _read_notes(self, value):
        self.setattr('_read_notes', value)

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    @property
    def active(self):
        return self.DATA['active']

    @active.setter
    def active(self, value):
        self.setattr('active', value)

    @property
    def address(self):
        return self.DATA['address']

    @address.setter
    def address(self, value):
        self.setattr('address', value)

    @property
    def assign_tasks(self):
        return self.DATA['assign_tasks']

    @assign_tasks.setter
    def assign_tasks(self, value):
        self.setattr('assign_tasks', value)

    @property
    def city(self):
        return self.DATA['city']

    @city.setter
    def city(self, value):
        self.setattr('city', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def computers(self):
        """
         User.computers / Computer.user

         * Relationship Type: o2m
         * Primary Join:      User.id > Computer.user_id
         * Back Populates:    user """
        if 'computers' not in self.DATA:
            x = self._fetch_one_to_many('Computer',
                                     relation_column='user_id',
                                     backref_attr_on_parent='computers')
            self.DATA['computers'] = x
        return self.DATA['computers']

    @computers.setter
    def computers(self, value):
        self.setattr('computers', value)

    @property
    def country(self):
        return self.DATA['country']

    @country.setter
    def country(self, value):
        self.setattr('country', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         User.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      User.created_by_id > User.created_by_id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def dconfig(self):
        """
         User.dconfig / Config.user

         * Relationship Type: o2m
         * Primary Join:      User.id > Config.user_id
         * Back Populates:    user """
        if 'dconfig' not in self.DATA:
            x = self._fetch_one_to_many('Config',
                                     relation_column='user_id',
                                     backref_attr_on_parent='dconfig')
            self.DATA['dconfig'] = x
        return self.DATA['dconfig']

    @dconfig.setter
    def dconfig(self, value):
        self.setattr('dconfig', value)

    @property
    def email(self):
        return self.DATA['email']

    @email.setter
    def email(self, value):
        self.setattr('email', value)

    @property
    def email_private(self):
        return self.DATA['email_private']

    @email_private.setter
    def email_private(self, value):
        self.setattr('email_private', value)

    @property
    def end_date(self):
        return self.DATA['end_date']

    @end_date.setter
    def end_date(self, value):
        self.setattr('end_date', value)

    @property
    def firstname(self):
        return self.DATA['firstname']

    @firstname.setter
    def firstname(self, value):
        self.setattr('firstname', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def fm_nickname(self):
        return self.DATA['fm_nickname']

    @fm_nickname.setter
    def fm_nickname(self, value):
        self.setattr('fm_nickname', value)

    @property
    def fm_shortname(self):
        return self.DATA['fm_shortname']

    @fm_shortname.setter
    def fm_shortname(self, value):
        self.setattr('fm_shortname', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def info(self):
        return self.DATA['info']

    @info.setter
    def info(self, value):
        self.setattr('info', value)

    @property
    def languages(self):
        return self.DATA['languages']

    @languages.setter
    def languages(self, value):
        self.setattr('languages', value)

    @property
    def lastname(self):
        return self.DATA['lastname']

    @lastname.setter
    def lastname(self, value):
        self.setattr('lastname', value)

    @property
    def location(self):
        return self.DATA['location']

    @location.setter
    def location(self, value):
        self.setattr('location', value)

    @property
    def login(self):
        return self.DATA['login']

    @login.setter
    def login(self, value):
        self.setattr('login', value)

    @property
    def long_gone(self):
        return self.DATA['long_gone']

    @long_gone.setter
    def long_gone(self, value):
        self.setattr('long_gone', value)

    @property
    def middlename(self):
        return self.DATA['middlename']

    @middlename.setter
    def middlename(self, value):
        self.setattr('middlename', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def nationality(self):
        return self.DATA['nationality']

    @nationality.setter
    def nationality(self, value):
        self.setattr('nationality', value)

    @property
    def payment_type(self):
        return self.DATA['payment_type']

    @payment_type.setter
    def payment_type(self, value):
        self.setattr('payment_type', value)

    @property
    def phone(self):
        return self.DATA['phone']

    @phone.setter
    def phone(self, value):
        self.setattr('phone', value)

    @property
    def positions(self):
        """
         User.positions / Position.user

         * Relationship Type: o2m
         * Primary Join:      User.id > Position.user_id
         * Back Populates:    user """
        if 'positions' not in self.DATA:
            x = self._fetch_one_to_many('Position',
                                     relation_column='user_id',
                                     backref_attr_on_parent='positions')
            self.DATA['positions'] = x
        return self.DATA['positions']

    @positions.setter
    def positions(self, value):
        self.setattr('positions', value)

    @property
    def postcode(self):
        return self.DATA['postcode']

    @postcode.setter
    def postcode(self, value):
        self.setattr('postcode', value)

    @property
    def qshot_user(self):
        return self.DATA['qshot_user']

    @qshot_user.setter
    def qshot_user(self, value):
        self.setattr('qshot_user', value)

    @property
    def remote(self):
        return self.DATA['remote']

    @remote.setter
    def remote(self, value):
        self.setattr('remote', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def services(self):
        """
         User.services / UserService.user

         * Relationship Type: o2m
         * Primary Join:      User.id > UserService.user_id
         * Back Populates:    user """
        if 'services' not in self.DATA:
            x = self._fetch_one_to_many('UserService',
                                     relation_column='user_id',
                                     backref_attr_on_parent='services')
            self.DATA['services'] = x
        return self.DATA['services']

    @services.setter
    def services(self, value):
        self.setattr('services', value)

    @property
    def shortname(self):
        return self.DATA['shortname']

    @shortname.setter
    def shortname(self, value):
        self.setattr('shortname', value)

    @property
    def software(self):
        """
         User.software / SoftwareAssignment.user

         * Relationship Type: o2m
         * Primary Join:      User.id > SoftwareAssignment.user_id
         * Back Populates:    user """
        if 'software' not in self.DATA:
            x = self._fetch_one_to_many('SoftwareAssignment',
                                     relation_column='user_id',
                                     backref_attr_on_parent='software')
            self.DATA['software'] = x
        return self.DATA['software']

    @software.setter
    def software(self, value):
        self.setattr('software', value)

    @property
    def start_date(self):
        return self.DATA['start_date']

    @start_date.setter
    def start_date(self, value):
        self.setattr('start_date', value)

    @property
    def tasks(self):
        """
         User.tasks / Task.users

         * Relationship Type: m2m
         * Primary Join:      User.id > Task.users
         * Back Populates:    users """
        if 'tasks' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Task',
                                         here_backref='tasks',
                                         there_backref='users',
                                         jointable='x_Task_User')
            self.DATA['tasks'] = x
        return self.DATA['tasks']

    @tasks.setter
    def tasks(self, value):
        self.setattr('tasks', value)

    @property
    def taskwork(self):
        """
         User.taskwork / TaskWork.user

         * Relationship Type: o2m
         * Primary Join:      User.id > TaskWork.user_id
         * Back Populates:    user """
        if 'taskwork' not in self.DATA:
            x = self._fetch_one_to_many('TaskWork',
                                     relation_column='user_id',
                                     backref_attr_on_parent='taskwork')
            self.DATA['taskwork'] = x
        return self.DATA['taskwork']

    @taskwork.setter
    def taskwork(self, value):
        self.setattr('taskwork', value)

    @property
    def tb(self):
        return self.DATA['tb']

    @tb.setter
    def tb(self, value):
        self.setattr('tb', value)

    @property
    def title(self):
        return self.DATA['title']

    @title.setter
    def title(self, value):
        self.setattr('title', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         User.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      User.updated_by_id > User.updated_by_id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)


class UserServiceList(EntityList):
    _entity_type_ = 'UserService' # stupid
    entity_type = 'UserService'

    @property
    def services(self):
        """
         UserService.service / Service.user_service

         * Relationship Type: m2o
         * Primary Join:      UserService.service_id > Service.id
         * Back Populates:    user_service """
        return self._fetch_child_links_m2o('Service', 'service_id')

    @property
    def users(self):
        """
         UserService.user / User.services

         * Relationship Type: m2o
         * Primary Join:      UserService.user_id > User.id
         * Back Populates:    services """
        return self._fetch_child_links_m2o('User', 'user_id')


class UserServiceEntity(Entity):
    _entity_type_ = 'UserService' # stupid
    entity_type = 'UserService'

    @property
    def _servicename(self):
        return self.DATA['_servicename']

    @_servicename.setter
    def _servicename(self, value):
        self.setattr('_servicename', value)

    @property
    def _username(self):
        return self.DATA['_username']

    @_username.setter
    def _username(self, value):
        self.setattr('_username', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         UserService.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      UserService.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def data(self):
        return self.DATA['data']

    @data.setter
    def data(self, value):
        self.setattr('data', value)

    @property
    def end_date(self):
        return self.DATA['end_date']

    @end_date.setter
    def end_date(self, value):
        self.setattr('end_date', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def mail_body(self):
        return self.DATA['mail_body']

    @mail_body.setter
    def mail_body(self, value):
        self.setattr('mail_body', value)

    @property
    def mail_cc(self):
        return self.DATA['mail_cc']

    @mail_cc.setter
    def mail_cc(self, value):
        self.setattr('mail_cc', value)

    @property
    def mail_subject(self):
        return self.DATA['mail_subject']

    @mail_subject.setter
    def mail_subject(self, value):
        self.setattr('mail_subject', value)

    @property
    def mail_support(self):
        return self.DATA['mail_support']

    @mail_support.setter
    def mail_support(self, value):
        self.setattr('mail_support', value)

    @property
    def meta(self):
        return self.DATA['meta']

    @meta.setter
    def meta(self, value):
        self.setattr('meta', value)

    @property
    def note(self):
        return self.DATA['note']

    @note.setter
    def note(self, value):
        self.setattr('note', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def service(self):
        """
         UserService.service / Service.user_service

         * Relationship Type: m2o
         * Primary Join:      UserService.service_id > Service.id
         * Back Populates:    user_service """
        if 'service' not in self.DATA:
            self.DATA['service'] = self.fetch_m2o_single('Service')
        return self.DATA['service']

    @service.setter
    def service(self, value):
        self.setattr('service', value)

    @property
    def service_fm(self):
        return self.DATA['service_fm']

    @service_fm.setter
    def service_fm(self, value):
        self.setattr('service_fm', value)

    @property
    def service_fm_name(self):
        return self.DATA['service_fm_name']

    @service_fm_name.setter
    def service_fm_name(self, value):
        self.setattr('service_fm_name', value)

    @property
    def service_id(self):
        return self.DATA['service_id']

    @service_id.setter
    def service_id(self, value):
        self.setattr('service_id', value)

    @property
    def start_date(self):
        return self.DATA['start_date']

    @start_date.setter
    def start_date(self, value):
        self.setattr('start_date', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def sync_date(self):
        return self.DATA['sync_date']

    @sync_date.setter
    def sync_date(self, value):
        self.setattr('sync_date', value)

    @property
    def sync_status(self):
        return self.DATA['sync_status']

    @sync_status.setter
    def sync_status(self, value):
        self.setattr('sync_status', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         UserService.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      UserService.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user(self):
        """
         UserService.user / User.services

         * Relationship Type: m2o
         * Primary Join:      UserService.user_id > User.id
         * Back Populates:    services """
        if 'user' not in self.DATA:
            self.DATA['user'] = self.fetch_m2o_single('User')
        return self.DATA['user']

    @user.setter
    def user(self, value):
        self.setattr('user', value)

    @property
    def user_fm(self):
        return self.DATA['user_fm']

    @user_fm.setter
    def user_fm(self, value):
        self.setattr('user_fm', value)

    @property
    def user_fm_name(self):
        return self.DATA['user_fm_name']

    @user_fm_name.setter
    def user_fm_name(self, value):
        self.setattr('user_fm_name', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)


class VersionList(EntityList):
    _entity_type_ = 'Version' # stupid
    entity_type = 'Version'

    # NOTIMPLEMENTED Version._thumbnail_data - o2o entitylist_method -------------------------------------------

    @property
    def customcolumns(self):
        """
         Version.customcolumns / CustomColumn.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > CustomColumn.version_id
         * Back Populates:    version """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CustomColumn',
		    relation_column = 'version_id',
		    backref_attr_on_parent = 'customcolumns'
        ).RESULT # type: CustomColumnList

    @property
    def cut_items(self):
        """
         Version.cut_items / CutItem.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > CutItem.version_id
         * Back Populates:    version """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'CutItem',
		    relation_column = 'version_id',
		    backref_attr_on_parent = 'cut_items'
        ).RESULT # type: CutItemList

    @property
    def cutlists(self):
        """
         Version.cutlists / Cutlist.versions

         * Relationship Type: m2m
         * Primary Join:      Version.id > Cutlist.versions
         * Back Populates:    versions """
        x = self._fetch_many_to_many(other_type='Cutlist',
                                     here_backref='cutlists',
                                     there_backref='versions',
                                     jointable='x_Version_Cutlist')
        return x

    @property
    def media(self):
        """
         Version.media / Media.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > Media.version_id
         * Back Populates:    version """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Media',
		    relation_column = 'version_id',
		    backref_attr_on_parent = 'media'
        ).RESULT # type: MediaList

    # NOTIMPLEMENTED Version.movie - o2o entitylist_method -------------------------------------------

    @property
    def notes(self):
        """
         Version.notes / Note.versions

         * Relationship Type: m2m
         * Primary Join:      Version.id > Note.versions
         * Back Populates:    versions """
        x = self._fetch_many_to_many(other_type='Note',
                                     here_backref='notes',
                                     there_backref='versions',
                                     jointable='x_Note_Version')
        return x

    @property
    def play_items(self):
        """
         Version.play_items / PlayItem.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > PlayItem.version_id
         * Back Populates:    version """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'PlayItem',
		    relation_column = 'version_id',
		    backref_attr_on_parent = 'play_items'
        ).RESULT # type: PlayItemList

    @property
    def playlists(self):
        """
         Version.playlists / Playlist.versions

         * Relationship Type: m2m
         * Primary Join:      Version.id > Playlist.versions
         * Back Populates:    versions """
        x = self._fetch_many_to_many(other_type='Playlist',
                                     here_backref='playlists',
                                     there_backref='versions',
                                     jointable='x_Version_Playlist')
        return x

    @property
    def projects(self):
        """
         Version.project / Project.versions

         * Relationship Type: m2o
         * Primary Join:      Version.project_id > Project.id
         * Back Populates:    versions """
        return self._fetch_child_links_m2o('Project', 'project_id')

    @property
    def renderjobs(self):
        """
         Version.renderjobs / Renderjob.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > Renderjob.version_id
         * Back Populates:    version """
        return FetchOneToMany(
		    entity = self,
		    link_type = 'Renderjob',
		    relation_column = 'version_id',
		    backref_attr_on_parent = 'renderjobs'
        ).RESULT # type: RenderjobList

    @property
    def sequences(self):
        """
         Version.sequence / Sequence.versions

         * Relationship Type: m2o
         * Primary Join:      Version.sequence_id > Sequence.id
         * Back Populates:    versions """
        return self._fetch_child_links_m2o('Sequence', 'sequence_id')

    @property
    def shots(self):
        """
         Version.shot / Shot.versions

         * Relationship Type: m2o
         * Primary Join:      Version.shot_id > Shot.id
         * Back Populates:    versions """
        return self._fetch_child_links_m2o('Shot', 'shot_id')

    @property
    def takes(self):
        """
         Version.take / Take.versions

         * Relationship Type: m2o
         * Primary Join:      Version.take_id > Take.id
         * Back Populates:    versions """
        return self._fetch_child_links_m2o('Take', 'take_id')


class VersionEntity(Entity):
    _entity_type_ = 'Version' # stupid
    entity_type = 'Version'

    @property
    def _errors(self):
        return self.DATA['_errors']

    @_errors.setter
    def _errors(self, value):
        self.setattr('_errors', value)

    @property
    def _filetypes(self):
        return self.DATA['_filetypes']

    @_filetypes.setter
    def _filetypes(self, value):
        self.setattr('_filetypes', value)

    @property
    def _metadata(self):
        return self.DATA['_metadata']

    @_metadata.setter
    def _metadata(self, value):
        self.setattr('_metadata', value)

    @property
    def _render_passes(self):
        return self.DATA['_render_passes']

    @_render_passes.setter
    def _render_passes(self, value):
        self.setattr('_render_passes', value)

    @property
    def _thumbnail(self):
        return self.DATA['_thumbnail']

    @_thumbnail.setter
    def _thumbnail(self, value):
        self.setattr('_thumbnail', value)

    # NOTIMPLEMENTED Version._thumbnail_data - o2o entity_method -------------------------------------------

    @property
    def audio(self):
        return self.DATA['audio']

    @audio.setter
    def audio(self, value):
        self.setattr('audio', value)

    @property
    def audio_offset(self):
        return self.DATA['audio_offset']

    @audio_offset.setter
    def audio_offset(self, value):
        self.setattr('audio_offset', value)

    @property
    def blast_version(self):
        return self.DATA['blast_version']

    @blast_version.setter
    def blast_version(self, value):
        self.setattr('blast_version', value)

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Version.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Version.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def current(self):
        return self.DATA['current']

    @current.setter
    def current(self, value):
        self.setattr('current', value)

    @property
    def customcolumns(self):
        """
         Version.customcolumns / CustomColumn.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > CustomColumn.version_id
         * Back Populates:    version """
        if 'customcolumns' not in self.DATA:
            x = self._fetch_one_to_many('CustomColumn',
                                     relation_column='version_id',
                                     backref_attr_on_parent='customcolumns')
            self.DATA['customcolumns'] = x
        return self.DATA['customcolumns']

    @customcolumns.setter
    def customcolumns(self, value):
        self.setattr('customcolumns', value)

    @property
    def cut_items(self):
        """
         Version.cut_items / CutItem.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > CutItem.version_id
         * Back Populates:    version """
        if 'cut_items' not in self.DATA:
            x = self._fetch_one_to_many('CutItem',
                                     relation_column='version_id',
                                     backref_attr_on_parent='cut_items')
            self.DATA['cut_items'] = x
        return self.DATA['cut_items']

    @cut_items.setter
    def cut_items(self, value):
        self.setattr('cut_items', value)

    @property
    def cutlists(self):
        """
         Version.cutlists / Cutlist.versions

         * Relationship Type: m2m
         * Primary Join:      Version.id > Cutlist.versions
         * Back Populates:    versions """
        if 'cutlists' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Cutlist',
                                         here_backref='cutlists',
                                         there_backref='versions',
                                         jointable='x_Version_Cutlist')
            self.DATA['cutlists'] = x
        return self.DATA['cutlists']

    @cutlists.setter
    def cutlists(self, value):
        self.setattr('cutlists', value)

    @property
    def date_dnxhd(self):
        return self.DATA['date_dnxhd']

    @date_dnxhd.setter
    def date_dnxhd(self, value):
        self.setattr('date_dnxhd', value)

    @property
    def date_fullres(self):
        return self.DATA['date_fullres']

    @date_fullres.setter
    def date_fullres(self, value):
        self.setattr('date_fullres', value)

    @property
    def date_h264(self):
        return self.DATA['date_h264']

    @date_h264.setter
    def date_h264(self, value):
        self.setattr('date_h264', value)

    @property
    def date_proxy(self):
        return self.DATA['date_proxy']

    @date_proxy.setter
    def date_proxy(self, value):
        self.setattr('date_proxy', value)

    @property
    def deep(self):
        return self.DATA['deep']

    @deep.setter
    def deep(self, value):
        self.setattr('deep', value)

    @property
    def has_dnxhd(self):
        return self.DATA['has_dnxhd']

    @has_dnxhd.setter
    def has_dnxhd(self, value):
        self.setattr('has_dnxhd', value)

    @property
    def has_fullres(self):
        return self.DATA['has_fullres']

    @has_fullres.setter
    def has_fullres(self, value):
        self.setattr('has_fullres', value)

    @property
    def has_h264(self):
        return self.DATA['has_h264']

    @has_h264.setter
    def has_h264(self, value):
        self.setattr('has_h264', value)

    @property
    def has_proxy(self):
        return self.DATA['has_proxy']

    @has_proxy.setter
    def has_proxy(self, value):
        self.setattr('has_proxy', value)

    @property
    def head(self):
        return self.DATA['head']

    @head.setter
    def head(self, value):
        self.setattr('head', value)

    @property
    def height(self):
        return self.DATA['height']

    @height.setter
    def height(self, value):
        self.setattr('height', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def layer(self):
        return self.DATA['layer']

    @layer.setter
    def layer(self, value):
        self.setattr('layer', value)

    @property
    def length(self):
        return self.DATA['length']

    @length.setter
    def length(self, value):
        self.setattr('length', value)

    @property
    def master(self):
        return self.DATA['master']

    @master.setter
    def master(self, value):
        self.setattr('master', value)

    @property
    def media(self):
        """
         Version.media / Media.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > Media.version_id
         * Back Populates:    version """
        if 'media' not in self.DATA:
            x = self._fetch_one_to_many('Media',
                                     relation_column='version_id',
                                     backref_attr_on_parent='media')
            self.DATA['media'] = x
        return self.DATA['media']

    @media.setter
    def media(self, value):
        self.setattr('media', value)

    @property
    def missing_frameranges(self):
        return self.DATA['missing_frameranges']

    @missing_frameranges.setter
    def missing_frameranges(self, value):
        self.setattr('missing_frameranges', value)

    # NOTIMPLEMENTED Version.movie - o2o entity_method -------------------------------------------

    @property
    def movie_date(self):
        return self.DATA['movie_date']

    @movie_date.setter
    def movie_date(self, value):
        self.setattr('movie_date', value)

    @property
    def movie_outdated(self):
        return self.DATA['movie_outdated']

    @movie_outdated.setter
    def movie_outdated(self, value):
        self.setattr('movie_outdated', value)

    @property
    def name(self):
        return self.DATA['name']

    @name.setter
    def name(self, value):
        self.setattr('name', value)

    @property
    def newest(self):
        return self.DATA['newest']

    @newest.setter
    def newest(self, value):
        self.setattr('newest', value)

    @property
    def notes(self):
        """
         Version.notes / Note.versions

         * Relationship Type: m2m
         * Primary Join:      Version.id > Note.versions
         * Back Populates:    versions """
        if 'notes' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Note',
                                         here_backref='notes',
                                         there_backref='versions',
                                         jointable='x_Note_Version')
            self.DATA['notes'] = x
        return self.DATA['notes']

    @notes.setter
    def notes(self, value):
        self.setattr('notes', value)

    @property
    def oldest(self):
        return self.DATA['oldest']

    @oldest.setter
    def oldest(self, value):
        self.setattr('oldest', value)

    @property
    def path_base(self):
        return self.DATA['path_base']

    @path_base.setter
    def path_base(self, value):
        self.setattr('path_base', value)

    @property
    def path_movie(self):
        return self.DATA['path_movie']

    @path_movie.setter
    def path_movie(self, value):
        self.setattr('path_movie', value)

    @property
    def path_root(self):
        return self.DATA['path_root']

    @path_root.setter
    def path_root(self, value):
        self.setattr('path_root', value)

    @property
    def play_items(self):
        """
         Version.play_items / PlayItem.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > PlayItem.version_id
         * Back Populates:    version """
        if 'play_items' not in self.DATA:
            x = self._fetch_one_to_many('PlayItem',
                                     relation_column='version_id',
                                     backref_attr_on_parent='play_items')
            self.DATA['play_items'] = x
        return self.DATA['play_items']

    @play_items.setter
    def play_items(self, value):
        self.setattr('play_items', value)

    @property
    def playlists(self):
        """
         Version.playlists / Playlist.versions

         * Relationship Type: m2m
         * Primary Join:      Version.id > Playlist.versions
         * Back Populates:    versions """
        if 'playlists' not in self.DATA:
            x = self._fetch_many_to_many(other_type='Playlist',
                                         here_backref='playlists',
                                         there_backref='versions',
                                         jointable='x_Version_Playlist')
            self.DATA['playlists'] = x
        return self.DATA['playlists']

    @playlists.setter
    def playlists(self, value):
        self.setattr('playlists', value)

    @property
    def project(self):
        """
         Version.project / Project.versions

         * Relationship Type: m2o
         * Primary Join:      Version.project_id > Project.id
         * Back Populates:    versions """
        if 'project' not in self.DATA:
            self.DATA['project'] = self.fetch_m2o_single('Project')
        return self.DATA['project']

    @project.setter
    def project(self, value):
        self.setattr('project', value)

    @property
    def project_id(self):
        return self.DATA['project_id']

    @project_id.setter
    def project_id(self, value):
        self.setattr('project_id', value)

    @property
    def projectname(self):
        return self.DATA['projectname']

    @projectname.setter
    def projectname(self, value):
        self.setattr('projectname', value)

    @property
    def renderjobs(self):
        """
         Version.renderjobs / Renderjob.version

         * Relationship Type: o2m
         * Primary Join:      Version.id > Renderjob.version_id
         * Back Populates:    version """
        if 'renderjobs' not in self.DATA:
            x = self._fetch_one_to_many('Renderjob',
                                     relation_column='version_id',
                                     backref_attr_on_parent='renderjobs')
            self.DATA['renderjobs'] = x
        return self.DATA['renderjobs']

    @renderjobs.setter
    def renderjobs(self, value):
        self.setattr('renderjobs', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def rotate(self):
        return self.DATA['rotate']

    @rotate.setter
    def rotate(self, value):
        self.setattr('rotate', value)

    @property
    def seqname(self):
        return self.DATA['seqname']

    @seqname.setter
    def seqname(self, value):
        self.setattr('seqname', value)

    @property
    def sequence(self):
        """
         Version.sequence / Sequence.versions

         * Relationship Type: m2o
         * Primary Join:      Version.sequence_id > Sequence.id
         * Back Populates:    versions """
        if 'sequence' not in self.DATA:
            self.DATA['sequence'] = self.fetch_m2o_single('Sequence')
        return self.DATA['sequence']

    @sequence.setter
    def sequence(self, value):
        self.setattr('sequence', value)

    @property
    def sequence_id(self):
        return self.DATA['sequence_id']

    @sequence_id.setter
    def sequence_id(self, value):
        self.setattr('sequence_id', value)

    @property
    def shot(self):
        """
         Version.shot / Shot.versions

         * Relationship Type: m2o
         * Primary Join:      Version.shot_id > Shot.id
         * Back Populates:    versions """
        if 'shot' not in self.DATA:
            self.DATA['shot'] = self.fetch_m2o_single('Shot')
        return self.DATA['shot']

    @shot.setter
    def shot(self, value):
        self.setattr('shot', value)

    @property
    def shot_id(self):
        return self.DATA['shot_id']

    @shot_id.setter
    def shot_id(self, value):
        self.setattr('shot_id', value)

    @property
    def shotname(self):
        return self.DATA['shotname']

    @shotname.setter
    def shotname(self, value):
        self.setattr('shotname', value)

    @property
    def size(self):
        return self.DATA['size']

    @size.setter
    def size(self, value):
        self.setattr('size', value)

    @property
    def source_in(self):
        return self.DATA['source_in']

    @source_in.setter
    def source_in(self, value):
        self.setattr('source_in', value)

    @property
    def source_out(self):
        return self.DATA['source_out']

    @source_out.setter
    def source_out(self, value):
        self.setattr('source_out', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def step(self):
        return self.DATA['step']

    @step.setter
    def step(self, value):
        self.setattr('step', value)

    @property
    def tagstr(self):
        return self.DATA['tagstr']

    @tagstr.setter
    def tagstr(self, value):
        self.setattr('tagstr', value)

    @property
    def tail(self):
        return self.DATA['tail']

    @tail.setter
    def tail(self, value):
        self.setattr('tail', value)

    @property
    def take(self):
        """
         Version.take / Take.versions

         * Relationship Type: m2o
         * Primary Join:      Version.take_id > Take.id
         * Back Populates:    versions """
        if 'take' not in self.DATA:
            self.DATA['take'] = self.fetch_m2o_single('Take')
        return self.DATA['take']

    @take.setter
    def take(self, value):
        self.setattr('take', value)

    @property
    def take_id(self):
        return self.DATA['take_id']

    @take_id.setter
    def take_id(self, value):
        self.setattr('take_id', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Version.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Version.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def version_number(self):
        return self.DATA['version_number']

    @version_number.setter
    def version_number(self, value):
        self.setattr('version_number', value)

    @property
    def width(self):
        return self.DATA['width']

    @width.setter
    def width(self, value):
        self.setattr('width', value)


class WorkList(EntityList):
    _entity_type_ = 'Work' # stupid
    entity_type = 'Work'


class WorkEntity(Entity):
    _entity_type_ = 'Work' # stupid
    entity_type = 'Work'

    @property
    def code(self):
        return self.DATA['code']

    @code.setter
    def code(self, value):
        self.setattr('code', value)

    @property
    def comment(self):
        return self.DATA['comment']

    @comment.setter
    def comment(self, value):
        self.setattr('comment', value)

    @property
    def created_at(self):
        return self.DATA['created_at']

    @created_at.setter
    def created_at(self, value):
        self.setattr('created_at', value)

    @property
    def created_by(self):
        """
         Work.created_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Work.created_by_id > User.id
         * Back Populates:    None """
        if 'created_by' not in self.DATA:
            self.DATA['created_by'] = self._get_one_sided('created_by', 'User', )
        return self.DATA['created_by']

    @created_by.setter
    def created_by(self, value):
        self.setattr('created_by', value)

    @property
    def created_by_id(self):
        return self.DATA['created_by_id']

    @created_by_id.setter
    def created_by_id(self, value):
        self.setattr('created_by_id', value)

    @property
    def created_by_str(self):
        return self.DATA['created_by_str']

    @created_by_str.setter
    def created_by_str(self, value):
        self.setattr('created_by_str', value)

    @property
    def date(self):
        return self.DATA['date']

    @date.setter
    def date(self, value):
        self.setattr('date', value)

    @property
    def day(self):
        return self.DATA['day']

    @day.setter
    def day(self, value):
        self.setattr('day', value)

    @property
    def fm(self):
        return self.DATA['fm']

    @fm.setter
    def fm(self, value):
        self.setattr('fm', value)

    @property
    def fm_activity_ended(self):
        return self.DATA['fm_activity_ended']

    @fm_activity_ended.setter
    def fm_activity_ended(self, value):
        self.setattr('fm_activity_ended', value)

    @property
    def fm_activity_id(self):
        return self.DATA['fm_activity_id']

    @fm_activity_id.setter
    def fm_activity_id(self, value):
        self.setattr('fm_activity_id', value)

    @property
    def fm_activity_label(self):
        return self.DATA['fm_activity_label']

    @fm_activity_label.setter
    def fm_activity_label(self, value):
        self.setattr('fm_activity_label', value)

    @property
    def fm_category_label(self):
        return self.DATA['fm_category_label']

    @fm_category_label.setter
    def fm_category_label(self, value):
        self.setattr('fm_category_label', value)

    @property
    def fm_employee_id(self):
        return self.DATA['fm_employee_id']

    @fm_employee_id.setter
    def fm_employee_id(self, value):
        self.setattr('fm_employee_id', value)

    @property
    def fm_project_id(self):
        return self.DATA['fm_project_id']

    @fm_project_id.setter
    def fm_project_id(self, value):
        self.setattr('fm_project_id', value)

    @property
    def fm_project_name(self):
        return self.DATA['fm_project_name']

    @fm_project_name.setter
    def fm_project_name(self, value):
        self.setattr('fm_project_name', value)

    @property
    def fm_username(self):
        return self.DATA['fm_username']

    @fm_username.setter
    def fm_username(self, value):
        self.setattr('fm_username', value)

    @property
    def hours(self):
        return self.DATA['hours']

    @hours.setter
    def hours(self, value):
        self.setattr('hours', value)

    @property
    def id(self):
        return self.DATA['id']

    @id.setter
    def id(self, value):
        self.setattr('id', value)

    @property
    def qs_meta(self):
        return self.DATA['qs_meta']

    @qs_meta.setter
    def qs_meta(self, value):
        self.setattr('qs_meta', value)

    @property
    def retired(self):
        return self.DATA['retired']

    @retired.setter
    def retired(self, value):
        self.setattr('retired', value)

    @property
    def sheet_day_1(self):
        return self.DATA['sheet_day_1']

    @sheet_day_1.setter
    def sheet_day_1(self, value):
        self.setattr('sheet_day_1', value)

    @property
    def sheet_day_10(self):
        return self.DATA['sheet_day_10']

    @sheet_day_10.setter
    def sheet_day_10(self, value):
        self.setattr('sheet_day_10', value)

    @property
    def sheet_day_11(self):
        return self.DATA['sheet_day_11']

    @sheet_day_11.setter
    def sheet_day_11(self, value):
        self.setattr('sheet_day_11', value)

    @property
    def sheet_day_12(self):
        return self.DATA['sheet_day_12']

    @sheet_day_12.setter
    def sheet_day_12(self, value):
        self.setattr('sheet_day_12', value)

    @property
    def sheet_day_13(self):
        return self.DATA['sheet_day_13']

    @sheet_day_13.setter
    def sheet_day_13(self, value):
        self.setattr('sheet_day_13', value)

    @property
    def sheet_day_14(self):
        return self.DATA['sheet_day_14']

    @sheet_day_14.setter
    def sheet_day_14(self, value):
        self.setattr('sheet_day_14', value)

    @property
    def sheet_day_15(self):
        return self.DATA['sheet_day_15']

    @sheet_day_15.setter
    def sheet_day_15(self, value):
        self.setattr('sheet_day_15', value)

    @property
    def sheet_day_16(self):
        return self.DATA['sheet_day_16']

    @sheet_day_16.setter
    def sheet_day_16(self, value):
        self.setattr('sheet_day_16', value)

    @property
    def sheet_day_17(self):
        return self.DATA['sheet_day_17']

    @sheet_day_17.setter
    def sheet_day_17(self, value):
        self.setattr('sheet_day_17', value)

    @property
    def sheet_day_18(self):
        return self.DATA['sheet_day_18']

    @sheet_day_18.setter
    def sheet_day_18(self, value):
        self.setattr('sheet_day_18', value)

    @property
    def sheet_day_19(self):
        return self.DATA['sheet_day_19']

    @sheet_day_19.setter
    def sheet_day_19(self, value):
        self.setattr('sheet_day_19', value)

    @property
    def sheet_day_2(self):
        return self.DATA['sheet_day_2']

    @sheet_day_2.setter
    def sheet_day_2(self, value):
        self.setattr('sheet_day_2', value)

    @property
    def sheet_day_20(self):
        return self.DATA['sheet_day_20']

    @sheet_day_20.setter
    def sheet_day_20(self, value):
        self.setattr('sheet_day_20', value)

    @property
    def sheet_day_21(self):
        return self.DATA['sheet_day_21']

    @sheet_day_21.setter
    def sheet_day_21(self, value):
        self.setattr('sheet_day_21', value)

    @property
    def sheet_day_22(self):
        return self.DATA['sheet_day_22']

    @sheet_day_22.setter
    def sheet_day_22(self, value):
        self.setattr('sheet_day_22', value)

    @property
    def sheet_day_23(self):
        return self.DATA['sheet_day_23']

    @sheet_day_23.setter
    def sheet_day_23(self, value):
        self.setattr('sheet_day_23', value)

    @property
    def sheet_day_24(self):
        return self.DATA['sheet_day_24']

    @sheet_day_24.setter
    def sheet_day_24(self, value):
        self.setattr('sheet_day_24', value)

    @property
    def sheet_day_25(self):
        return self.DATA['sheet_day_25']

    @sheet_day_25.setter
    def sheet_day_25(self, value):
        self.setattr('sheet_day_25', value)

    @property
    def sheet_day_26(self):
        return self.DATA['sheet_day_26']

    @sheet_day_26.setter
    def sheet_day_26(self, value):
        self.setattr('sheet_day_26', value)

    @property
    def sheet_day_27(self):
        return self.DATA['sheet_day_27']

    @sheet_day_27.setter
    def sheet_day_27(self, value):
        self.setattr('sheet_day_27', value)

    @property
    def sheet_day_28(self):
        return self.DATA['sheet_day_28']

    @sheet_day_28.setter
    def sheet_day_28(self, value):
        self.setattr('sheet_day_28', value)

    @property
    def sheet_day_29(self):
        return self.DATA['sheet_day_29']

    @sheet_day_29.setter
    def sheet_day_29(self, value):
        self.setattr('sheet_day_29', value)

    @property
    def sheet_day_3(self):
        return self.DATA['sheet_day_3']

    @sheet_day_3.setter
    def sheet_day_3(self, value):
        self.setattr('sheet_day_3', value)

    @property
    def sheet_day_30(self):
        return self.DATA['sheet_day_30']

    @sheet_day_30.setter
    def sheet_day_30(self, value):
        self.setattr('sheet_day_30', value)

    @property
    def sheet_day_31(self):
        return self.DATA['sheet_day_31']

    @sheet_day_31.setter
    def sheet_day_31(self, value):
        self.setattr('sheet_day_31', value)

    @property
    def sheet_day_4(self):
        return self.DATA['sheet_day_4']

    @sheet_day_4.setter
    def sheet_day_4(self, value):
        self.setattr('sheet_day_4', value)

    @property
    def sheet_day_5(self):
        return self.DATA['sheet_day_5']

    @sheet_day_5.setter
    def sheet_day_5(self, value):
        self.setattr('sheet_day_5', value)

    @property
    def sheet_day_6(self):
        return self.DATA['sheet_day_6']

    @sheet_day_6.setter
    def sheet_day_6(self, value):
        self.setattr('sheet_day_6', value)

    @property
    def sheet_day_7(self):
        return self.DATA['sheet_day_7']

    @sheet_day_7.setter
    def sheet_day_7(self, value):
        self.setattr('sheet_day_7', value)

    @property
    def sheet_day_8(self):
        return self.DATA['sheet_day_8']

    @sheet_day_8.setter
    def sheet_day_8(self, value):
        self.setattr('sheet_day_8', value)

    @property
    def sheet_day_9(self):
        return self.DATA['sheet_day_9']

    @sheet_day_9.setter
    def sheet_day_9(self, value):
        self.setattr('sheet_day_9', value)

    @property
    def sheet_month(self):
        return self.DATA['sheet_month']

    @sheet_month.setter
    def sheet_month(self, value):
        self.setattr('sheet_month', value)

    @property
    def sheet_year(self):
        return self.DATA['sheet_year']

    @sheet_year.setter
    def sheet_year(self, value):
        self.setattr('sheet_year', value)

    @property
    def status(self):
        return self.DATA['status']

    @status.setter
    def status(self, value):
        self.setattr('status', value)

    @property
    def updated_at(self):
        return self.DATA['updated_at']

    @updated_at.setter
    def updated_at(self, value):
        self.setattr('updated_at', value)

    @property
    def updated_by(self):
        """
         Work.updated_by / User.None

         * Relationship Type: one_sided
         * Primary Join:      Work.updated_by_id > User.id
         * Back Populates:    None """
        if 'updated_by' not in self.DATA:
            self.DATA['updated_by'] = self._get_one_sided('updated_by', 'User', )
        return self.DATA['updated_by']

    @updated_by.setter
    def updated_by(self, value):
        self.setattr('updated_by', value)

    @property
    def updated_by_id(self):
        return self.DATA['updated_by_id']

    @updated_by_id.setter
    def updated_by_id(self, value):
        self.setattr('updated_by_id', value)

    @property
    def updated_by_str(self):
        return self.DATA['updated_by_str']

    @updated_by_str.setter
    def updated_by_str(self, value):
        self.setattr('updated_by_str', value)

    @property
    def user_id(self):
        return self.DATA['user_id']

    @user_id.setter
    def user_id(self, value):
        self.setattr('user_id', value)

ProjectList._repr_columns = [
    'id', 'name', 'code', 'status', 'project_type', 'technique', 'year', 'path_root']
AssetList._repr_columns = [
    'id', 'type', 'code', 'status', 'path_root', 'updated_at']
ShotList._repr_columns = [
    'id', 'code', 'cut_in', 'cut_out', 'cut_duration', 'project', 'sequence', 'updated_at']
TaskList._repr_columns = [
    'id','code','status','link_type','usernames', 'bid_days','remaining','worked']

GalleryList = AssetfileList
GalleryEntity = AssetfileEntity
