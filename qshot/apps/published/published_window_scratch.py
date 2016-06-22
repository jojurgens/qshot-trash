
import sys
from qshot import Path
import qshot.sql.model as m
MAYA = 'maya' in sys.executable.lower() or 'qshot-dev' in __file__

if 1:
	def _onFileListClicked(self, view, itemData):
		self._log.debug('')
		publishPage, panel = None, None

		if self.panelVisible('explorer'):
			panel = self.getPanel('explorer')
			if not itemData:
				panel.hide_widgets()
			else:
				panel.chdir(Path(self.context.filepath).parent)
				panel.show_widgets()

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

		_set_actions_enable(self, sourceData)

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
		""" HACKY CODE ALERT"""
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

def _set_actions_enable(self, sourceData):
	enable = enabled_actions(sourceData, self.context)
	for k,v in self._toolBar._actions.items():
		v.setEnabled(k in enable)
		#v.setVisible(k in enable)

##		if 'maya' in sys.executable:
##			tb = self._toolBar
##			actions = self._toolBar._actions
##			import pymel.all as p
##			currentScene = p.sceneName()
##			currentSelected = is_current_context(self.context)
##
##			#always visible: 'open_parent',	integrator_open_file
##			for k in ['integrator_publish',
##			          'register',
##			          'integrator_create_thumbnail',
##			          'integrator_save_snapshot',]:
##				actions[k].setEnabled(currentSelected)
##			for k in ['integrator_import_file',
##			          'integrator_create_file',
##			          'open',
##			          'integrator_reference_file']:
##				actions[k].setEnabled(not currentSelected)

def enabled_actions(entity, context):
	enabled = ['open_parent']
	current_selected = is_loaded_in_hostapp(context.filepath)

	if not entity['id'] and entity['file_exists']:
		if not MAYA or current_selected:
			enabled.append('register')
	else:
		enabled.append('integrator_create_thumbnail')

	if entity['file_exists']:
		if current_selected:
			enabled.extend(['integrator_launch_file',
			                'integrator_publish',
			                'integrator_save_snapshot',])
		else:
			if MAYA:
				enabled.extend(['integrator_import_file',
				                'integrator_reference_file',
				                'integrator_reference_workfile',
				                'integrator_reference_pubfile',
				                'integrator_open_file',
				                'integrator_save_as'])
			enabled.append('integrator_launch_file')
	else:
		enabled.append('integrator_create_file')
	return enabled



def is_loaded_in_hostapp(filepath):
	import __main__
	filepath = Path(filepath)
	if __main__.__dict__.get('CURRENT_FILE'):
		return filepath.equal(__main__.CURRENT_FILE)

	if 'maya' in sys.executable.lower():
		import pymel.all as p
		currentScene = p.sceneName()
	else:
		currentScene = r"S:\pipeline\test_projects\qshot_test_project\asset\char\bartek\rig\dev\bartek_rig.ma"
	return filepath.equal(currentScene)