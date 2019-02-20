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
		if injectRows2018:
			raise qshot.exc.ArgumentError('injectRows2018 not supported by this method. Call grid loader method directly')

		toolbarFilters = self.PAGEDADDY.get_filters('Assetfile_build_query')
		ugly_old_toolbar = toolbarFilters['link_type']!='Asset' or parentEntities

		# Ugly hacking:
		# Current parentEntities are whichever parentEntities were selected in the parent grid.
		# If this is on the task page, it'll be the linked entity; not the task itself.
		if parentEntities:
			if parentEntities[0]['entity_type']=='Task':
				self.PAGEDADDY.step = parentEntities[0]['step']
				self.PAGEDADDY.current_entities = []
				step = []
				for e in parentEntities:
					id_key = e['link_type'].lower()+'_id'
					# man, this makes no sense
					self.PAGEDADDY.current_entities.append(
						{'entity_type': e['link_type'],
						 'project_id': e['project_id'],
						 'projectname': e['projectname'],
						 'id': e[id_key]})
			else:
				self.PAGEDADDY.step = ''
				# man, this makes no sense
				self.PAGEDADDY.current_entities = parentEntities
				self.currentEntities = parentEntities

		thisIsStupidShit = self.PAGEDADDY.current_entities

		# pass step, parentEntities, etc to query builder. This is just grotesque incompetence
		if ugly_old_toolbar:
			conditions = get_gallery_conditions(step = self.PAGEDADDY.step,
				                                currentEntities = thisIsStupidShit,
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
	                     force=False,
	                     inject=None,
	                     maintain_selection=True,
	                     caller='Assetfile-page',
	                     step=''):
		self._log.info("%s.load() - caller: %s" % (self.__class__.__name__, caller))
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