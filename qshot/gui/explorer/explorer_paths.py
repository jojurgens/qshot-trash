"""
Figure out which folder to load, based on grid selection and selected link
button (if any). This is a horrible, disgusting mess that needs to be
completely rewritten."""
from __future__ import print_function

# BUGS 2018
# When folder is selected, and NEXT one does not exist, view doens't change
# Should show the Create Folder popup anbd go to nearest existing parent

import os
import warnings
import qshot
from qshot import Path
from qshot import filesys
import qshot.filesys.path_template
import qshot.filesys.version_path as vp
from qshot import loggers
from qshot import api
from qshot.filesys import constants as ppk
from . import explorer_config as ex

_log = loggers.getLogger(ex._LOGNAME+'.explorer_paths')

if qshot.TYPE_CHECKING:
	from .explorer_widget import ExplorerWidget


SHITBALL_REFACTOR = True

class ExplorerPaths(object):
	"""
	Very old and bad code. Not used for shot and asset explorers.
	Will eventrually be phased out.

	Wait, actually, it's possible this isnt used at all! Shot and asset explorers
	handle paths in their own way, and all other exploreres use the legacy version!
	"""
	def set_path(self, widget, entity_type, what, data, step='', **kwargs):
		widget = widget # type: ExplorerWidget
		msg = "set_path('%s', '%s', data[len(%s)], '%s', %s" \
		      % (entity_type, what, len(data), step, kwargs)
		_log.debug(msg);

		if entity_type=='Asset':
			raise DeprecationWarning('This should never be reached. Use qshot.gui.explorer.entity_types.asset_explorer')
		elif entity_type=='Shot':
			raise DeprecationWarning('This should never be reached. Use qshot.gui.explorer.entity_types.shot_explorer')

		if entity_type=='Slate':
			import qshot.apps.sm.slatepaths as slatepaths
			slp = slatepaths.get_paths(data[0])
			return widget.chdir(slp.scene_dir,
			                  showHideWidgets=False,
			                  go_up_to_existing_parent=False)

		if data:
			# CLEAN UP THIS: toolbar can't know what data is loaded,
			# but needs to call set_path
			widget.entities = data
		else:
			data = widget.entities

		if data and not isinstance(data, (list, tuple)):
			data = [data]

		if not data or len(data)>1:
			# why the hell do we call with LIST of selected shots?
			# aw yeah, cause we still want sequence
			if entity_type=='Version':
				# Version supports common prefix.Should do this on all types
				set_thing = self.set_version(widget, what, data)
			#elif entity_type=='PlayItem':
			#	set_thing = set_version(widget, what, [x['version'] for x in data])
			else:
				widget.hide_widgets()
			return

		set_thing = False
		if not step: # @09340
			if what and what.lower() not in ('asset',):
				step = what

		if entity_type=='Project':
			set_thing = self.set_project(widget, what, data)
		elif entity_type=='Sequence':
			set_thing = self.set_sequence(widget, what, data, step=-1, **kwargs)
		elif entity_type=='Take':
			set_thing = self.set_take(widget, what, data, step=step, **kwargs)
		elif entity_type==qshot.constants.GALLERY:
			set_thing = self.set_assetfile(widget, what, data, step=step, **kwargs)
		elif entity_type=='Movie':
			set_thing = self.set_movie(widget, what, data)
		elif entity_type=='Version':
			set_thing = self.set_version(widget, what, data)
		elif entity_type=='PlayItem':
			set_thing = self.set_version(widget, what, [data[0]['version']])

		if set_thing:
			widget.show_widgets()
		else:
			widget.hide_widgets()

	def set_project(self, widget, what, data):
		_log.debug(what)
		what = what or 'root'
		if not data[0]['path_root']:
			widget.show_message('Project root folder not defined', timeout=2000)
		else:
			return widget.chdir(data[0]['path_root'],
			                  showHideWidgets=False,
			                  go_up_to_existing_parent=False)

	def set_sequence(self, widget, what, data, projectname='', seqname='', shotname='',
	                 change_shot=True, step='', caller=''):
		from qshot.filesys import PROJECTPATHS_NEEDFIX
		_log.debug(what)
		d = data[0]
		if 'path_root' not in d:
			warnings.warn('path_root')
			return
		if d['path_root']:
			return widget.chdir(d['path_root'], False)
		path = '%s/footage/%s' % (d['project']['path_root'], d['code'])
		return widget.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_take(self, widget, what, data, step='', caller='', **swallow):
		_log.debug(what)
		import qshot.apps.sm.takepaths as take_paths
		paths = take_paths.get_paths(**data[0])
		paths.update({
		    'test_dir': paths['scene_dir'] + '/tests',
		    'x1': paths['exposure_dir_x'] % 1,
		    'x2': paths['exposure_dir_x'] % 2,
		    'x3': paths['exposure_dir_x'] % 3})
		what = what or 'take_dir'
		return widget.chdir(paths[what], showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_assetfile(self, widget, what, data, step=''):
		_log.debug(what)
		path = Path(data[0]['path_origin']).parent
		return widget.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_version(self, widget, what, data):
		_log.debug(what)
		if what:
			movie = what=='movie'
		else:
			# I dont remember how the system for passing and storing the buttons
			# on the toolbar work, so just query the gui here
			movie = widget.toolbar.buttons2['Version']['movie'].isChecked()

		# stupid goddamn kardemomme movie hackfix
		if not movie and not any([x['path_base'] for x in data]):
			movie = True

		paths = []
		all_paths = sorted(set([vp.extract_path(x, movie=movie) for x in data]))

		for path in all_paths:
			if path:
				if movie:
					paths.append(path)
				else:
					paths.append(path)

		if not paths:
			# Nothing found. Get the default path instead
			for x in data:
				if (x['path_base'] and not movie) or (x['path_movie'] and movie):
					pth = vp.get_path(x, movie=movie)
					if pth:
						paths.append(pth)

		if len(paths) > 1:
			path = Path(os.path.commonprefix(paths))
		else:
			path = paths[0]
		if path.endswith('.mov'):
			path = path.parent # kardemomme haha

		return widget.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_movie(self, widget, what, data):# 2.4 only
		_log.debug(what)
		path = data[0]['path_base']
		widget.treewidget.selectionModel()
		return widget.chdir(Path(path).parent, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def do_set_folder_refactoring(self, widget, dirpath, select_file='',
	                              show_warning=True, show_create_dir=True,
	                              warning_text = ''):
##		print('do_set_folder_refactoring', dirpath)
		self.requested_path = dirpath = Path(dirpath)
		self.requested_path_exists = True
		self.nearest_parent = ''
		self.nearest_parent_exists = False

		if not dirpath.exists():
			self.requested_path_exists = False
			self.nearest_parent = dirpath
			# walk up to nearest existing
			i = 0
			while i < 20:
				i += 1
				self.nearest_parent = self.nearest_parent.parent
				if self.nearest_parent.exists():
					self.nearest_parent_exists = True
					break

		if self.requested_path_exists:
			widget.chdir(
				self.requested_path, showHideWidgets=False, go_up_to_existing_parent=False
			)
		elif self.nearest_parent_exists:
			widget.chdir(
				self.nearest_parent,
				showHideWidgets=False,
				go_up_to_existing_parent=False,
			)
			if show_warning:
				if not warning_text:
					warning_text = (
						'  Missing folder: <b>%s</b><br>'
						'(Showing nearest existing parent)'
						% self.requested_path
					)
					if show_create_dir:
						warning_text += u' - <a href="%s">Create Folder</a>'% self.requested_path
				widget.show_message(warning_text, timeout=4000)
		else:
			widget.chdir(
				'N:/', showHideWidgets=False, go_up_to_existing_parent=False
			)
			qshot.RAISE_HELL('no path')

		if self.requested_path_exists and select_file:
			select_file = Path(select_file)

		# 2018-10-04:
		# Getting an error in Pyside2/Maya when selecting something in QLoad and
		# having Explorer visible:
		# NotImplementedError: pure virtual method 'QAbstractItemModel.index()' not implemented.
		# https://bugreports.qt.io/browse/PYSIDE-570

	def set_shotpath_debugdata(self, widget, getpaths, data, change_shot, caller):
		# debugga bugga --------------------------------------------------------
		debugdata = getpaths.__dict__.copy()
		debugdata.update({'len_data': len(data), 'change_shot': change_shot,
		                  'caller': caller, 'parent_what': widget.what,
		                  'exists': getpaths.shotpath.exists()})
		debug_message = """
set_shot('{VATT}', [{len_data}],
         '{projectname}', '{seqname}' '{shotname}',
         change_shot={change_shot}, step='{step}', caller='{caller}')

EXISTS      = {exists}
what        = '{VATT}'
widget.what   = '{what}'
parent.what = '{parent_what}'
projectname/seqname/shotname = {projectname}/{seqname}/{shotname}

{shotpath}
""".format(**debugdata)
		widget.load_debug_tab(debug_message)
		print(debug_message)
		# ----------------------------------------------------------------------