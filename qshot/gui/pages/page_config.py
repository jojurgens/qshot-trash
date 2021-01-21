has_sidebar = 'Task Shot Asset Cut Movie Note Playlist Project Take Version'.split(' ')

has_subtabs = ('Task Shot Asset Assetfile Computer Movie Note Playlist Slate'
			   ' Project PublishFile Sequence Task Version SmUnitSetup SmLightSetup').split(' ')

has_notes = ['Asset', 'Sequence', 'Shot', 'Take', 'Version',
			 'Task', 'Note', 'Assetfile', 'Slate']

auto_load = ('Asset Computer Config Note Project PublishEvent Candidate'
			 ' PublishFile Qube Render Sequence Task User').split(' ')
show_all_when_no_filters = 'Asset Computer SmUnitSetup SmLightSetup'.split(' ')


has_movie       = ['Movie', 'Cut', 'Task']
has_text_search = ['Project', 'Asset', 'Shot', 'Task', 'Note', 'Version', 'Slate']
has_add_entity  = ['Shot', 'User','Asset','Sequence','Take', 'Task']
has_edit_entity = ['Take']
has_open_dir    = ['Asset','Sequence','Take','Shot','Version', 'Slate']
has_tabs        = ['Shot']
has_retire      = ['Asset', 'Shot', 'Version', 'Task','Take']
has_editMenu    = ['Shot']

grid_enableDrag = ['Asset', 'Assetfile', 'Version', 'Shot', 'Note', 'Movie', 'PublishFile', 'Take', 'Slate']
grid_acceptDrop = ['Asset', 'Assetfile', 'Sequence','Shot', 'Movie', 'Project', 'PublishFile', 'User', 'Slate']
grid_acceptEntityDrop = {
    # What kind of entity types can be dropped into various pages
    'Slate': ['Shot', 'Sequence', 'Slate'],
    'Shot': ['Asset'],
    'ShotGroup': ['Shot'],
    'Playlist': ['Shot', 'Version'],
    }
grid_thumbnailRatio = {
    'default': 1,
    'Project': 1.7777777,
    'PublishEvent': 1.7777777,
    'PublishFile': 1.7777777,
    'Shot': 1.7777777,
    'Scene': 1.7777777,
    'Sequence': 1.7777777,
    'Version': 1.7777777,
    'Take': 1.7777777,
    'Movie': 1.7777777,
    'Cut': 1.7777777
}

subtabs_explorer = ('Project', 'Asset', 'Sequence',  'Shot', 'Task', 'Take',
                    'Movie', 'Version', 'Slate')
subtabs_versions = ('Shot', 'Task', 'Take', 'Movie')
subtabs_gallery  = ('Project', 'Asset', 'Sequence', 'Task', 'Shot', 'Assetfile',
                    'Slate', 'SmUnitSetup', 'SmLightSetup')
subtabs_tasks    = ('Asset','Shot', 'Take', 'Version', 'Movie', 'Assetfile', 'Task') #, 'Slate'):'
subtabs_linked_asset_shot = ('Asset', 'Shot')
subtabs_info     = ('Shot', 'Asset', 'Sequence', 'Version', 'Task', 'Movie')


CONFIGS = dict((_k, _v) for _k, _v in globals().items() if not _k.startswith('_'))
CONFIGS['HAS_NOTES'] = has_notes


