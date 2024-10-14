from __future__ import print_function, absolute_import
import time

from sqlalchemy.orm import class_mapper

import qshot as _qshot
from qshot.qsix import map2
if 'api2' in __file__:
	RELX = ''
else:
	RELX = _qshot.RELX
RELX2 = ''
from qshot import constants as c
from qshot.sql import model as m
from qshot.sql.config import TABLES_JOIN as _TABLES_JOIN
from qshot.sql.schema import SCHEMA as _SCHEMA
from ._base import Operators as op
from . import cache
from .find import _fnd, find_one as _find_one
from . import db as _db

if _qshot.TYPE_CHECKING: # pragma: no cover
	from .entitylist_base import Entity, EntityList


# MOVE_RELATIONS------------------------------------------------------------
class FetchOneToMany(object):
	"""
    Fetch data from a one-to-many relationship between two entities.

    For example, if we access the ``shots`` propertry on a ``Sequence``
    entity, this automatically runs this class, fetches all shots linked to
    given sequence, and sets the ``shots`` property on the sequence object.



    Args:
        entity (``api.Entity`` or ``api.EntityList``):
           The entity for which to fetch the relationship. For example *Sequence*.
           If it's an ``EntityList`` object, related records are fetched for all members of the list.
        link_type (str):
           The type of entity for which to fetch the relationship data. For example *shots*.
        filters (dict, optional):
           Additional filters to apply to fetch request fetched data.
        relation_column (str, optional):
          The name of the column that represents the relationship. Defaults is empty, in which
          case we'll assume that the column name is a plural version of the link type -
          for examle *Shot* > *shots*.
        set_attribute (bool, optional):
          Whether to set the attribute on the parent entity. Defaults to True
          if no custom filters are specified. For example, this will set a `shots`
          property on the `SequenceEntity` object.
        set_backref (bool, optional):
           Whether to set the back-reference on the child entities.
           For example, when fetching shots belonging to a sequence, a *sequence*
           attribute is set on each shot object.
        backref_attr_on_parent (str, optional):
           The name of the back-reference attribute on the parent entity. Defaults to ''.
        columns (list, optional):
           The columns to include in the fetched data. Defaults to None, in which case *all* columns are returned.
	"""
	def __init__(self,
				 entity, # type: Entity | EntityList
				 link_type, # type: str
				 filters = None,
				 relation_column = '',
				 set_attribute = True,
				 set_backref = True,
				 backref_attr_on_parent = '',
				 columns = None,
				 #backref_attr_on_child = '',
				 ):
		# FIXME: backref_attr_on_parent is a stupid arg name, but should it be
		# backref or back_populates? Actually, it's not an SqlALchemy concept
		# at all, so we can call it whatever we want!

		# Import required modules
		import qshot.sql.util.introspect as _introspect # avoid circular dependency
		from .entitylist_base import EntityList, Entity

		# Validate input arguments
		assert isinstance(link_type, str), TypeError('link_type')
		if isinstance(entity, EntityList) and entity._raw == []:
			raise Exception('this %s is empty' % entity.__class__.__name__)

		# Copy arguments and delete the original arguments to make the stack data
		#  cleaner when debugging
		loc = locals().copy()
		args = {k: loc[k] for k in (
		    'link_type', 'relation_column', 'set_attribute', 'set_backref', 'backref_attr_on_parent'
		)}
		del (link_type, relation_column, set_attribute, set_backref, backref_attr_on_parent)

		# attr_on_parent - eg entity=Shot, args['link_type']='Versioons' > Shot.tasks
		# Should use inspection for this
		attr_on_parent = (
			args['backref_attr_on_parent']
			or args['link_type'].lower()+'s'
		)

		# Ensure requested column is a one-to-many column
		# fixme: use schema for this
		_introspect.is_one_to_many(entity.entity_type, attr_on_parent, raise_on_error=True)

		# 2021: Used to magically sort versions by newest file date here,
		# but this was inconsistent with how find() and other fetch methods work
		# So for now, only use alphabetical sorting for asserting results
		# (37782b76a1e1fdb1e3f1e9e486cdb5610f59e174+1)

		if not args['relation_column']:
			# Set relation column name to default if none was specified
			args['relation_column'] = entity.entity_type.lower()+'_id' # shot_id
		if columns:
			# Ensure the relation column is included if user specified
			# list of columns to fetch
			columns.append(args['relation_column'])

		# Get the ids for this-side
		# Argument can be many things, list, dict - should have better way of figuring this out:
		if isinstance(entity, EntityList):
			this_side_ids = [x.id for x in entity]
		elif isinstance(entity, (Entity, m.Base)):
			this_side_ids = [entity.id]
		else:
			this_side_ids = [entity.DATA['id']]

		# Pass project as well, so that we can use project specific model
		# settings in query (deferred columns etc). For EntityLists, we only do
		# this if all members of EntityList belong to the same project
		project_arg = None
		if isinstance(entity, Entity) and entity.DATA.get('project_id'):
			project_arg = {
				'project': cache.ProjectCache.get(entity.DATA['project_id'])
			}
		elif isinstance(entity, EntityList):
			children_projects = set([x.project_id for x in entity._raw])
			if len(children_projects)==1:
				project_arg = {
					'project': cache.ProjectCache.get(entity._raw[0].project_id)
				}

		# Set default filter that restricts query to entities where relation column
		# has this entity's ID.
		#
		# For example, if `entity` is a shot and we're requesting versions, the
		# filter will be ['shot_id', 'is', entity.id(s)]. If user is passing
		# `filters`, we need to combine this with that relational filter
		relation_filter = [
			args['relation_column'], op.IS, this_side_ids
		]

		if filters:
			# User has specified filters to limit what linked entities to fetch.
			# Do not set relation column on this side (one), since fetched results (many)
			# mostlikely aren't ALL relatives
			args['set_attribute'] = False

			# Combine relation filter with user-provided filters
			if isinstance(filters, dict):
				final_filter = {
					'conditions': [relation_filter, filters]
				}
			else:
				final_filter = filters[:]
				final_filter.append(relation_filter)
		else:
			final_filter = [relation_filter]

		find_args = {
			'entity_type':  args['link_type'],
			'magic':        final_filter,
			'columns':      columns,
			'query_name':   'q::_fetch_one_to_many'}
		del project_arg

		# Do the database query
		other_side = _fnd(**find_args)

		if args['set_attribute'] or args['set_backref']:
			self._set_attr(
				entity = entity,
				attr_on_parent = attr_on_parent,
				other_side = other_side,
				**args
			)

		self.RESULT = other_side
		self.filters = final_filter
		self.args = args

	def _set_attr(self,
				  entity, # type: Entity | EntityList
				  attr_on_parent, # type: str
				  relation_column, # type: str
				  set_attribute, # type: bool
				  set_backref, # type: bool
				  other_side, # type: EntityList
				  **swallow
				  ):
		"""
		Given an ``Entity`` or ``EntityList``, a relationship attribute name,
		set the relationship attribute on the entity with the given attribute
		name to the given other side.

		:param entity: the Entity or EntityList whose relationship attribute will be set
		:param attr_on_parent: the name of the relationship attribute on the this side
		:param relation_column: The name of the column that represents the relationship
		:param set_attribute: Whether to set the attribute on the parent entity (this object - the one side).
		:param set_backref: Whether to set the back-reference on the child entities (the many side)
		:param other_side: the other side of the relationship to set on the entity
		"""
		from .entitylist_base import EntityList, Entity

		# Get the SqlA relationship property
		prop = class_mapper(m.TABLES[entity.entity_type]).get_property(attr_on_parent) # type: RelationshipProperty

		if isinstance(entity, Entity):
			# This is used when fetching from Entity, not EntityList
			if set_attribute:
				entity.set_relationship_attr(attr_on_parent, other_side)          # Shot.entity > VersionList
			if set_backref:
				for oth in other_side:
					oth.set_relationship_attr(prop.back_populates, entity)        # Version.shot > Shot

		elif set_attribute or set_backref:
			# Merge sequence and shots, so that each shot has a sequence entry,
			# and each sequence has shots entry
			# >>> merge_parents_children(one_list, one_key, many_list, many_key, match_on)

			merge = {
				'parents':        entity,
				'children':       other_side,
				'attr_on_parent': None,
				'attr_on_child':  None,
				'match_on':       relation_column,
				'_other_type_debug':   other_side.entity_type
			}
			# this is other_side.entity_type, set by _fetch_one_to_many__set_attr
			# just sone stuoid debug that we'll remove soon

			if set_attribute:
				merge['attr_on_parent'] = attr_on_parent

			if set_backref:
				# If attr_on_parent is `Shot.tasks`, for example, attr_on_child is `Task.shots`
				merge['attr_on_child'] = prop.back_populates
			merge_parents_children(**merge)

		if isinstance(entity, EntityList) and set_attribute:
			# Store all the fetched relatives on EntityList, so that we can get them fast later.
			# For example Shot.assets, Asset.shots
			# Todo: What if backref_name isn't just {entity_type + s}?
			# this isnt actually used anywhere, is it?
			assert isinstance(other_side, EntityList)
			entity._fetched_children[attr_on_parent] =  other_side



