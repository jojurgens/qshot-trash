from qshot import RELX

def fetch_linked(entities, *args, **kwargs):
	link_type = entities[0]['entity_type'] # assert all same

	relation_column = kwargs.get('relation_column', link_type.lower()+'_id')

	if any([relation_column not in x for x in entities]):
		raise qshot.UserError('Not all entities in list contain %s' % relation_column)

	ids = map(str, [x[relation_column] for x in entities if x[relation_column]])

	filters = kwargs.pop('filters',[])
	filters.append([relation_column,'is',ids])
	other_side = _api.find(link_type, filters, **kwargs)
	return other_side


def __fetch_shots(entities, *args, **kwargs):
	"""

	Refactoring fetch_shots() - this version takes the same arguments as
	api.find() does.

	Fetch the shots that are linked to versions in list. To fetch everything,
	simply use `VersionList.shots` or `VersionEntity.shots` - this method is
	only necessary if filters and columns and shit.
	"""
	link_type = entities[0]['entity_type'].capitalize() # assert all same
	table = _api.m.TABLES.get('link_type')
	if not table:
		raise Exception('Unknown entity type: %s' % link_type)

	relation_column = kwargs.get('relation_column', link_type.lower()+'_id')
	if not hasattr(table, relation_column):
		raise qshot.SchemaError("%s has no column named %s" % (link_type, relation_column))

	other_side = fetch_linked('Shot', *args, **kwargs)

	orphans = [x for x in self._raw if not x['shot_id']]
	if orphans:
		print 'WARNING: Orphan Version:', [x['id'] for x in orphans]

	_base.merge_parents_children(other_side, None,
                                 self, 'shot', 'shot_id')
	return other_side


def __get_parent(self, parent_type, use_cache=True, caller=''):
	"""
	Task.shot
	"""
	link_column = parent_type.lower()
	schema = self._meta['schema'][link_column]
	assert schema['type'] == 'RelationshipProperty'
	assert schema['collection'] == 'list'
	assert not schema.get('many_to_many') == 'list'

	if not use_cache or not hasattr(self, RELX+link_column):
		parent_ent = _find_one(parent_type,
	                           id=self[link_column+'_id'])
		self.set_relationship_attr(link_column, parent_ent, use_list=False)
		return parent_ent
	return self[RELX+link_column]


def __fetch_children(self, child_type,
                        relation_column='',
                        use_cache = False,
                        set_attribute = True,
                        set_backref  =True,
                        backref_attribute=''):
	link_column = child_type.lower() + 's'                                  # versions
	relation_column = relation_column or self.entity_type.lower()+'_id'     # take_id

	if use_cache and hasattr(self, RELX+link_column):
		return self[RELX+link_column]

	other_side = _find(child_type,
                       [[relation_column, 'is', self.id]],
                       query_name = 'q::fetch_children')

	if set_attribute:
		self.set_relationship_attr(link_column, other_side)                 # Take.versions

	if set_backref is not False:
		backref_attribute = backref_attribute or self.entity_type.lower()   # take
		for oth in other_side:
			oth.set_relationship_attr(backref_attribute, self)              # Version.take = self
	return other_side


def __merge_parents_children(parents, attr_on_parent, children, attr_on_child, match_on):

	import entitylist as ent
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
		children_grouped_by_parent.setdefault(child[match_on], [])
		children_grouped_by_parent[child[match_on]].append(child)

	for parent in parents:
		parents_children = children_grouped_by_parent.get(parent['id'], [])
		if attr_on_parent:
			parent.set_relationship_attr(attr_on_parent,
			                             children_grouped_by_parent.get(parent['id'], []),
			                             use_list = True) # eg Sequence.shots = ShotList
		if attr_on_child:
			for child in parents_children:
				child.set_relationship_attr(attr_on_child, parent)              # eg Shot.sequence = Sequence


def __add_some_shit_and_make_nice(self, map_to_entity=True):
		len(self)
		for row in self._raw:
			row['entity_type'] = self.entity_type
		if self._raw:
			import cache as _api_cache
			tm = time.time()
			for row in self._raw:
				if self.entity_type != 'Project'\
				   and 'project_id' in row:
					if row['project_id']:
						row['project'] = self.projectcache.get(row['project_id'])
					else:
						row['project'] = None
					if 'projectname' not in row and row['project']:
						row['projectname'] = row['project']['code']
			self._timing['projectcache'] = time.time()-tm


		tm = time.time()
		ENTITIES = False
		if self.__entity_class__ and map_to_entity:
			for i, x in enumerate(self._raw):
				if _qshot.QGRID_ENTITY:
					if not isinstance(x, self.__entity_class__):
						self._raw[i] = self.__entity_class__(x)
		self._timing['init entities'] = round(time.time()-tm, 3)

		tm = time.time()
		self._by_id = {}
		self._by_code_ = {}
		has_code = all(['code' in x for x in self._raw])
		has_id   = all(['id'   in x for x in self._raw])

		for i, x in enumerate(self._raw):
			if has_id:
				self._by_id[x['id']] = x
			if has_code:
				self._by_code_[x['code']] = x