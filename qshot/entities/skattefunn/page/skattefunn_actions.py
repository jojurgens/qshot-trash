import qshot.gui.pages.entity_grid_save_refactor as save
import qshot.entities.skattefunn.page.skattefunn_config as conf
from  qshot.qt.QtGui import QMessageBox

def onKeyPress(page, args):
	key = args['key']
	if key=='Enter':
		if args['control']:
			reply = QMessageBox.question(page.widget, 'Remove Skattefunn',
										 "Sure you wanna remove skattefunn hours from selection?",
										 QMessageBox.Yes |QMessageBox.No,
										 QMessageBox.Yes)
			if reply==QMessageBox.Yes:
				makeBoring(page)
		else:
			makeFunny(page)

	elif key=='Delete':
		setIgnored(page, value=not args['alt'], slectedOnly=not args['control'])
	else:
		hotkeys = {(modifier, key.lower()): code for code, (modifier, key) in conf.HOTKEYS.items()}
		modifier = 'alt' if args['alt'] else ''
		activity = hotkeys.get((modifier, args['key'].lower()))
		if activity:
			setActivity(page, 'skatteactivity',
						[x['id'] for x in page.selectedEntities()],
						activity)
			page.pageGrid.VIEW.showPopupMessage('Set activity to %s'
												% conf.NAMES_DICT[activity]['full'])

def makeFunny(page, emitSaved=True):
	from qshot.entities.skattefunn.page.skattefunn_page import Page
	isinstance(page, Page) # wing

	entities = page.selectedEntities()
	# fucking evil crap. This works better in some refactor branch...
	#page.pageGrid._onDataChanged(
	#	'skattefunny', page.selectedEntities(),
	#	value=True, caller='basjebilly', hello='fuckoff')

	for row in entities:
		save.GRID_onDataChanged(page.pageGrid, 'skattefunny', [row], True)
		if row['skattehours']==0:
			# This whole data saving is a travesty. but it's better in a branch
			# we'll be switching to soon - seriously
			result = save.GRID_onDataChanged(page.pageGrid, 'skattehours', [row], row['hours'])
	if emitSaved:
		page.pageGrid._emit_layoutChanged()


def makeBoring(page, emitSaved=True):
	from qshot.entities.skattefunn.page.skattefunn_page import Page
	isinstance(page, Page) # wing

	entities = page.selectedEntities()

	# fucking evil crap. This works better in some refactor branch...
	save.GRID_onDataChanged(page.pageGrid, 'skattefunny', entities, False)
	save.GRID_onDataChanged(page.pageGrid, 'skattehours', entities, 0)
	save.GRID_onDataChanged(page.pageGrid, 'skatteproject', entities, '')
	save.GRID_onDataChanged(page.pageGrid, 'skatteactivity', entities, '')
	if emitSaved:
		page.pageGrid._emit_layoutChanged()

def setIgnored(page, value, slectedOnly=True):
	entities = page.selectedEntities() if slectedOnly else page.entities()
	if entities:
		if any([x['skattefunny'] or x['skatteactivity'] or x['skattehours'] for x in entities]):
			reply = QMessageBox.question(page.widget, 'Ignore Skattefunn entries?',
										 "Some of these rows have Skattefunn data. Sure you wanna ignore them?",
										 QMessageBox.Yes |QMessageBox.No,
										 QMessageBox.Yes)
			if reply==QMessageBox.No:
				return
		save.GRID_onDataChanged(page.pageGrid, 'ignore', entities, value)
		page.pageGrid._emit_layoutChanged()

def	setActivity(page, colname, ids, value):
	makeFunny(page, emitSaved=False)
	entities = page.selectedEntities()
	save.GRID_onDataChanged(page.pageGrid, colname, entities, value)

	if colname!='skatteproject':
		if value=='Unknown1':
			save.GRID_onDataChanged(page.pageGrid, 'skatteproject', entities, 'REALLY?')
		elif value=='Unknown2':
			save.GRID_onDataChanged(page.pageGrid, 'skatteproject', entities, 'BASJ?')
		elif value in ('beta1', 'debrsief', 'stabil', 'beta2'):
			save.GRID_onDataChanged(page.pageGrid, 'skatteproject', entities, 'realtime')
		else:
			save.GRID_onDataChanged(page.pageGrid, 'skatteproject', entities, 'batch')
	page.pageGrid._emit_layoutChanged()
