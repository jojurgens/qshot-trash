# -*- coding: utf-8-*-
import sys
import six
from fnmatch import fnmatch
import qshot
from qshot import Path, api
from qshot.qt import QtGui, QtCore, Qt
from qshot.config import drives
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
from qshot.lib.qpath import FILETYPES_IMAGE, FILETYPES_3D
import qshot.projectpaths.resolve_path2 as resolve_path2
import qshot.sql.model as m
import qshot.ui.create.create_asset_ui as create_asset_ui
import create_entities

HIDE_PATHS = True

class CreateAsset(create_entities.CreateEntity):
	entity_type = 'Asset'
	ui_file = create_asset_ui

	def __init__(self, parent, APPX, project, standalone=False, app=None,
	             entityData=None, closeWhenDone=False):
		super(CreateAsset, self).__init__(parent, APPX, project,
		                                  entityData=entityData,
		                                  closeWhenDone=closeWhenDone)

		# Don't store SqlA record here, as the session may be replaced so
		# that the instance becomes invalid. Only fixing this on CreateAssset
		# untilk there's time for testing it properly
		self.project = self.project.extract()
		self.setAcceptDrops(True)

		# dont try to do anything smart if user has dropped a folder or file;
		# it may be none-default
		self.something_dropped = False

		self._thumbnailPlaceHolder =  "S:/pipeline/qshot_storage2/placeholders/square_163.png"

	def setupUi(self, parent=None):
		super(CreateAsset, self).setupUi(parent)
		if hasattr(self.gui, 'f_project') and self.project:
			self.gui.f_project.setProject(self.project)
			self.gui.f_project.setDisabled(True)
			def _setProject(project):
				self.project = project
			self.gui.f_project.changed.connect(_setProject)
		if hasattr(self.gui, 'f_thumbnail'):
			self.gui.f_thumbnail.setImageOnDrop = False
			self.gui.f_thumbnail.signal_receivedDrop.connect(self.handleDrop)

		self._fillTypeMenu()
		self.gui.f_type.view().setMinimumWidth(150)
		self.gui.f_subtype.view().setMinimumWidth(200)
		self.gui.f_subtype.view().setMinimumHeight(300)

		if self._entityData:
			for k, v in self._entityData.items():
				widget = getattr(self.gui, 'f_'+k)
				qth.setValue2(widget, v)

		self.gui.label_7.setText("""
Separate asset names with commas to create multiple
assets of the same type at the same time.

If an asset type or subtype is missing from the menus,
just write it in the text box.

Drag the asset folder into this window to auto fill
asset name and  type values. Better yet, drag an image
(from the asset's design folder, for example), in which
case the image you selected will be used as thumbnail.

You can also drag and asset from QShot into this window,
for example when importing assets from one project into
another. This only sets the asset name, thumbnail etc -
you stil need to copy the files over manually.

Note that Qshot ignores the actual path to the asset when
you drop one, and will always use the Qsvisten asset path
defaults. So make sure the path is correct, or Qshot and
other systems won't find it.
""".strip())
		self.gui.label_7.setStyleSheet('color: orange')

		if HIDE_PATHS:
			self.gui.f_path_root.hide()
			self.gui.f_path_ref.hide()
			self.gui.label_5.hide()
			self.gui.label_16.hide()

	def _fillTypeMenu(self):
		# Fill type combo

		getdata = api.requests._asset_sidebar__get_stuff
		types = api.requests._asset_sidebar__get_stuff('type', self.project['code'])
		types = [x['value'].capitalize() for x in types]

		ass_defaults = self.get_config('asset_types')
		for default in ass_defaults:
			if default.lower() not in [x.lower() for x in types]:
				types.append(default)
		types.sort()

		self.gui.f_type.clear()
		self.gui.f_type.addItem('')
		for typ in types:
			self.gui.f_type.addItem(typ)

		# Fill subtype combo
		def getSubTypes(projectname, minimumCount=1):
			subtypes = api.requests._asset_sidebar__get_stuff('subtype', projectname) # use gigacache
			subtypes = [x['value'].capitalize() for x in subtypes
			            if x and x['value'] and x['count']>=minimumCount]
			return subtypes
		subtypes = getSubTypes(self.project['code'])
		subtypes.sort()

		more_types = ("Animal Appliance Architecture Background Cargo City"
		              " Clothes Environment Exterior Food Furniture Household"
		              " Music Interior Kitchen Kitchenware Leisure Liquid"
		              " Machine Nature Trees Plants Flowers"
		              " Rocks Setdress Stationary Tool Toy Bush").split(' ')

		for projectname in ('sabeltann', 'kutoppen', 'kutoppen2', 'kutoppen3',
		                    'knutsen2', 'knutsen2', 'heltsuper', 'spermageddon'):
			project_types = getSubTypes(projectname, 5)
			more_types.extend(project_types)
		more_types = sorted(set([x.strip().capitalize() for x in more_types if x]))

		subtypes.append('')
		for typ in more_types:
			if typ not in subtypes:
				subtypes.append(typ)

		self.gui.f_subtype.clear()
		self.gui.f_subtype.addItem('')
		for typ in subtypes:
			self.gui.f_subtype.addItem(typ)

	def initSlots(self):
		super(CreateAsset, self).initSlots()
		self.gui.f_code.textChanged.connect(self.updatePaths)
		self.gui.f_type.lineEdit().textChanged.connect(self.updatePaths)

	def updatePaths(self, *x):
		if HIDE_PATHS:
			qshot.RAISE_HELL('CreateAsset.updatePaths()')
			return
		import qshot.projectpaths.assetpath_old as asspath
		values = self.getValues()
		if ',' in values['code']:
			self.gui.f_path_root.setText('')
			self.gui.f_path_ref.setText('')
			return
		if values['code'] and values['code'][0].isdigit():
			self.showError('Error', 'Asset names cannot start with numbers')
			return
		code = values['code']

		if self.project['technique'] != 'Stop Motion':
			for k, v in (values.items()):
				try:
					str(v) #"Æ-Ø-Å!"
				except UnicodeEncodeError:
					reply = QtGui.QMessageBox.question(self,
						            u'ÆÆÆÆÆÆÆÆH!',
						            (u'Asset names should not use Æ, Ø, Å and other '
					                 u"none-standard letters.<br>"
					                 u"Try to use only "
					                 "{t1}A-Z{t2}, {t1}_underscore_{t2}</font> and {t1}0-9{t2}.<br>"
					                 u"A lot of Qshot's functionality may not work correctly if you use this name.<br><br>"
					                 u'Are you sure you want to continue?').format(t1='<b><font color=yellow>',
					                                                               t2='</b></font>'),
						            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
						            QtGui.QMessageBox.Yes)

					if reply==QtGui.QMessageBox.No:
						return
					code = h.str_safe(code, scandinavian=True)


		if 1:
			resolved_path = asspath.AssetPath(projectdir = self.project.path_root,
			                                  code = code,
			                                  projectname = self.project['code'],
			                                  project_type = self.project['project_type'],
			                                  asset_type = values['type'] or '[asset_type]')
			root, name = resolved_path.parent, resolved_path.name
			path_root = root / h.str_safe(name)

			if self.something_dropped not in ('dir','file'):
				self.gui.f_path_root.setText(path_root.replace('\\', '/'))

			if self.something_dropped != 'file':
				self.gui.f_path_ref.setText('rig/%s_rig.mb' % name)

	def saveEntities(self):
		kwargs = self._beforeSave()
		if not kwargs['type']:
			self.showError('Error', 'Type not set')
			self._restoreAfterSave()
			return
		if HIDE_PATHS:
			[kwargs.pop(x, '') for x in ('path_ref', 'path_root')]
		thumbnail = kwargs.pop('thumbnail')
		code = kwargs.pop('code')
		codes = [x.strip() for x in code.split(',')]
		kwargs['project'] = self.project

		existing = api._gui_find('Asset', code = codes,
		                         project_id = self.project['id'])
		if len(existing)==1:
			self.showError('Duplicate name error', "An asset named '%s' already exists"\
			                % existing[0]['code'])
			self._restoreAfterSave()
			return False
		elif existing:
			err1 = ', '.join(["'%s'" % e['code'] for e in existing[:-1]])
			self.showError('Duplicate name error',
			               "Assets named %s and '%s' already exist"\
			               % (err1, existing[-1]['code']))
			self._restoreAfterSave()
			return

		entities = []
		for c in codes:
			entities.append(
			    api.asset.create_asset(code=c, **kwargs))

		if thumbnail and len(entities)==1:
			thumbArgs = {'callback': None,
			             'entity': entities[0],
			             'entity_id': entities[0].id,
			             'entity_type': 'Asset',
			             'error_callback': None,
			             'fit': 'square',
			             'format': '',
			             'rotate': 0,
			             'save_to_database': True,
			             'source': thumbnail,
			             'source_height': None,
			             'source_width': None,
			             'target': '',
			             'target_height': 320,
			             'target_width': 320,
			             'thumbnail_data': None}
			import qshot.thumbnail as thumbnail_party
			thumbnail_party.create_asset_thumbnail(**thumbArgs)

		self.clear()
		self._afterSave(entities)

	def clear(self):
		self.gui.f_code.setText('')
		self.gui.f_code.updateClearButton('')
		self.gui.f_path_root.setText('')
		self.gui.f_path_ref.setText('')
		self.gui.f_thumbnail.setImage(self._thumbnailPlaceHolder)
		self.something_dropped = False

	def restore(self):
		self

	def test(self):
		from random import randint
		def rand_text(join=' ', max=10):
			return join.join([r() for i in range(1, randint(3,max))])

		r = h.str_random
		for lineEdit in self.findChildren(QtGui.QLineEdit):
			self.setValue(lineEdit, h.str_random())
		if hasattr(self.gui, 'f_description'):
			self.setValue(self.gui.f_description, rand_text())
		self.setValue(self.gui.f_path_root, drives.feature + rand_text('/',5))
		self.setValue(self.gui.f_path_ref,  drives.feature + rand_text('/',5)+'.mb')
		self.setValue(self.gui.f_type, randint(1,6))
		self.setValue(self.gui.f_subtype, randint(1,len(self.gui.f_subtype.children())))

		self.saveEntities()

	def dragEnterEvent(self, event):
		if event.mimeData().hasUrls:
			event.accept()
		else:
			event.ignore()

	def dragMoveEvent(self, event):
		if event.mimeData().hasUrls:
			event.accept()
		else:
			event.ignore()

	def dropEvent(self, event):
		if event.mimeData().hasUrls:
			event.setDropAction(QtCore.Qt.CopyAction)
			event.accept()
			urls = map(Path, [url.toLocalFile()
			                  for url in event.mimeData().urls()])
			self.handleDrop(urls)
			event.accept()
		else:
			event.ignore()

	def handleDrop(self, urls):
		urls = map(Path, urls)
		if fnmatch(urls[0], '*qshotDragDrop*py'):
			self._importAssetsFromDropFile(urls)
		elif len(urls) > 1:
			#if len(urls)==2 \
		    #   and urls[0].ext.lower()[1:] in FILETYPES_IMAGE\
		    #   and urls[1].ext.lower()[1:] in ('ma','mb'):
			#	self.gui.f_thumbnail.setImage(urls[0])
			#	self._onDroppedSomething(urls[1])
			#elif len(urls)==2 \
		    #     and urls[1].ext.lower()[1:] in FILETYPES_IMAGE\
		    #     and urls[0].ext.lower()[1:] in ('ma','mb'):
			#	self.gui.f_thumbnail.setImage(urls[1])
			#	self._onDroppedSomething(urls[0])
			#else:
			QtGui.QMessageBox.critical(self, 'Error',
		                               'Please drop a single file or folder',
		                               QtGui.QMessageBox.Ok)
		else:
			self._onDroppedSomething(urls[0])

	def _onDroppedSomething(self, path):
		path = Path(path)
		if path.ext.lower()[1:] in FILETYPES_IMAGE:
			# Dropping a thumbnail. If rest of form is filled, only add the thumbnail.
			# If form is empty, use the image's path to set other fields
			self.gui.f_thumbnail.setImage(path)
			if self.getValues().get('code'):
				# Use thumbnail on curent asset, rather than defining a new one
				return
		else:
			self.gui.f_thumbnail.setImage(self._thumbnailPlaceHolder)

		try:
			assetname, category, assetdir_path, filename = resolve_asset_from_path(path)
		except Exception as err:
			# Darn it. Just use filename as asset ame and let user deal with the rest
			self.gui.f_code.setText(path.stem)
			self.gui.f_code.updateClearButton(path.stem)

			QtGui.QMessageBox.warning(self, err.__class__.__name__, unicode(err), QtGui.QMessageBox.Ok)
			six.reraise(*sys.exc_info())

		self.gui.f_code.setText(assetname)
		self.gui.f_code.updateClearButton(assetname)

		import qshot.qt.qthelpers as qth
		qth.setValue(self.gui.f_type, category)
		self.gui.f_path_root.setText(assetdir_path)
		self.gui.f_path_ref.setText(filename)
		self.something_dropped = ['dir', 'file'][filename!='']

	def _importAssetsFromDropFile(self, files):
		# temp hack until we've updated everyone to Qshot 3.8
		if r'S:\pipeline\qscripts\qscripts\qscripts-2.6.7' not in sys.path:
			sys.path.append(r'S:\pipeline\qscripts\qscripts\qscripts-2.6.7')
		pyfile = Path(files[0])
		if qshot._PY3:
			import importlib.util
			spec = importlib.util.spec_from_file_location(pyfile.name, pyfile)
			foo = importlib.util.module_from_spec(spec)
			sys.modules['this_is_way_too_complicated'] = foo
			spec.loader.exec_module(foo)
		else:
			import imp
			foo = imp.load_source(pyfile.name, pyfile)
		data = foo.DATA
		dropped_asset = api.find_one('Asset',
		                             id = data.get('ids', data.get('id')),
		                             map_entity=True)
		self.gui.f_code.setText(dropped_asset.code)
		self.gui.f_code.updateClearButton(dropped_asset.code)
		qth.setComboValue(self.gui.f_type, dropped_asset.type, False)
		qth.setComboValue(self.gui.f_subtype, dropped_asset.subtype, False)
		if (dropped_asset.thumbnail or {}).get('thumbnail_source'):
			self.gui.f_thumbnail.setImage(dropped_asset.thumbnail['thumbnail_source'])
		else:
			self.gui.f_thumbnail.setImage(self._thumbnailPlaceHolder)


	def hasValues(self):
		fields = (self.gui.f_code, self.gui.f_path_root, self.gui.f_path_ref,
		          self.gui.f_subtype, self.gui.f_subtype)
		values = map(qth.getValue, fields)
		return any(values)


from qshot import Path
def resolve_asset_from_path(path):
	path = Path(path)
	asstype = resolve_path2._res2_asset_type(path)
	step = resolve_path2._res2_asset_step(path, errors='warn')
	assetname = resolve_path2.asset(path)
	is_image = path.ext.lower()[1:] in FILETYPES_IMAGE
	is_3d_file = path.ext.lower()[1:] in FILETYPES_3D

	if asstype and step and assetname and not is_image:
		dirpath = path.split(step)[0]
		return assetname, asstype, dirpath, path.name
	else:
		base = path.split('/asset/')[-1].split('/assets/')[-1]
		asset_type = base.split('/')[0]

		assetname = path.split(asset_type+'/')[-1].split('/')[0]
		assetdir = Path(path.split(asset_type + '/' + assetname)[0],
		                asset_type, assetname)

		if is_3d_file:
			filename = path.split(assetdir+'/')[-1]
		else:
			filename = 'rig/%s_rig.mb' % assetname


		if asset_type == 'setdress':
			asset_type = 'SetDress'
		else:
			asset_type = asset_type.capitalize()
		return assetname, asset_type, Path(assetdir), filename