'''
This is executed on startup *after* the default module in Nuke/plugins/menu.py
Add any custom menus here
'''
import os
print 'global menu start'
if os.getenv('USER', os.getenv('USERNAME'))=='jo':
	import menus.qMenu
	menus.qMenu.qMenu()
	menus.qMenu.qGizmos()
	import menus.qube_menu
	menus.qube_menu.addMenuItems()
	#Optical_Flares
	toolbar = nuke.toolbar("Nodes")
	here = os.path.dirname(__init__.__file__)
	toolbar.addMenu("VideoCopilot", icon="S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke/menus/icons/VideoCopilot.png")
	toolbar.addCommand("VideoCopilot/OpticalFlares",
                       "nuke.createNode('OpticalFlares')",
                       icon="S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke/menus/icons/OpticalFlares.png")
else:
	try:
		import menus.qMenu
		menus.qMenu.qMenu()
		menus.qMenu.qGizmos()
		#menus.qMenu.pelle_menu()
	except Exception as err:
		print 'ERROR 6568: import menus.qMenu - ', err
	# Add to renderMenu
	try:
		import menus.qube_menu
		menus.qube_menu.addMenuItems()
	except Exception as err:
		print 'ERROR 8978: import menus.qMenu - ', err
	#Optical_Flares
	toolbar = nuke.toolbar("Nodes")
	here = os.path.dirname(__init__.__file__)
	toolbar.addMenu("VideoCopilot", icon="S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke/menus/icons/VideoCopilot.png")
	toolbar.addCommand("VideoCopilot/OpticalFlares",
                       "nuke.createNode('OpticalFlares')",
                       icon="S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke/menus/icons/OpticalFlares.png")
	
	#Bokeh	
	toolbar = nuke.toolbar("Nodes")
	here = os.path.dirname(__init__.__file__)
	toolbar.addCommand( "Peregrine/pgBokeh",
						"nuke.createNode('pgBokeh')", 
						icon="S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke/menus/icons/pgBokeh.png")
print 'global menu end'

