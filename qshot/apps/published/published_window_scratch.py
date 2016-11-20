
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

def _set_actions_enable(self, sourceData):
	enable = enabled_actions(sourceData, self.context)
	for k,v in self._toolBar._actions.items():
		if k=='integrator_save_snapshot'\
		   and hasattr(self, 'SAVING_SNAPSHOT_DONT_ENABLE_BUTTON'):
			v.setEnabled(False)
		else:
			v.setEnabled(k in enable)


def enabled_actions(entity, context):
	enabled = ['open_parent']
	current_selected = is_loaded_in_hostapp(context.filepath)
	current_referenced = is_referenced_in_hostapp(context.filepath)

	if not entity['id'] and entity['dev']['exists']:
		if not MAYA or current_selected:
			enabled.append('register')
	else:
		enabled.append('integrator_create_thumbnail')

	if entity['dev']['exists']:
		if current_selected:
			enabled.extend(['integrator_launch_file',
			                'integrator_publish',
			                'integrator_save_snapshot',])
		elif current_referenced:
			enabled.extend(['integrator_launch_file',
			                'integrator_unreference_file',])
		else:
			if MAYA:
				enabled.extend(['integrator_import_file',
				                'integrator_reference_file',
				                'integrator_reference_default',
				                'integrator_reference_workfile',
				                'integrator_reference_pubfile',
				                'integrator_open_file',
				                'integrator_save_as'])
			enabled.append('integrator_launch_file')
	elif entity['pub']['exists']:
			if MAYA:
				enabled.extend(['integrator_import_file',
				                'integrator_reference_file',
				                'integrator_reference_default',
				                'integrator_reference_pubfile',
				                'integrator_open_file',
				                'integrator_save_as'])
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
		currentScene = ''# r"S:\pipeline\test_projects\qshot_test_project\asset\char\bartek\rig\dev\bartek_rig.ma"
	return filepath.equal(currentScene)



def _get_references(to_dict=False):
	if 'maya' in sys.executable.lower():
		import pymel.all as p
		references = p.listReferences()
	else:
		class RefHack(Path):
			def isLoaded(self):
				return 'bartek_shapes' not in self
			@property
			def path(self):
				return self

		#currentScene = r"S:\pipeline\test_projects\qshot_test_project\asset\char\bartek\rig\dev\bartek_rig.ma"
		references = map(RefHack, [u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/shapes/dev/bartek_shapes.ma',
		                           u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/rig/dev/bartek_rig.ma',
		                           u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/look/dev/bartek_look.ma'])
	if to_dict:
		references = dict((x.path.lower(),x) for x in references)
	return references

def is_referenced_in_hostapp(filepath):
	import __main__
	filepath = Path(filepath)
	#if __main__.__dict__.get('CURRENT_FILE'):
	#	return filepath.equal(__main__.CURRENT_FILE)
	references = _get_references()

##	if 'maya' in sys.executable.lower():
##		import pymel.all as p
##		references = p.listReferences()
##	else:
##		#currentScene = r"S:\pipeline\test_projects\qshot_test_project\asset\char\bartek\rig\dev\bartek_rig.ma"
##		references = [u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/shapes/dev/bartek_shapes.ma',
##		              u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/rig/dev/bartek_rig.ma',
##		              u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/look/dev/bartek_look.ma']
	return any([filepath.equal(ref.path) for ref in references])

##	return filepath.equal(currentScene)

def reference_is_loaded(filepath):
	references =  _get_references(to_dict=True)
	if filepath.lower() not in references:
		print 'WARNING: %s is not referenced' % filepath
		return None
	return references[filepath.lower()].isLoaded()
