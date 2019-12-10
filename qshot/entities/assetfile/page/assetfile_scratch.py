"""
Temp moved functionality here, to facilitate live code reload
"""
from assetfile_page import *


if 1:
	def gigaLoad(self,
	             filters = None,
	             FILTER_GETTER_HACK = None,
	             parentEntities=None,
	             clear=True,
	             force=False,
	             inject=None,
	             maintain_selection=True,
	             caller='Assetfile-page',
	             injectRows2018 = False,
	             step=''):
##		if injectRows2018:
##			raise qshot.exc.ArgumentError('injectRows2018 not supported by this method. Call grid loader method directly')

		toolbarFilters = self.PAGEDADDY.get_filters('Assetfile_build_query')
		ugly_old_toolbar = toolbarFilters['link_type']!='Asset' or parentEntities

		# Ugly hacking: For galleries embedded in other pages, parentEntities
		# are whichever entities (usually assets or shots) were selected in the
		# parent grid. If this is on the task page, it'll be the linked entity;
		# not the task itself.
		##if parentEntities:
		##	if parentEntities[0]['entity_type']=='Task':
		##		self.PAGEDADDY.step = parentEntities[0]['step']
		##
		##		# What the HELL is this stupid Page.current_entities for?
		##		self.PAGEDADDY.daFuck = []
		##		step = []
		##		for e in parentEntities:
		##			id_key = e['link_type'].lower()+'_id'
		##			# man, this makes no sense
		##			self.PAGEDADDY.daFuck.append(
		##				{'entity_type': e['link_type'],
		##				 'project_id': e['project_id'],
		##				 'projectname': e['projectname'],
		##				 'id': e[id_key]})
		##	else:
		##		self.PAGEDADDY.step = ''
		##		# man, this makes no sense
		##		self.PAGEDADDY.daFuck = parentEntities
		##		self.currentEntities = parentEntities

		thisIsStupidShit = getattr(self.PAGEDADDY, 'daFuck', None)
		if thisIsStupidShit:
			assert thisIsStupidShit==parentEntities

		# pass step, parentEntities, etc to query builder. This is just grotesque incompetence
		if ugly_old_toolbar:
			conditions = get_gallery_conditions(step = self.PAGEDADDY.step,
				                                parentEntities = thisIsStupidShit,
				                                filters = filters,
				                                project_id = self.pageConfig.project['id'],
				                                show_latest_version = self.PAGEDADDY.toolBar.show_latest_version.isChecked(),
				                                ugly_old_toolbar = ugly_old_toolbar)
		else:
			assert filters is None
			# Ugly hack - call SideBar's getFilters method here, rather than
			# having caller do it. This makes it easier to set a breakpoint and
			# debug this mess
			try:
				conditions = FILTER_GETTER_HACK()
			except:
				conditions = {'conditions':{'conditions': [['link_type', 'is', 'Asset']]}} # idiot
				self._loadlog.error('FILTER_GETTER_HACK')

		self.page.pageGrid.LOADER.load17(conditions,
		                                 clear = clear,
		                                 force = force,
		                                 inject = inject,
		                                 caller = caller)
		self.page.widget.setCursor(Qt.ArrowCursor)
		return parentEntities # emit on loaded


	def _loadGalleryPage(self,
	                     entities=None,
	                     clear=True,
	                     #force=False,
	                     #inject=None,
	                     #maintain_selection=True,
	                     caller='Assetfile-page',
	                     #step=''
	                     ):
		self._log.info("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		isSubTab = self.config_page['is_subtab']
		conditions = None

		if not isSubTab:
			toolbarFilters = self.toolBar.getGalleryToolbarFilters('_loadGalleryPage')
			conditions = self.sidebar.getSidebarFilters()
			if not conditions:
				conditions = {'conditions': {'conditions': [], 'operator': 'all'}}
			conditions['conditions']['conditions'].extend([
			    ['project_id', 'is', self.project['id']],
			    ['link_type', 'is', toolbarFilters['link_type']]])

		else:
			if not entities:
				self.pageGrid.clear()
				return
			links = dict((x,[]) for x in ('asset', 'shot', 'sequence'))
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
					from qshot.api.cache import SeqShotCache
					shots = SeqShotCache.get(entities[0]['id'])
					links['shot'].extend([s['id'] for s in shots])
				else:
					for entity in entities:
						for typ in ('Asset', 'Sequence', 'Shot'):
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
						conditions = {
					        'conditions': [
					            link_conditions,
					            toolbar_conditions],
					        'operator': 'all'}
				else:
					conditions = link_conditions

		if not conditions:
			self.pageGrid.clear()
		else:
			self.pageGrid.LOADER.load17(conditions)
		return

		if 0:
			# This Gallery is a subtab panel in another page (usually Asset, Shot
			# or Task). Just get the toolbar filters, and restrict to entities
			# selected in parent page
			#toolbarFilters = self.PAGEDADDY.get_filters('Assetfile_build_query')
			toolbarFilters = self.toolBar.get_filters(caller)
			toolbarFilters.pop('link_type', None) # ekk

			# Ugly hacking: For galleries embedded in other pages, parentEntities
			# are whichever entities (usually assets or shots) were selected in the
			# parent grid. If this is on the task page, it'll be the linked entity;
			# not the task itself.
			if entities[0]['entity_type']=='Task':
				#self.PAGEDADDY.step = parentEntities[0]['step']
				#self.PAGEDADDY.daFuck = []
				entities_by_type = {}
				for e in parentEntities:
					link_column = e['link_type'].lower()+'_id'
					entities_by_type.setdefault(link_column, [])
					entities_by_type[link_column] =1
					# man, this makes no sense
					self.PAGEDADDY.daFuck.append(
				        {'entity_type': e['link_type'],
				         'project_id': e['project_id'],
				         'projectname': e['projectname'],
				         'id': e[id_key]})


		else:
			filters = self._getGalleryPageFilters()

		linkType = self._toggleLinkTypeHack()

		if linkType=='Asset':
			self.sidebar.setEnabled(True)
			self._on_sidebar_filters_changed('load2')

		entities = self.loadManager.gigaLoad(clear=True, force=force,
		                                     inject=inject, caller=caller,
		                                     FILTER_GETTER_HACK=self._getGalleryPageFilters,
		                                     parentEntities=entities)
		if entities:
			# PROJECTNAME_UGLY_HACK is used by Gallery's Type menu
			# the way that hash dict is set upstairs is very ugly
			if entities[0]['entity_type']=='Project':
				self.toolBar.filter_type.PROJECTNAME_UGLY_HACK = entities[0]['code']
			else:
				self.toolBar.filter_type.PROJECTNAME_UGLY_HACK = entities[0]['projectname']