from qshot.qt import QtCore,QtGui,Qt


def taskWindow_loadTasks(page, entity_type, projectname, steps_statuses):
	sb = page.sidebar
	sb.clear_filters(blockSignals=True)

	statuses = []
	for statuslist in steps_statuses.values():
		statuses.extend(statuslist)
	statuses = list(set(statuses))

	conditions = [['projectname', 'is', [projectname]],
	              ['step', 'is', steps_statuses.keys()],
	              ['status', 'is', statuses],
	              ['link_type','is',entity_type]]
	page.load({'conditions': {'conditions': conditions,
	                          'operator': 'and'},
		       'operator': 'and'})

##	# should have had a more complex query here, to get separate statusees
##	# for different stepo
##	steps = steps_statuses.keys()
##	statuses = []
##	for statuslist in steps_statuses.values():
##		statuses.extend(statuslist)
##	statuses = list(set(statuses))
##	sb.boxes['status2'].select_rows(statuses)
##	sb.FILTERS_CHANGED('taskWindow_loadTasks', True)
##	sb.boxes['project2'].select_rows([projectname])
##	sb.boxes['step_'+entity_type.lower()].select_rows(steps_statuses.keys())



def ShortNameDelegate__getColors(data):
	from qshot.configg.gui import SCHEME
	NAMES = ['red','blue','green','pink','orange','brown',
	         'cock', 'shit', 'pussy', 'piss']
	# dark /' light
	COLORS = {
	    'red':  [(1,1,1), (255,57,57)],
	    'green': [(1,1,1), (59,167,0)],
	    'pink': [(1,1,1), (255,90,241)],
	    'orange': [(255,198,0), (255,156,0)],
	    'brown': [(190,85,0), (184,108,0)],
	    'turquoise': [(0,234,255), (0,176,189)],
	    'blue': [(112,159,255),    (0,96,255)],
	    'fuchsia': [(201, 137, 255), (172,32,207)]
	    }

	color = data._rowSourceData.get('_color')
	if not color:
		return QtGui.QColor(220,220,220)
	rgb = COLORS[color][SCHEME=='light']
	if rgb == (1,1,1):
		rgb = COLORS[color][1]
	return QtGui.QColor(*rgb)



def ShortNameDelegate__paintText(self,
                                 painter, option, index,
                                 fontColor, data, text, margin_left, margin_right,
                                 horizontal_align, vertical_align):
	rect = option.rect
	height = rect.height()

	painter.save()
	try:
		painter.setPen(fontColor.toRgb()) # cache this! # fontColor.toRgb().red(),fontColor.toRgb().green(),fontColor.toRgb().blue()
	except:
		painter.setPen(fontColor)

	font = QtGui.QFont('Trebuchet')
	font.setBold(True)
	font.setLetterSpacing(font.AbsoluteSpacing, 1.2)
	#font.setPixelSize(16)
	painter.setFont(font)

	#text += ' ' + data._rowSourceData['_color']
	painter.drawText(rect.x() + 2 + margin_left,
                     rect.y() + 2,
                     rect.width() - 4 - (margin_left + margin_right),
                     height - 4, # not -10, because the row might not be high enough for this
                     Qt.AlignLeft | Qt.AlignTop,
                     text)
	painter.restore()




###228b sync grids
##def on_take_edited(parent, takes, what):
##	if 'QshotWindow' in str(parent):
##		page = parent.current_page()
##		page.GRID.reload('on_take_edited', emit_selection_changed=True)
##		#page.sub_tabs.tabs['Take'].content.GRID.reload('on_take_edited')
##	else:
##		parent # breakpoint
##	# insert take in Take tab. This has lots of isssues: What if tab isnt built,
##	# what if its showing a different shot
####		current_takes = [t['id'] for t in subpage.ENTITY_LIST2]
####		if take.id not in current_takes:
####			subpage.GRID.INJECT_NEW_PROJECT_LALALA([take.extract()])
####	except Exception as err:
####		print 'Insert take in tab failed:', repr(err)