class FetchManyToMany(object):

	_FUNKY_SPEEDUP_REFACTOR = True
	def __init__(self, entity, other_type, columns=None, **kwargs):#, return_class=None, back_merge=False):
		"""
		Fetch entities that are linked to entities on this side in a many to many
		relationship.

		For example, when `self` is a list of shots and `other_type` is Asset,
		each shot entry is populated with an `asset` prtoperty, and so on.
		Explain more later.

		Currently this only takes the other side's type as argument, which
		assumes that the linked columns will always be named Shot.assets/Asset.shots
		or similar.

		other_type (str) - Entity type that we want to fetch. For example assets
			 or notes if `self` is a shot.
		here_backref (str) - Optional, not implemented. When `self` is *Task*
			and `other_type` is *User*, this is automatically set to `users`.
			This only needs to be specified when using none-standard column names.
		there_backref (str) - Optional, not implemented. The same on the other
			 side of the relationship - for example User.tasks
		"""
		from .entitylist_base import EntityList

		# Add lots of timing code to try to figure out what's slow
		TIMING = {'TOTAL': time.time(), 'tm': time.time()}
		def _timing(what):
			TIMING[what] = time.time() - TIMING['tm']
			TIMING['tm'] = time.time()
		_timing('_a0')

		if isinstance(entity, EntityList):
			this_by_id = dict((s.DATA['id'], s) for s in entity)
		else:
			this_by_id = {entity.DATA['id']: entity}
		this_ids = list(this_by_id.keys()) # fuck you Python 3

		if not this_ids:
			from . import entitylist
			entitylist_class, entity_class = entitylist.ENTITY_CLASSES[other_type]
			self.RESULT = entitylist_class(empty=True)
			return # entitylist_class(empty=True)

		#----------------------- GET LINKED ENTITIES ---------------------------
		# todo: could use linked entities here

		there_backref = entity.entity_type.lower()+'s'# eg 'tasks' (User.tasks)
		here_backref  = other_type.lower()+'s'        # eg 'users' (Task.users)


		# `all_linked_entities` - join query that fetches entities on other side
		# that are linked to entities on this side, without regard to which should
		# be linked to which on this side

		# `_fnd('User', ['tasks>#>Task.id', op.IS, [98297,98298,98299]])`
		# produces a query like this:
		#     SELECT * FROM `User`
		#     	INNER JOIN `x_Task_User` AS `x_Task_User_1` ON `User`.id = `x_Task_User_1`.`User_id`
		#     	INNER JOIN `Task` ON `Task`.id = `x_Task_User_1`.`Task_id`
		#     WHERE (`User`.retired != 1
		#     		OR `User`.retired IS NULL)
		#     	AND `Task`.id IN (98297,98298,98299))
		#     	GROUP BY `User`.id ORDER BY `User`.code

		ugliness = there_backref + c.JOIN_OPERATOR + entity.entity_type+'.id'

		# Constructing a query with thousands of ids in clause is crazy slow,
		# so we gonna hack real good here - just construct a fake clause, then
		# format it and replace with real ids in querystring text
		# FixMe: Is it still slow in Sqa 1.3+?
		if self._FUNKY_SPEEDUP_REFACTOR:
			# join2 - eg ['tasks>#>Task.id', op.IS, [1, 2, 3]]
			all_linked_entities_filters = [[ugliness, op.IS, [123, 456, 789, 666]]]
		else:
			all_linked_entities_filters = [[ugliness, op.IS, this_ids]]

		# FIXME: filters are emptied out by QuerySet
		FIND_TIMING = []
		all_linked_entities = _fnd(
			other_type, all_linked_entities_filters,
			query_name='q::fetch_many_to_many',
			qq_columns = columns,
			timing = FIND_TIMING
		)
		TIMING['all_linked_entities - find/query'] = FIND_TIMING

		if not all_linked_entities._raw is None:
			_qshot.RAISE_HELL('How the hell did this get executed?')

		if self._FUNKY_SPEEDUP_REFACTOR:
			querystring = all_linked_entities.format_query()
			querystring = querystring.replace(
				'123, 456, 789, 666', ','.join(map2(str, this_ids))
			)
			all_linked_entities.execute(querystring=querystring)
		else:
			all_linked_entities.execute()

		TIMING['all_linked_entities'] = all_linked_entities._timing
		all_linked_entities._timing = TIMING

		# ----------------------------------------------------------------------
		"""
		Do a join query to get the ids for entities on the other side.
		For example:

		SELECT `Task`.id AS this_id, `User`.id AS other_id
			   FROM `User`
				   INNER JOIN `x_Task_User` ON `User`.id = `x_Task_User`.`User_id`
				   INNER JOIN  `Task` ON `Task`.id = `x_Task_User`.`Task_id`
			   WHERE (`User`.retired != 1 OR `User`.retired IS NULL)
				   AND `Task`.id IN (98297,98298,98299)
		"""
		self._fetch_many_to_many_PART2(
			entity, other_type, this_ids, _timing, TIMING,
			EntityList, all_linked_entities, here_backref
		)

		self.RESULT = all_linked_entities

	def _fetch_many_to_many_PART2(self,
								  entity, # type: Entity
								  other_type, # type: str
								  this_ids, # type: list[int]
								  _timing,  # function FetchManyToMany.__init__.<locals>._timing
								  TIMING,  # type: dict
								  EntityList,
								  all_linked_entities, # type: EntityList
								  here_backref # type: str
								  ):

		jointable          = _TABLES_JOIN[(entity.entity_type, other_type)]
		jointable_this_col = entity.entity_type+'_id'
		jointable_othr_col = other_type+'_id'

		format_values = dict(this = entity.entity_type,
		                     other = other_type,
		                     jointable = jointable,
		                     jointable_this_col = jointable_this_col,
		                     jointable_othr_col = jointable_othr_col,
		                     this_side_ids = ','.join(map2(str, this_ids)))
		m2m_query = (
		    '\nSELECT `{this}`.id AS this_id, `{other}`.id AS other_id'
		    '\n       FROM `{other}`'
		    '\n           INNER JOIN `{jointable}` ON `{other}`.id = `{jointable}`.`{jointable_othr_col}`'
		    '\n           INNER JOIN  `{this}` ON `{this}`.id = `{jointable}`.`{jointable_this_col}`'
		    '\n       WHERE (`{other}`.retired != 1 OR `{other}`.retired IS NULL)'
		    '\n           AND `{this}`.id IN ({this_side_ids})').format(**format_values)
		m2m_result, m2m_timing = _db.execute_query(m2m_query, return_timing=True)
		_timing('m2m_query')
		TIMING['m2m_query_count'] = len(m2m_result)
		TIMING['m2m_query_timing'] = m2m_timing

		if isinstance(entity, EntityList):
			this_by_id  = {x.DATA['id']: x for x in entity} # all linked users, keyed by id
		else:
			this_by_id = {entity.DATA['id']: entity}

		other_by_id = {x.DATA['id']: x for x in all_linked_entities} # all linked users, keyed by id

		connect_other_to_this = {} # dict of {'task_id': [user_id, user_id]}
		for rel in m2m_result:
			# m2m_result is pairs of ids - eg Task.id, User.id
			connect_other_to_this.setdefault(rel['this_id'], [])
			connect_other_to_this[rel['this_id']].append(rel['other_id'])

		for this_id, other_ids in connect_other_to_this.items():
			if not other_ids:
				raise Exception('not other_ids')

			other_entities = []
			for other_id in other_ids:
				other_entities.append(other_by_id[other_id])

			this_entity = this_by_id[this_id]
			# Set, eg, task.users to [<User bobby>, <User.billy>
			this_entity.set_relationship_attr(here_backref, other_entities,
			                                  other_type=other_type)
		_timing('connect_other_to_this')

		# Now we've connected existing `other_type` entities to entities in this
		# list, but for those that had no result, we need to set an empty
		# attribute.

		# For example, if fetching tasks on a shotlist, shot.tasks will be set
		# on each shot where corresponding tasks were found. But we must set
		# also set shot.tasks=[] on the ones without match.
		if isinstance(entity, EntityList):
			for x in entity:
				if here_backref not in x.DATA:
					# todo: Return empty list of type here?
					x.DATA[here_backref] = []
		else:
			if here_backref not in entity.DATA:
				assert len(all_linked_entities)==0
				entity.DATA[here_backref] = []

		if isinstance(entity, EntityList):
			# Store all the fetched relatives on EntityList, so that we can get them fast later.
			# For example Shot.assets, Asset.shots
			# Todo: What if backref_name isn't just {entity_type + s}?
			assert isinstance(all_linked_entities, EntityList)
			entity._fetched_children[here_backref] =  all_linked_entities
		assert not isinstance(all_linked_entities, list)

		TIMING['TOTAL'] = time.time()-TIMING['TOTAL']
		TIMING.pop('tm')

		return all_linked_entities
	# end _fetch_many_to_many()