from qshot import sdict
import qshot.gui.pages.page_config
class PageConfig(sdict):
	#_pageTypeSpecific = {
	#    #'has_sidebar':     'Task Shot Asset Cut Movie Note Playlist Project Take Version'.split(' '),
    #    #
	#    #'has_subtabs':     ('Task Shot Asset Assetfile Computer Movie Note Playlist Slate'
	#    #                    ' Project PublishFile Sequence Task Version SmUnitSetup SmLightSetup').split(' '),
    #    #
    #    #
	#    #c.HAS_NOTES:       ['Asset', 'Sequence', 'Shot', 'Take', 'Version',
	#	#					'Task', 'Note', 'Assetfile', 'Slate'], # 'Scene', 'Playlist', 'Cut', 'Movie',
	#    #'auto_load':       ('Asset Computer Config Note Project PublishEvent Candidate'
	#    #                    ' PublishFile Qube Render Sequence Smcuts Task User').split(' '),
	#    #'has_movie':       ['Movie', 'Cut', 'Task'],
	#    #'has_text_search': ['Project', 'Asset', 'Shot', 'Task', 'Note', 'Version', 'Ticket'],
	#    #'has_add_entity':  ['Shot', 'User','Asset','Sequence','Take', 'Task'],
	#    #'has_edit_entity': ['Take'],
	#    #'has_open_dir':    ['Asset','Sequence','Take','Shot','Version', 'Slate'],
	#    #'has_tabs':        ['Shot'],
	#    #'has_retire':      ['Asset', 'Shot', 'Version', 'Task','Take'],
	#    #'has_editMenu':    ['Shot'],
	#    #'has_gallery': ['Project', 'Asset', 'Sequence', 'Shot', 'Take'],
	#    'grid': {
	#        'enableDragXXX': ['Asset', 'Assetfile', 'Version', 'Shot', 'Note', 'Movie', 'PublishFile', 'Take'],
	#        'acceptDropXXX': ['Asset', 'Assetfile', 'Sequence','Shot', 'Movie', 'Project', 'PublishFile', 'User', 'Slate'],
	#		'acceptEntityDrop': {
	#			# What kind of entity types can be dropped into various pages
	#			'Slate': ['Shot', 'Sequence'],
	#			'Shot': ['Asset'],
	#			'ShotGroup': ['Shot'],
	#			'Playlist': ['Shot', 'Version'],
	#			},
	#        'thumbnailRatio': {
	#            'default': 1,
	#            'Project': 1.7777777,
	#            'PublishEvent': 1.7777777,
	#            'PublishFile': 1.7777777,
	#            'Shot': 1.7777777,
	#            'Scene': 1.7777777,
	#            'Sequence': 1.7777777,
	#            'Version': 1.7777777,
	#            'Take': 1.7777777,
	#            'Movie': 1.7777777,
	#            'Cut': 1.7777777}
	#    }
	#}
	#_hideInSubtabs = [k for k in _pageTypeSpecific.keys() if k not in ('has_retire','has_editMenu')]
	_defaultValues = {
	    'sidebar_width': 280,
	}
	#_log = loggers.getLogger(__name__+'.PageConfig')

	def __init__(self, owner, config_page_passed, subTab,
		         gridConfig, config_global, config_overrides, pageArguments=None):
		if config_page_passed:
			# Why exactly aren't we allowing this? Are we using kwargs?
			qshot.RAISE_HELL('config_page_passed')
		del(config_page_passed)

		# Just grab some shit from parent page
		self.page_type = owner.page_type
		self.project = owner.project
		self.projectname = owner.projectname
		self.objectName2018 = owner.objectName2018
		self.config_global = owner.config_global

		#pageArguments2 = {}
		pageArguments_novalue = {}
		for k, v in pageArguments.items():
			if v is None:
				pageArguments_novalue[k] = v
				pageArguments.pop(k)
			else:
				self[k] = v
			##else:
			##	pageArguments2[k] = v

		self.classes = config_overrides.get('classes', {})
		self.is_subtab = subTab

		pageConfig = config_overrides.get('pageConfig2017', {})
		self._getGridConfig(pageConfig, config_overrides, owner, gridConfig)
		del(owner, config_overrides, subTab, gridConfig)

##		for k, v in pageArguments2.items():
##			self[k] = v

		for k, v in pageConfig.items():
			if k not in self:
				self[k] = v

		### Apply entity_type specific overrides
		##for k, types in self._pageTypeSpecific.items():
		##	if k not in self:
		##		override = pageArguments.pop(k, None)
		##		if override is None:
		##			self[k] = self.page_type in types
		##		else:
		##			self[k] = override
        ##
		### Impossible to remember where to find all these silly configs, so movig stuff to a single file

		# Apply entity_type specific overrides
		for k, types in CONFIGS.items():
			if k not in self:
				override = pageArguments.pop(k, None)
				if override is None:
					self[k] = self.page_type in types
				else:
					self[k] = override

		for k, v in self._defaultValues.items():
			if k not in self:
				self[k] = v

		for k in pageArguments_novalue:
			if k not in self:
				print k
				self[k] = None
		del(pageArguments_novalue)

##		self.has_shotform = (self.page_type=='Shot' and not self.is_subtab
##							 and (self.projectname in qshot.config.projects.has_shotform
##								  or self.projectname in qshot.config.projects.has_shotform_2020))
##		if self.has_shotform:
##			self.has_shotform_2020 = self.projectname in qshot.config.projects.has_shotform_2020

		self.has_shotform = True
		self.has_old_shotform = self.projectname in qshot.config.projects.has_old_shotform
		self.has_right_sidebar = any([self.has_details, self.has_notes, self.has_movie, self.side_tabs])

	def __repr__(self):
		return '<PageConfig (%s/%s) at %s>' % (self.page_type, self.projectname,
		                                       hex(id(self)).upper().replace('X', 'x'))

	def _getGridConfig(self, pageConfig, config_overrides, owner, gridConfig):
		self.gridConfig = sdict(**config_overrides.get('gridConfig2017', {}))
		self.gridConfig['gridConfig-HELLO'] = 'kedoe2'

		if gridConfig:
			self.gridConfig.update(gridConfig)

		#grid = self._pageTypeSpecific['grid']
		pcnf = qshot.gui.pages.page_config
		self._setGridConfig('instaLoadThumbnails', self.is_subtab)
		self._setGridConfig('enableDragXXX', self.page_type in grid_enableDrag)
		self._setGridConfig('acceptDropXXX', self.page_type in grid_acceptDrop)
		self._setGridConfig('acceptEntityDrop', grid_acceptEntityDrop.get(self.page_type, []))
		self._setGridConfig('thumbnailRatio', grid_thumbnailRatio.get(self.page_type, 1))
		##self._setGridConfig('enableDragXXX', self.page_type in grid['enableDragXXX'])
		##self._setGridConfig('acceptDropXXX', self.page_type in grid['acceptDropXXX'])
		##self._setGridConfig('acceptEntityDrop', grid['acceptEntityDrop'].get(self.page_type, []))
		##self._setGridConfig('thumbnailRatio', grid['thumbnailRatio'].get(self.page_type, 1))

	def _setGridConfig(self, key, value):
		if key not in self.gridConfig:
			if key=='thumbnailRatio' and not value:
				value = 1
			self.gridConfig[key] = value
