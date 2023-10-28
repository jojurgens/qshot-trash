import qshot

def shot_actions_____create_take_action(menu):
	
	if menu.first.sourcedata['projectname']!=qshot.KARDEMOMMEBY:
		dragonMenu = QtGui.QMenu(menu)
		dragonMenu.setTitle("Dragonframe")
		dragonMenu.setIcon(qicons.apps.dragon_head16.QIcon)
		qth.makeAction(dragonMenu, 'Open Shot in DragonFrame',
					   lambda *x: launch_dragonframe(menu),
					   qicons.apps.dragon_head16)
		qth.makeAction(dragonMenu, u'Force Open Shot in DragonFrame',
					   lambda *x: kill_dragonframe(menu),
					   qicons.actions.kill)

		qth.makeAction(dragonMenu, 'Open Xsheet in DragonFrame',
					   lambda *x: launch_xsheet(menu),
					   qicons.qshot.xsheet)

		qth.makeAction(dragonMenu, u'Force Open Xsheet in DragonFrame',
					   lambda *x: launch_xsheet(menu, True),
					   qicons.actions.kill)

		qth.makeAction(dragonMenu, u'Open Xsheet in Text Editor',
					   lambda *x: launch_xsheet(menu, None, True),
					   qicons.qshot.xsheet)
		menu.addMenu(dragonMenu)

		import qshot.apps.sm.nuke.nuke_sm_actions as nukeactions
		nukeactions.buildMenu(menu, menu.first.sourcedata)
