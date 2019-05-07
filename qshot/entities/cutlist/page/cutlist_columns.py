import qshot.entities.playlist.page.playlist_columns as playlist_columns

class ColumnConfig(playlist_columns.ColumnConfig):

	def getColumnsData(self):
		super(ColumnConfig, self).getColumnsData()

		cutListColumns = [
		    ('Cutlist.audio',          'Cutlist\naudio',            'str',       False, {'hidden': True, 'columnGroup': 'CutList',
		                                                                                 'pathColumn': True}),
		    ('Cutlist.audio_date',     'Cutlist\naudio_date',       'datetime',  False, {'hidden': True, 'columnGroup': 'CutList'}),
		    ('Cutlist.edl',            'Cutlist\nedl',              'str',       False, {'hidden': True, 'columnGroup': 'CutList',
		                                                                                 'pathColumn': True}),
		    ('Cutlist.edl_date',       'Cutlist\nedl_date',         'datetime',  False, {'hidden': True, 'columnGroup': 'CutList'}),
		    ('Cutlist.movie',          'Cutlist\nmovie',            'str',       False, {'hidden': True, 'columnGroup': 'CutList',
		                                                                                 'pathColumn': True}),
		    ('Cutlist.movie_date',     'Cutlist\nmovie_date',       'datetime',  False, {'hidden': True, 'columnGroup': 'CutList'}),
		    ('Cutlist.revision_number','Cutlist\nrevision_number',  'int',       False, {'hidden': True, 'columnGroup': 'CutList'}),
		    ('Cutlist.xml',            'Cutlist\nxml',              'str',       False, {'hidden': True, 'columnGroup': 'CutList',
		                                                                                 'pathColumn': True}),
		    ('Cutlist.xml_date',       'Cutlist\nxml_date',         'datetime',  False, {'hidden': True, 'columnGroup': 'CutList'}),
		]
		self.insertColumns(cutListColumns, 'shotname')
		self._makePathColumns()

		# We're mainly reusing Playlist columns, but get rid of a few we don't need
		for crap in ('playlist_id', 'link_type'):
			idx = [i for i, x in enumerate(self._columns_config)
				   if isinstance(x, tuple) and x[0]==crap]
			self._columns_config.pop(idx[0])
		self._columns_config[-4] =  ('playlist_id', '', 'int', True,
		                             {'hidden': True, 'columnGroup': 'Auditing'})
		return self._columns_config