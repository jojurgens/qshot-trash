"""
Temp moved functionality here, to facilitate live code reload
"""
# Removed a LOT of ugly old code from here - last seen in 9f467554407f0e1c774631a66b58b07a9b273bcb
import qshot
if 1:
	def _loadGalleryPage(self,
	                     entities=None,
	                     clear=True,
	                     caller='Assetfile-page',
	                     ):
		self._log.debug("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		isSubTab = self.config_page['is_subtab']
		conditions = None

		if not isSubTab:
			# main Gallery oage. Get filters from sidebar
			toolbarFilters = self.toolBar.getGalleryToolbarFilters('_loadGalleryPage')
			conditions = self.sidebar.getSidebarFilters() if self.sidebar else {}
			if not conditions:
				conditions = {'conditions': {'conditions': [], 'operator': 'all'}}

			if toolbarFilters['link_type']=='Project':
				# From api branch - not tested, so...
				qshot.RAISE_HELL('test this!')
				conditions['conditions']['conditions'].extend([
					{'conditions': [['link_type', 'is', 'Project'],
									['project_id', 'is', self.project['id']],
				                    ['show_in_project_gallery', 'is', True]],
				     'operator': 'any'}])
			else:
				conditions['conditions']['conditions'].append(
				    ['project_id', 'is', self.project['id']])

				if not conditions.pop('folderPanelHack', None):
					conditions['conditions']['conditions'].append(
					    ['link_type', 'is', toolbarFilters['link_type']])

		elif not entities:
			self.pageGrid._clearGrid()
			1
		else:
			if entities[0]['entity_type']=='Project':
				cond = {
					'operator': 'all',
					'conditions': [
						['project_id', 'is', entities[0]['id']],
						['show_in_project_gallery', 'is', True]]}
				self.pageGrid.LOADER.load17(cond, force=True)
				return

			if entities[0]['entity_type']=='Task':
				link_clauses = []
				for task in entities: # This produces separate clauses per step for the same asset. Optimize some other day...
					link_type = task['link_type']
					link_clauses.append([
							[link_type.lower()+'_id', 'is', task[link_type.lower()+'_id']],
							['step', 'is', task['step']]])
				if len(link_clauses)==1:
					link_conditions = {'conditions': link_clauses[0], 'operator': 'all'}
				else:
					link_clauses2 = [{'conditions': clause, 'operator': 'all'} for clause in link_clauses]
					link_conditions = {'conditions': link_clauses2, 'operator': 'any'}
			else:
				links = dict((x,[]) for x in ('asset', 'shot', 'sequence',
											  'slate', 'smlightsetup'))
				if entities[0]['entity_type']=='Assetfile':
					# This is the 'Related images' tab in the Gallery page.
					# Show related images (other items belonging to the same Assetfile
					# as the selected one, perhaps also step)
					for entity in entities:
						link_type = entity['link_type']
						###if link_type=='Project':
						##	# Selected item in parent page belongs to Project gallery,
						##	# in which case we'll want to load related images for the
						##	# shot or asset this item belongs
						for typ in ('asset', 'sequence', 'shot'):
							pk = typ+'_id'
							if entity[pk]:
								links[typ].append(entity[pk])
				else:
					if entities[0]['entity_type']=='Sequence':
						# Shithack - we'll fix this in Qshot 3.5 wityh proper relational queries!
						from qshot.api.cache import _SeqShotCache
						shots = _SeqShotCache.get(entities[0]['id'])
						links['shot'].extend([s['id'] for s in shots])
					else:
						for entity in entities:
							for typ in ('Asset', 'Sequence', 'Shot', 'Slate', 'SmLightSetup'):
								if entity['entity_type']==typ:
									links[typ.lower()].append(entity['id'])

				if links:
					link_conditions = {'operator': 'any', 'conditions': []}
					for typ, ids in links.items():
						if ids:
							if len(ids)==1:
								ids = ids[0]
							link_conditions['conditions'].append([typ+'_id', 'is', ids])
					if len(link_conditions['conditions'])==1:
						link_conditions['operator'] = 'all'

			toolbar_filters = self.toolBar.getGalleryToolbarFilters('_loadGalleryPage')
			toolbar_filters.pop('link_type', None)
			toolbar_conditions = []

			for code, operator, column in (
		        ('date_added', 'larger_or_equal', 'created_at'),
		        ('path', 'contains', 'path_origin'),
		        ('status', 'is',  'status'),
		        ('step', 'is', 'step'),
		        ('shots', 'is', 'shot_id'),
		        ('tagstr', 'contains', 'tagstr')):
				if toolbar_filters.get(code):
					toolbar_conditions.append([column, operator, toolbar_filters[code]])

			if toolbar_conditions:
				if len(link_conditions['conditions'])==1:
					conditions = {
				        'conditions': toolbar_conditions + link_conditions['conditions'],
				        'operator': 'all'}
				else:
					if isinstance(link_conditions, dict):
						toolbar_conditions = {'conditions': toolbar_conditions, 'operator': 'all'}
					conditions = {
						'conditions': [
							link_conditions,
							toolbar_conditions],
						'operator': 'all'}
			else:
				conditions = link_conditions

		if not conditions or conditions=={'conditions': [], 'operator': 'any'}:
			#2023-10 bug/change - suddenly not getting empty conditions
			self.pageGrid._clearGrid()
		else:
			# fixMe: @3038309230 Page._loadGalleryPage has already cleared page
			#        so need to force load even if filters haven't changed
			self.pageGrid.LOADER.load17(conditions, force=True)
		self.toolBar.entitiesLoaded(entities)