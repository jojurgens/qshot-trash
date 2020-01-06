import sys, os

try:
	sys.path.insert(0, r"S:\pipeline\qscripts\studio\studio-master\studio\environment")
	import config.paths
	sys.path.pop(0)
	ocio = config.paths.OCIO['values'][-1]
	if ocio:
		os.environ['OCIO'] = ocio
except Exception as err:
	print(repr(err))

os.environ['OCIO_ACTIVE_VIEWS'] = "Rec.709"