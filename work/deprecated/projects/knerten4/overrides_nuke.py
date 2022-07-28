from __future__ import print_function
from __future__ import division
import nuke
from _debug import wing
from qshot import Path


def onScriptLoad(quiet=False):
	print('NUKE KNERTEN OVERRIDE')
	readNodes = [x for x in nuke.allNodes() if x.Class()=='Read']
	replaced = []
	missing = []
	for rn in readNodes:
		path = Path(rn['file'].value())
		if 'footage/takes' in path and '_denoise' not in path:
			#print rn.name(), path
			denoise = path.parent+'_denoise'
			if denoise.exists():
				rn['file'].setValue((path.parent+'_denoise') / path.name )
				replaced.append('%s: %s' % (rn.name(), (path.parent+'_denoise') / path.name ))
			else:
				missing.append('%s: %s' % (rn.name(), (path.parent+'_denoise') / path.name ))

	message = ''
	if not quiet and replaced:
		message = 'Replaced with denoised footage:\n%s' % '\n\n'.join(replaced)
	if missing:
		message = 'Missing denoised footage:\n%s' % '\n\n'.join(missing)

	if message:
		nuke.message(message)
