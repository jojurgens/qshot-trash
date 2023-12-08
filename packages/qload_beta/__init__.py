__version__ = '5.0-alpha2'

def launch():
	from .launch import launch
	return launch()

def showWindow():
	from .launch import launch
	return launch()

# Just to be on the safe side...
try:
	import studio
	studio.add_qsnap()
	studio.add_qcam()
except:
	pass