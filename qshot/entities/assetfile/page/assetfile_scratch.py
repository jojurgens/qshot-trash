"""
Temp moved functionality here, to facilitate live code reload
"""
# Removed a LOT of ugly old code from here - last seen in 9f467554407f0e1c774631a66b58b07a9b273bcb


##from assetfile_page import *
##import assetfile_page


if 1:
	def _loadGalleryPage(self,
	                     entities=None,
	                     clear=True,
	                     caller='Assetfile-page',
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
		self.toolBar.entitiesLoaded(entities)

		##import pprint
		##print 'FUCKBALL'
		##pprint.pformat(conditions)