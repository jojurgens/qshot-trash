"""
Big messy collection of various path related functionality that is used by
Qshot's gui"""

from qshot import Path

class FileBrowser(object):
	@classmethod
	def get_assetpath(cls, what, dev, data, step):
		"""Basic hack; used by Qshot's FileBrowser panel"""
		if isinstance(data, list):
			data = data[0]
		d = data

		root = d['path_root']#'%s/asset/%s/%s' % (d['project']['path_root'], d['type'], d['code'])
		if not root:
			import qshot.projectpaths.assetpath as asspath
			root = asspath.assetdir(d['project'], d, step)

		elif root and ':' not in root:
			root = Path(data['project']['path_root'], root)

		dev = ['','/dev'][dev]
		if what in ('design','output'):
			dev = ''

		if what in ('asset','root'):
			if step:
				if step in ('fur','hair','cloth','sim','shading'):
					step = 'look'
				if step=='proxy':
					step = 'model'
				return (root+'/'+step+dev)
			return (root)
		else:
			return (root+'/'+what+dev)


'''
class __TaskCommands(object):
	"""A bunch of commands used by Qshot's task context menus.
	These will all be refactored oh so nicely."""

	@classmethod
	def create_assetfiles_folders(cls, rootdir, files_create, force_svn_add=False): # move to asset_commands
		svn_add = []
		for entry in files_create:
			print entry.create()
			#if row.sourcedata['step'] != 'design':
			if force_svn_add \
			   or entry.split('.')[-1] in ('ma','mb', 'xgen','yaml', 'py'):
				svn_add.append(entry)

		if svn_add:
			if 'XX' in __file__:
				import qsvn.svn as qsvn
				client = qsvn.Client()
				client.add_commit(svn_add, 'Qshot')
				client.commit(svn_add, 'Qshot')
				Path(str(shortest)).startfile()
			else:
				import qshot.programs.subversion as qsvn
				svnpath = Path(qsvn.__file__).parent / 'svn.py'
				#svn = qshot.ROOT +  r"/packages/qsvn/svn.py"
				cmd = 'start "" "%s"\n' % rootdir
				cmd += '%s "Qshot add" %s' % (Path(qsvn.__file__).parent / 'svn.py', ' '.join(svn_add))

				#clipboard = QtGui.QApplication.clipboard()
				#clipboard.setText(cmd)

				bat = Path().tempfile(suffix='.bat').write(cmd)
				print bat
				print cmd
				bat.startfile()
		else:
			rootdir.startfile()

	@classmethod
	def create_assetfiles(cls, rows,
	                      create_rootdir=False,
	                      error_callback=None,
	                      warning_callback=None):
		if not error_callback:
			def error_callback(x):
				print x
		if not warning_callback:
			def warning_callback(x):
				print x

		assetdirs = []
		if len(rows)>1:
			error_callback('Please only select only one row')
			return

		asset = rows[0].sourcedata

		if asset['entity_type']=='Task':
			from qshot.sql.model import Asset
			asset = Asset.find_one(Asset.id==asset['asset_id'])
			asset = asset.extract()
			task = rows[0].sourcedata
			step = task['step']
		else:
			task = rows[0].celldata.value
			step = rows[0].columnConfig.step

		valid = _create_assetfiles_validate(widget, asset, step, task,
		                                    rows[0].treeItemx, error_callback)
		if not valid:
			return

		for row in rows:
			assetdirs.append(assetpath.assetdir(asset['project_id'], asset['id'], step))
			# dont create sculpt folder
			##		if task['step']=='model':
			##			folderpath = assetpath.assetdir(task['projectname'], asset['id'], 'sculpt')
			##			assetdirs.append(assetpath.assetdir(task['projectname'], asset['id'], 'sculpt'))
		files_create = []
		files_exist = []
		files_create = []
		files_exist = []
		for ass in assetdirs:
			all_files_dirs = ass.default_files() + ass.default_dirs()
			for f in all_files_dirs:
				if f.exists():
					files_exist.append(f)
				else:
					files_create.append(f)


		# --------------------------------------------------------------------------
		# Error warning, return
		if not files_create and not files_exist:
			error_callback('Couldn\'t figure out what needs to be created. '
			               'Please complain to Jo')
			return

		# All files exist, return
		if not files_create:
			message = 'All default files already exist. Nothing to do here.'
			warning_callback('All default files already exist. Nothing to do here.')
			return

		"""
		message = ''
		if task:
			if task['status'] in ('',None,'wtg'):
				message += ('<font color=yellow>The selected task has not started yet. '
					        'Please double check that you\'ve selected the '
					        'right asset and step.</font><br><br>')
			elif task['status'] == ('omt'):
				message += ('<font color=yellow>The selected task is set to Omit. '
					        'Please double check that you\'ve selected the '
					        'right asset and step.</font><br><br>')

		space = 6
		message += 'The following files and/or folders will be created:<br><br><font color="white">'+(' '*space)
		message += ('<br>'+' '*space).join(sorted(files_create))

		if widget:
			reply = QtGui.QMessageBox.question(widget,
				                               'Create Files & Folders', message+'<br><br></font>Do you wanna party?',
				                               QtGui.QMessageBox.No | QtGui.QMessageBox.Yes,
				                               QtGui.QMessageBox.Yes)
		# --------------------------------------------------------------------------

		#reply = QtGui.QMessageBox.Yes
		if not widget or reply == QtGui.QMessageBox.Yes:
	##		shortest = min(files_create, key=len)
	##		if '.ma' in shortest or '.mb' in shortest or 'xgen'shortest.isfile():
	##			shortest = shortest.widget
			#if '.ma' in shortest or '.mb' in shortest or '.xgen' in shortest or '.py' in shortsshortest.isfile():

			create_assetfiles_folders(assetdirs[0], files_create)

			# Hacky: pretend stuff was selected in order to refresh subtabs,
			# in case FileBrowser is showing
			if widget:
				widget._emit_AFTER_selectionChanged()
		"""
		create_assetfiles_folders(assetdirs[0], files_create)

		"""
		# Hacky: pretend stuff was selected in order to refresh subtabs,
		# in case FileBrowser is showing
		if widget:
			widget._emit_AFTER_selectionChanged()
		"""


	DONT_CREATE_IF_NO_TASK = False

	@classmethod
	def _create_assetfiles_validate(cls, asset, step, task, error_callback): # migrate to asset_commands

		if not task and DONT_CREATE_IF_NO_TASK:
			error_callback("Some of the selected assets don't have tasks "
				           "on the selected step. Can't continue.")
			return False

		if not asset['type']:
			if not asset['path_root']:
				error_callback(("Asset type has not been set. "
					            "Can't figure out path to asset folder."))
				return False
		elif 'subasset' in asset['type'].lower():
			error_callback("The selected assets is a SubAssets. "
				           "These do not have their own files; they are simply part of the "
				           "main asset. Please only select real assets")

			return False

		if asset['path_root']:
			illegal = [x for x in asset['path_root']\
				       if x in ('<','>','"','|','?','*')]
			if illegal:
				error_callback("The Root Folder that has been defined in Qshot for\n"
					           "this asset contains one of the following illegal characters:\n"
					           "< > : \" | ? *\n\n"
					           "Please correct the Root Folder path, then try again.")
				return False

		#step = task['step']
		if step == 'setdress':
			error_callback("The SetDress step has not been implemented. Can't continue.")
			return False

		if step == 'proxy':
			error_callback("The Proxy step is simply the first "
				        "part of the model workflow, so there are no separate proxy files. "
				        "Create files on the Model step if they don't exist. "
				        "Please deselect all Proxy tasks before continuing")
			return False

		if step == 'sim':
			error_callback("The Sim step does not have it's own files and folders. "
				           "Create files on the Rig step if they don't exist. "
				           "Please deselect all Sim tasks before continuing")
			return False

		if step == 'setdress':
			error_callback("The SetDress step has not been implemented. "
				           "Please deselect all SetDress tasks before continuing")
			return False

		return True

	@classmethod
	def explorer_load(cls, operation, files):
		print "explorer_load('%s', %s)" % (operation, files)
		for path in [files[0]]:
			path = Path(path)
			if path.filetype == 'image':
				import apps.maya.tools.texPlate as texPlate
				reload(texPlate)
				texPlate.create(str(path))
				texPlate.TexPlate()

			elif operation=='launch':
				os.startfile(path)

			else:
				fileType = path.ext.lower()[1:]
				fileType = ('mayaBinary','mayaAscii')[fileType=='ma']
				loadReferenceDepth = 'all'
				mergeNamespacesOnClash = 'false'
				namespace = path.stem
				options = "v=0"

				if operation == 'reference':
					command = ('file -r -type "{fileType}" -gl '
						       '-loadReferenceDepth "{loadReferenceDepth}" '
						       '-mergeNamespacesOnClash false '
						       '-namespace "{namespace}" '
						       '-options "{options}" '
						       '"{path}"').format(**locals())
				else:
					import qshot.programs.maya.scene as scene
					save = scene.savePrompt()
					if save==0:
						return
					command = ('file -f '
						       '-options "{options}" '
						       '-typ "{fileType}" '
						       '-o "{path}"').format(**locals())

				p.mel.eval(command)
				print '-' * 80
				print 'Qshot referenced %s' % path
				print command
				print '-' * 80
'''

def validate_path(path, strict=True, callback=None):
	if strict:
		illegal = [x for x in path\
		           if x not in list('abcdefghijklmnopqrstuvwxyz_.0123456789')]
	else:
		# allow any character that can be used in a Windows filename
		# todo: check for : that is not part of filepath
		illegal = [x for x in path\
               if x in ('<','>','"','|','?','*')]
	if illegal:
		if callback:
			callback("The path '%s' contains illegal characters.")
	return False