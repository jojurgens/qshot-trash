
import sys
from qshot import Path
import qshot.sql.model as m
MAYA = 'maya' in sys.executable.lower() or 'qshot-dev' in __file__


def setExplorerWidgetPath(panel, context, itemData):
	if not itemData:
		panel.hide_widgets()
	else:
		path = Path(context.filepath)
		requested = parent = path.parent
		select_file = path
		warning = ''
		if not parent.exists() and parent.endswith('/dev'):
			parent = parent.parent
			select_file = path.replace('/dev/','/').replace('.ma','.mb')
			if not parent.exists():
				warning = 'Showing nearest existing parent folder'

		panel.do_set_folder_refactoring(parent, select_file,
		                                warning_text=warning)
		panel.show_widgets()

if 1:
	import actions
	def _onFileListClicked(self, view, itemData):
		self._log.debug('')
		publishPage, panel = None, None

		if self.panelVisible('publishEvents'):
			panel = self.getTab('publishEvents')
			publishPage = panel.content
			panel.clear()

			if not itemData:
				panel.clear()

		if not itemData:
			self.APP.clear_context()
			for widget in self._toolBar._actions.values():
				widget.setEnabled(False)
			return

		sourceData = itemData[0]['sourcedata']
		self.APP.set_context(**sourceData['context_data'])

		actions._set_actions_enable(self, sourceData)

		if sourceData['id'] is None \
		   or isinstance(sourceData['id'], basestring):
			# imaginary file that doesnt actually exist yet, and so won't have any PublishEvents
##			for k,v in self._toolBar._actions.items():
##				v.setEnabled(k in enable)
##				#v.setEnabled(k in ('open_parent', 'integrator_create_file'))
			return
##		else:
##			for k,v in self._toolBar._actions.items():
##				v.setEnabled(k != 'integrator_create_file')

		# quickfix with SqlAlchemy
		# projfile_id = projectfile.sourcedata['id']
		projectfile_db = m.ProjectFile.find_one(m.ProjectFile.id==sourceData['id'])

		# Get ALL the PublishEvents on given file. This is completely stupid,
		# since normally we only want the LATEST event, but fuckit
		publishevents = projectfile_db.publish_events

		# infinite recurse on extract() - fuck it
		publishevents = [x.__dict__.copy() for x in publishevents]
		for x in publishevents:
			x['entity_type'] = 'PublishEvent'

		#-----------------------------------------------------------------------
		""" HACKY CODE ALERT - PublishEvents sorting"""
		# `code` column is replaced with a number counting from newest record and down
		# worst hack of the week, to get sorting to work
		shatapp = dict((x['created_at'], x) for x in publishevents)
		dates = sorted(shatapp.keys())
		#dates.reverse()
		files2 = []
		for i, d in enumerate(dates):
			x = shatapp[d]
			x['_CODE'] = x['code']
			x['code'] = i
			files2.append(x)
		files2.reverse()
		#publishevents =
		#-----------------------------------------------------------------------

		if publishPage:
			publishPage.GRID._afterLoad(files2, emit_selection_changed=True,
			                            caller='FileStructure Page.load')