class _Base(object):

	def __init__(self): # pragma: no cover
		# Never actually called - this is just to avoid annoying type hint warnings
		_qshot.RAISE_HELL('Oh no, it was called after all!')
		self.DATA = {}
		self.entity_type = ''

	_call_counter = 0
	_projectcache = None

	@property
	def projectcache(self): # pragma: no cover
		_qshot.RAISE_HELL('projectcache property')
		if not self._projectcache:
			self._projectcache = cache.ProjectCache()
		return self._projectcache

	def _fetch_one_to_many(self,
						   link_type, # type: str
						   filters = None,
						   relation_column = '',
						   set_attribute = True,
						   set_backref = True,
						   backref_attr_on_parent = '',
						   columns = None,
						   #backref_attr_on_child = '',
						   ):
		args = {k: v for k, v in locals().items() if k != 'self'}
		fetchy = FetchOneToMany(entity=self, **args)
		return fetchy.RESULT
	_fetch_one_to_many.__doc__ = FetchOneToMany.__doc__

	def _fetch_many_to_many(self, other_type, columns=None, **kwargs):#, return_class=None, back_merge=False):
		fetchy = FetchManyToMany(entity=self, other_type=other_type, columns=columns, **kwargs)
		return fetchy.RESULT

class EntityRelations(_Base):

	def _get_one_sided(self, # type: Entity
					   link_column, # type: str
					   remote_type, # type: str
					   remote_column = '',
					   use_cache=True,
					   caller=''):
		"""
		For ecample: ::

		   ``_get_one_sided(link_column='created_by', remote_type='User',
		                    remote_column='created_by_id', use_cache=True)``
		"""
		# print("_get_one_sided('{link_column}', '{remote_type}', '{remote_column}', {use_cache})".format(**locals()))s
		if not remote_column:
			remote_column = link_column+'_id' # usually correct
		if not use_cache or link_column not in self.DATA:
			link_id = self.DATA[remote_column]
			if not link_id is None:
				parent_ent = _find_one(remote_type,
				                       id=self.DATA[link_column+'_id'])
			else:
				parent_ent = None
			self.set_relationship_attr(link_column, parent_ent, use_list=False)
		return self.DATA[link_column]

	def set_relationship_attr(self,  # type: Entity
							  key,  # type: str
							  value, # type: Entity | EntityList | list[Entity]
							  use_list = False,
							  other_type = '',
	                          _other_type_debug=''):#, inject_hack_shit=False):
		"""
		for example: ::

		  set_relationship_attr(key='tasks', other_type='Task', use_list=False, value=[<TaskEntity...>, <TaskEntity...>])
		  """
		##print("set_relationship_attr(key='{key}', other_type='{other_type}',"
		##	  " use_list={use_list}, value={value})"
		##	  .format(**locals()))

		from . import ENTITY_CLASSES, EntityList, Entity # avoid circular imports

		# Ugly debug ...................................................................
		key = self._set_relationship_attr_debug(key, use_list, other_type, _other_type_debug)

		if isinstance(value, list):
			if other_type:
				# User has specified which Entity class to map this to
				cls = ENTITY_CLASSES[other_type][0]
				entlist = cls(empty=True)
				entlist._raw = value
				value = entlist

		if use_list:
			# maybe this is only done by merge_parents_children()?

			# $list_class bugfix
			# Passing EntityList instance with no members would lead to
			# attr being set as [], which is not what we may expect in other places
			# FIXME: Empty EntityLists are being created by a few methods as well -
			# TaskMixin.tasks(), ShotParentMixin.shots(). Should clean up

			if isinstance(value, EntityList):
				elist = value
			elif not value:
				elist = []
			else:
				entitylist_class, entity_class = ENTITY_CLASSES[value[0]['entity_type']]
				if not isinstance(value, entitylist_class):
					for i, ent in enumerate(value):
						# some kind of import problem here that makes isinstance fail
						##if not isinstance(ent, entity_class):
						if ent.__class__.__name__ != entity_class.__name__:
							value[i] = entity_class(ent)
				elist = value[0].__entitylist_class__()
				elist._dicts_to_entities(value, debug_doobidoobie='set_relationship_attr')
			self.DATA[RELX2+key] = elist
			return elist
		else:
			if not (isinstance(value, (Entity, EntityList))
			        or (isinstance(value, list)
			            and (len(value[0])==1 or isinstance(value[0], Entity)))):
				# Not sure what this is good for, but looks like we may receive the
				# wrong datatype some times. Only seen this with the Qube statisticcs
				# Pandas script, where value was None. Seems calling qshot.RAISE_HELL
				# here when that happens may cause infinite recursion, so don't do that!
				_qshot.RAISE_HELL('whats this then: %s' % type(value))
				pass
			self.DATA[RELX2+key] = value
			return value

	def _set_relationship_attr_debug(self, key, use_list, other_type, _other_type_debug):
		from . import EntityList

		if RELX and key.startswith(RELX):
			# That shit is deprecated, yo
			_qshot.RAISE_HELL("Entity.set_relationship_attr() - key shouldn't start with underscore") # pragma: no cover
			key = key[1:]

		if not use_list and isinstance(self, EntityList):
			_qshot.RAISE_HELL('huh?') # pragma: no cover

		column_schema = _SCHEMA[self.entity_type][key]
		m2m = column_schema['relationship_type'] == 'm2m'
		_schema_other_type = column_schema['relationship']['primaryjoin'][1][0]
		if m2m:
			_schema_other_type2 = _SCHEMA[self.entity_type][key]['relationship']['primaryjoin2'][1][0]

		if other_type and other_type != _schema_other_type:
			#_qshot.RAISE_HELL('_schema_other_type')
			# usually when there's a mismatch, _schema_other_type is a  join table
			if not _schema_other_type.lower().startswith('x_'):
				_qshot.RAISE_HELL('_schema_other_type') # pragma: no cover
			if m2m and other_type != _schema_other_type2:
				_qshot.RAISE_HELL('_schema_other_type2') # pragma: no cover

		if all([other_type, _other_type_debug]) and other_type != _other_type_debug:
			_qshot.RAISE_HELL('_other_type_debug') # pragma: no cover

		if isinstance(self, EntityList):
			_qshot.RAISE_HELL('Okay, so NOW you give me an EntityList: %s.%s' % (self.entity_type,key))
		return key

	##def _fetch_m2o_multi(entitylist, link_type, relation_column=''):#, attr_this_side=''):
	##	if isinstance(entitylist, EntityList) and entitylist._raw == []:
	##		return return_class(empty=True)
	##
	##	relation_column = relation_column or link_type.lower()+'_id'
	##	#attr_this_side = attr_this_side or _qshot.helpers.str_plural(link_type)
	##	linked_ids = [ent.DATA[relation_column] for ent in entitylist if ent.DATA[relation_column]]
	##	other_side = _fnd(link_type, [['id', op.IS, list(set(linked_ids))]])
	##
	##	merge_parents_children(parents = other_side,
	##						   attr_on_parent = None,  # o2o only
	##						   children = entitylist,
	##						   attr_on_child = link_type.lower(),
	##						   match_on = relation_column)
	##
	##	return other_side

	def fetch_m2o_single(entity, parent_type, use_cache=True, caller=''):
		"""
		Get linked entity from the many side of a one-to-many relationship.
		For example, on Shot, this lets us get the project or sequence that the
		shot belongs to.

		By default, once the related entity has been fetched, this method will
		return the previously fetched entity rather than querying the database
		each time, unless ``use_cache`` is ```False``.`
		
		# FixME: Some kind of n+1 warning system when this gets banged very rapidly
		"""
		#print("_getParent('{parent_type}', {use_cache})".format(**locals()))
		link_column = parent_type.lower()
		if not use_cache or link_column not in entity.DATA:
			link_id = entity.DATA[link_column+'_id']
			if link_id:
				parent_ent = _find_one(
					parent_type, id=entity.DATA[link_column+'_id']
				)
			else:
				parent_ent = None
			entity.set_relationship_attr(link_column, parent_ent, use_list=False)
		return entity.DATA[link_column]


