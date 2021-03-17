from __future__ import print_function
import sys, os

try:
	sys.path.insert(0, r"S:\pipeline\qscripts\studio\studio-master\studio\environment")
	import config.paths
	import config.properties
	sys.path.pop(0)
	ocio = config.paths.OCIO['values'][-1]
	if ocio:
		os.environ['OCIO'] = ocio
		os.environ['OCIO_ACTIVE_VIEWS'] = config.properties.OCIO_ACTIVE_VIEWS['values'][-1]
except Exception as err:
	print(repr(err))