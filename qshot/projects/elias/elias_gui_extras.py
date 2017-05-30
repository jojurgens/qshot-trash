from qshot import Path
import qshot.gui.menus
import qshot.icons2 as qicons



class CustomColumns(object):
	def shot(self, columns):
		insert_after = [i for i,x in enumerate(columns) if x['code']=='time_of_day']
		columns.insert(insert_after[0], {'code': 'sm_mattepaint',
		                                 #'columnGroup': 'Auditing',
		                                 'datatype': 'str',
		                                 'editable': True,
		                                 'grouping': True,
		                                 'hidden': True,
		                                 'multiEdit': False,
		                                 'name': 'SkyMap',
		                                 'nicename': 'SkyMap',
		                                 'width': 50,
		                                 'cellContextMenu': SkymapMenu})

		columns.insert(2, {'code': 'shoot_week',
		                                 #'columnGroup': 'Auditing',
		                                 'datatype': 'int',
		                                 'editable': True,
		                                 'grouping': True,
		                                 'hidden': False,
		                                 'multiEdit': True,
		                                 'name': 'Reel',
		                                 'nicename': 'Reel',
		                                 'width': 30})




class SkymapMenu(qshot.gui.menus.ViewContextMenu):
	def __init__(self, parent, *args, **kwargs):
		self.files = Path(r'N:\elias\asset\element\matte\skymap').images()
		super(SkymapMenu, self).__init__(parent, *args, **kwargs)

	def add_items(self):
		self.addSeparator()
		self.makeAction('Open SkyMap Folder',
		                lambda *x: Path(r'N:\elias\asset\element\matte\skymap').startfile(),
		                icon=qicons.filetypes.folder)
		self.addSeparator()

		for entry in self.files:
			callback = lambda x, value=entry: \
		        self.save_MULTI_SHITBANG('sm_mattepaint', value)
			self.makeAction(entry.name, callback,
			                icon=qicons.fileicons.image)
		self.addSeparator()

	def save_MULTI_SHITBANG(self, colname, value):
		ids = [x.sourcedata['id'] for x in self.selected]
		self.signal_command.emit('save_multiple', {'colname':colname,
	                                               'ids':ids,
	                                               'value':value})