class EntityListRelations(_Base):
	# MOVE_RELATIONS----------------------------------------------------------------
	def _fetch_child_links_m2o(self, link_type, relation_column=''):#, attr_this_side=''):
		from .entitylist_base import EntityList
		if isinstance(self, EntityList) and self._raw == []:
			# FixMe: Meant to return correct EntityList type here, even though it's empty.
			return return_class(empty=True)
			return []

		relation_column = relation_column or link_type.lower()+'_id'
		#attr_this_side = attr_this_side or _qshot.helpers.str_plural(link_type)
		linked_ids = [ent.DATA[relation_column] for ent in self if ent.DATA[relation_column]]
		other_side = _fnd(link_type, [['id', op.IS, list(set(linked_ids))]])

		merge_parents_children(
			parents = other_side,
			attr_on_parent = None,  # o2o only
			children = self,
			attr_on_child = link_type.lower(),
			match_on = relation_column
		)

		return other_side

# end MOVE_RELATIONS------------------------------------------------------------

# Maybe extract all fetch methods on entity to standalone functions?
##def _fetch_child_links_m2o(instance, link_type, relation_column=''):
##	return instance._fetch_child_links_m2o(link_type, relation_column)
##
##def _fetch_one_to_many(instance, link_type, relation_column=''):
##	return instance._fetch_one_to_many(link_type, relation_column)


