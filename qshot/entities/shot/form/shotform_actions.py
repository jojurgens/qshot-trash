import qshot
from qshot.qt import QtGui
#from qshot.entities.shot.page.shot_actions import *
import qshot.entities.shot.form.shotform_assetboxes as assetboxes

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

COPY_SHOTDATA  = 'copy_shotdata'
COPY_ASSETS    = 'copy_assets'
PASTE_SHOTDATA = 'paste_shotdata'
PASTE_ASSETS   = 'paste_assets'
PASTE_VFXDATA  = 'paste_vfxdata'
PASTE_TAGS     = 'paste_tags'
CLEAR_SHOTDATA = 'clear_shotdata'
CLEAR_VFXDATA  = 'clear_vfxdata'
CLEAR_ASSETS   = 'clear_assets'
CLEAR_ALL_SHOTDATA = 'clear_all_shotdata'

def copyPasteAssets(panelManager, controller, what):
	LOG.info('')
	import qshot.gui.pages.entity_page_gui as entity_page_gui
	isinstance(panelManager, entity_page_gui.PanelManager)

	page = panelManager._currentPage()
	mainWindow = panelManager._mainWindow()
	detailsTab = panelManager._detailsTab()

	projectname = page.projectname
	pasteBuffer = mainWindow.pasteBuffer
	if pasteBuffer is None:
		LOG.warn('MainWindow.pasteBuffer is None')
		pasteBuffer = mainWindow.pasteBuffer = {}

	pasteBuffer.setdefault(projectname, {})
	pasteBuffer[projectname].setdefault('Shot', {})
	pasteBuffer = pasteBuffer[projectname]['Shot']

	if not pasteBuffer:
		# Incompatibility with Copy Shot Data command
		text = QtGui.QApplication.clipboard().text()
		if text.startswith('PASTE SHOT:'):
			import qshot.api._base as api
			source_shot_id = int(text.split(' ')[-1])
			shot = api.resolve('Shot', source_shot_id, joinedload=['assets'])
			pasteBuffer = {'assets': shot.assets}

	slected = page.pageGrid.selectedData()
	if what=='copy_assets':
		assets = []
		if qshot.RELX+'assets' not in slected[0]:
			QtGui.QMessageBox.information(mainWindow, 'Error',
		                                  'No assets have been assigned to selected shot',
		                                  QtGui.QMessageBox.Ok)
			return
		for x in slected[0][qshot.RELX+'assets']:
			assets.append({'code': x['code'], 'type': x['type'], 'id': x['id']})
		pasteBuffer['assets'] = assets

	elif what.startswith('paste'):
		if what==PASTE_ASSETS:
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('assets'))
		elif what=='paste_other':
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('assets')
		                        if x['type'].lower() not in ('char','prop','set'))
		else:
			typ = what.split('_')[1]
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('assets')
		                        if x['type'].lower()==typ)

		if not paste_assets:
			QtGui.QMessageBox.warning(mainWindow, 'Error', 'Nothing to paste',
		                              QtGui.QMessageBox.Ok)
			return

		for slectedShot in slected:
			# Get assets that are already assigned to shot
			shot_assets = [x for x in slectedShot.get(qshot._RELX+'assets', [])
			               if x['id'] not in paste_assets]

			# Add paste assets to existing assets
			assign_assets = shot_assets + paste_assets.values()

			assetboxes.save_asset_mainfunction(page,
											   project_id = slectedShot['project_id'],
											   shot_id = slectedShot['id'],
											   assets = assign_assets,
											   auto_create = False,
											   commit = False,
											   refreshGui = False)

		from qshot.sql.model import Asset
		Asset.commit()

		if detailsTab:
			detailsTab.reloadPanels()
			detailsTab.repaint()

	elif what==CLEAR_ASSETS:
		assetboxes.clear(widget, [x['id'] for x in slected], refreshGui=True)
		if detailsTab:
			detailsTab.reloadPanels()
			detailsTab.repaint()



def pasteShotData(widget, source_shot, target_shot, vfx=False, tags_only=False):
	LOG.info('')
	import qshot.api.shot as api_shot
	api_shot.copy_shotdata(source_shot, target_shot, vfx, tags_only,
	                       copy_tasks=None,
	                       copy_notes=True,
	                       copy_asset_assignments=True,
	                       copy_versions=True,
	                       columns=None)


def clearShotData(widget, controller, what):
	LOG.info('')
	import qshot.api._base as api
	shot = api.resolve('Shot', widget.current_entity)

	if what in (CLEAR_ASSETS, CLEAR_ALL_SHOTDATA):
		shot.assets = []
		if what==CLEAR_ASSETS:
			return

	if what in (CLEAR_SHOTDATA, CLEAR_ALL_SHOTDATA):
		for k in ['sm_anim',
		          'sm_camera',
		          'sm_moco',
		          'sm_notes',
		          'sm_passes',
		          'sm_rig',
		          'sm_set',
		          'time_of_day',]:
			shot[k] = ''
		shot.shotgroup_id = None

	if what in (CLEAR_VFXDATA, CLEAR_ALL_SHOTDATA):
		for k in ['vfx_5k',
		          'vfx_backdrop',
		          'vfx_cg',
		          'vfx_chromakey',
		          'vfx_comp',
		          'vfx_deflicker',
		          'vfx_mattepainting',
		          'vfx_prep',
		          'vfx_rigremoval',
		          'vfx_roto',
		          'vfx_setextension',
		          'vfx_tracking']:
				shot[k] = False
		shot.sm_vfx = ''
		shot.sm_mattepaint = ''
	shot.commit()
