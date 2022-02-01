import qshot.gui.pages.entity_grid_save_refactor as save

def onKeyPress(page, args):
	key = args['key']
	if key=='Enter':
		makeFunny(page)
	elif key=='Backspace':
		ac.setIgnored(page)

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


def	setActivity(page, colname, ids, value):
	makeFunny(page, emitSaved=False)
	entities = page.selectedEntities()
	save.GRID_onDataChanged(page.pageGrid, 'skatteactivity', entities, value)
	page.pageGrid._emit_layoutChanged()