def _get_fetch_method(this_type, is_list, col, filters=None):
	from ._entities import generate
	schema = _SCHEMA[this_type][col]
	rel = schema['relationship']
	pjoin_this_table, pjoin_this_column   = rel['primaryjoin'][0]
	pjoin_other_table, pjoin_other_column = rel['primaryjoin'][1]

	if schema['relationship_type'] == 'm2o':
		generate.m2o_column # debug
		funcname = '_fetch_child_links_m2o'
		args = {}

	elif schema['relationship_type'] == 'o2m':
		generate.o2m_column # debug
		funcname = '_fetch_one_to_many'
		args = {
			'link_type': pjoin_other_table,
			'relation_column': pjoin_other_column,
			'set_attribute': False, # filters not in (None, [], {})
			'set_backref': False # filters not in (None, [], {})
		}
	else:
		# m2m
		generate.m2m_column # debug

		# o2o
		# NOTIMPLEMENTED

		# one_sided
		generate.one_sided_column # debug

		raise NotImplemented('Relationship of type %s' % schema['relationship_type'])

	return funcname, args




def merge_parents_children(parents, attr_on_parent, children, attr_on_child, match_on,
						   list_class=None, _other_type_debug=None):
	# eg:
	#  'attr_on_parent': '_shots',
	#  'parents': ['<SequenceEntity 08_a-team (big_buck_bunny/469)>', '<SequenceEntity 09_tree_trunk (big_buck_bunny/470)>'],
	# {'attr_on_child': '_sequence',
	#  'children': ['<ShotEntity 08_a-team_001 (big_buck_bunny/1757)>', '<ShotEntity...],
	#  'match_on': 'sequence_id'}

	from . import entitylist as ent
	if not isinstance(parents, (ent.EntityList, list, tuple, set))\
	   or not isinstance(children, (ent.EntityList, list, tuple, set)):
		raise TypeError('Expected list/EntityList')

	"""
    dict of children grouped by parent's id (taken from child's `match_on` value)
    For example, when matching shots to sequences, `match_on` is Shot.sequence_id:

      {469: [<ShotEntity 08_a-team_001 (big_buck_bunny/1757)>,
             <ShotEntity 08_a-team_002 (big_buck_bunny/1758)> ...
       470: [<ShotEntity 09_tree_trunk_001 (big_buck_bunny/1777)>,
             <ShotEntity 09_tree_trunk_002 (big_buck_bunny/1778)>,
	"""
	children_grouped_by_parent = {}
	for child in children:
		# For example:
		#	child = Shot, match_on=sequence_id
		#	child = Task, match_on=shot_id
		children_grouped_by_parent.setdefault(child.DATA[match_on], [])
		children_grouped_by_parent[child.DATA[match_on]].append(child)

	for parent in parents:
		# For each parent entity, find children with matching id -
		# eg if parent is Sequence, find shots with matching sequence_id
		parents_children = children_grouped_by_parent.get(parent.DATA['id'], [])

		if list_class: # $list_class
			# Cast the list of children to the relevant EntityList class.
			# For example, Asset.tasks will be a TaskList instance
			parents_children2 = list_class()
			parents_children = parents_children2._dicts_to_entities(
				parents_children,
				debug_doobidoobie='merge_parents_children'
			)

		if attr_on_parent:
			parent.set_relationship_attr(attr_on_parent,
			                             parents_children,
			                             use_list = True,
			                             _other_type_debug = _other_type_debug) # eg Sequence.shots = ShotList
		if attr_on_child:
			for child in parents_children:
				child.set_relationship_attr(attr_on_child, parent)              # eg Shot.sequence = Sequence


