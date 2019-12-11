__version__ = '2.3'

def launch():
	from manage import launch
	return launch()

# A lot of crashing started happening when auto selecting first row in grid after load
_CRAZYCRASH = True
