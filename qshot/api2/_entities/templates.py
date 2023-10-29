from __future__ import print_function

TEMPLATE_LABELS = False

# ------------------------------------------------------------------------------

HEADER = """# Auto generated code, do not edit

# If you've made changes to the database schema, first run qshot.sql.util.write_schema,
# then run qshot.api._entities.generate in order to update this file.

__all__ = [{all}]

from qshot.api.entity_relations import TaskMixin as _TaskMixin, FetchOneToMany
from qshot.api.entitylist_base import Entity, EntityList
"""

# ------------------------------------------------------------------------------

CLASS_ENTITYLIST = """\n
class {entity_type}List({baseclasses}):
    _entity_type_ = '{entity_type}' # stupid
    entity_type = '{entity_type}'"""

CLASS_ENTITY = """\n
class {entity_type}Entity({baseclasses}):
    _entity_type_ = '{entity_type}' # stupid
    entity_type = '{entity_type}'"""


METHOD = """
    @property
    def {colname}(self):
        return self.DATA['{colname}']

    @{colname}.setter
    def {colname}(self, value):
        self.setattr('{colname}', value)"""

METHOD_ENTITYLIST_M2O = '''
    @property
    def {colname-plural}(self):%s
        """{doc}"""
        return self._fetch_child_links_m2o('{link_type}', '{relation_column}')''' \
		% (' # METHOD_ENTITYLIST_M2O' if TEMPLATE_LABELS else '')

# ------------------------------------------------------------------------------

METHOD_ENTITY_M2O = '''
    @property
    def {colname}(self):%s
        """{doc}"""
        if '{colname}' not in self.DATA:
            self.DATA['{colname}'] = self.fetch_m2o_single('{Colname}')
        return self.DATA['{colname}']

    @{colname}.setter
    def {colname}(self, value):
        self.setattr('{colname}', value)''' \
		% (' # METHOD_ENTITY_M2O' if TEMPLATE_LABELS else '')


# Entity o2m (Sequence.shots, etc)
##    def tasks(self):
##        """
##         Asset.tasks / Task.asset
##
##         * Relationship Type: o2m
##         * Primary Join:      Asset.id > Task.asset_id
##         * Back Populates:    asset """
##        return FetchOneToMany(entity=self, link_type='Task',
##                              relation_column='asset_id', backref_attr_on_parent='tasks'
##                              ).RESULT # type: TaskList

METHOD_ENTITYLIST_O2M = '''
    @property
    def {colname}(self):%s
        """{doc}"""
        return FetchOneToMany(
		    entity = self,
		    link_type = '{child_type}',
		    relation_column = '{relation_column}',
		    backref_attr_on_parent = '{backref_attr_on_parent}'
        ).RESULT # type: {child_type}List''' \
		% (' # METHOD_ENTITYLIST_O2M' if TEMPLATE_LABELS else '')

# ------------------------------------------------------------------------------

METHOD_ENTITY_O2M = '''
    @property
    def {colname}(self):%s
        """{doc}"""
        if '{colname}' not in self.DATA:
            x = self._fetch_one_to_many('{child_type}',
                                     relation_column='{relation_column}',
                                     backref_attr_on_parent='{backref_attr_on_parent}')
            self.DATA['{colname}'] = x
        return self.DATA['{colname}']

    @{colname}.setter
    def {colname}(self, value):
        self.setattr('{colname}', value)''' \
		% (' # METHOD_ENTITY_O2M' if TEMPLATE_LABELS else '')

METHOD_ENTITYLIST_M2M = '''
    @property
    def {colname}(self):%s
        """{doc}"""
        x = self._fetch_many_to_many(other_type='{other_type}',
                                     here_backref='{here_backref}',
                                     there_backref='{there_backref}',
                                     jointable='{jointable}')
        return x'''\
		% (' # METHOD_ENTITYLIST_M2M' if TEMPLATE_LABELS else '')

# ------------------------------------------------------------------------------

METHOD_ENTITY_M2M = '''
    @property
    def {colname}(self):%s
        """{doc}"""
        if '{colname}' not in self.DATA:
            x = self._fetch_many_to_many(other_type='{other_type}',
                                         here_backref='{here_backref}',
                                         there_backref='{there_backref}',
                                         jointable='{jointable}')
            self.DATA['{colname}'] = x
        return self.DATA['{colname}']

    @{colname}.setter
    def {colname}(self, value):
        self.setattr('{colname}', value)''' \
		% (' # METHOD_ENTITY_M2M' if TEMPLATE_LABELS else '')

# ------------------------------------------------------------------------------

METHOD_ENTITY_ONE_SIDED = '''
    @property
    def {colname}(self):%s
        """{doc}"""
        if '{colname}' not in self.DATA:
            self.DATA['{colname}'] = self._get_one_sided('{colname}', '{remote_table}', )
        return self.DATA['{colname}']

    @{colname}.setter
    def {colname}(self, value):
        self.setattr('{colname}', value)''' \
		% (' # METHOD_ENTITY_ONE_SIDED' if TEMPLATE_LABELS else '')

# ------------------------------------------------------------------------------

FOOTER = """%s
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
"""  % (' #<footer>' if TEMPLATE_LABELS else '')