# VERY deprecated!
class TaskMixin(object):
	"""Inherited by classes that need tasks - such as ShotList/ShotEntity, etc"""
	_debug_task_property = True # huh? some unittest thing, i think
	"""
	@property
	def tasks(self):
		_qshot.RAISE_HELL('DEPRECATED TaskMixin')
		from qshot import api2 as api # avoid circular imports
		if not len(self):
			x = api.TaskList(empty=True)
			assert len(x) == 0
			return x

		key = RELX+'tasks'
		if key not in self._fetched_children:
			result = self.fetch_tasks()
			self._fetched_children[key] = result
		else:
			result = self._fetched_children[key]

		self._debug_task_property = True
		return result
	"""
	# unittest 78393
	# todo: handle when empty shotlist, no tasks, etc
	# calls reader2._fetch_linked_tasks()
	def fetch_tasks(
		    self,
		    columns = 'all',
		    step = None,
		    status = None,
		    user = None,
		    print_ = False,
		    _inject_debug_data = None,
		    _return_locals = 'dev' not in __file__.lower(),
		    caller=''
		):
		"""Pretty sure this is totally redundant. Will deprecate this, but
		keeping it for a while since having an alternative way of fetching stuff
		is useful when unittesting"""
		from . import entitylist
		import qshot.gui.readers.task as taskread

		# todo, real filters! - maint.task_set_thumbnail_shot() needs better task fetching
		#from qshot.api import TaskList # circular import errors are the best!

		etype = self.entity_type.lower()

		if 'List' in str(self.__class__.__bases__[0]):
			entities = self
		else:
			entities = [self]

		TM = tm = time.time()
		taskresult = taskread.fetch_linked_tasks(
			self.entity_type, entities,
			step = step, status = status,
			user = user,
			columns = columns,
			caller = '_TaskMixin.fetch_tasks',
			_return_locals = _return_locals
		)
		all_tasks = entitylist.TaskList()
		if taskresult:
			all_tasks._dicts_to_entities(taskresult['data'])

		if _inject_debug_data:
			all_tasks._inject_debug_data = _inject_debug_data
			for t in all_tasks:
				t._inject_debug_data = _inject_debug_data
		if print_:
			print('    fetch_tasks A inject: %s sec' % (round(time.time()-tm, 3)))
		tm = time.time()

		# Merge tasks and shots so that tasks have a shot entry.
		# Whatabout shots.tasks - no it DOES NOT get; fetch methods should do that - I think...???!!!x@@x03
		# TODO 2016-06-27: Dont do this if we have any filters, or make it an option
		enttype = self.entity_type.lower()
		if step or status or user:
			# Possibly stupid: Setting task lists on parent entities when
			# using fetch method with arguments to get incomplete list of tasks.
			print('Warning: Merging incomplete tasklist into %s' % self.repr_object())

		merge_parents_children(parents        = entities,
							   attr_on_parent = RELX+'tasks',
							   children       = all_tasks,#taskresult['data'],
							   attr_on_child  = enttype,
							   match_on       = enttype+'_id',
							   list_class     = entitylist.TaskList) # $list_class
		if print_: # pragma: no cover
			print('    fetch_tasks B merge: %s sec' % (round(time.time()-tm, 3)))
			print('    fetch_tasks C cast: %s sec' % round(time.time()-tm, 3))
			print('fetch %i tasks: %s sec total' % (len(all_tasks), round(time.time()-TM, 3)))
		return all_tasks

	def get_tasks_by_step(self, step):
		"""Get list of tasks with given step."""
		self._debug_task_property = False
		return [t for t in self.tasks if t.step==step]

	def get_tasks_by_status(self, status):
		"""Get list of tasks with given status."""
		self._debug_task_property = False
		return [t for t in self.tasks if t.status==status]

