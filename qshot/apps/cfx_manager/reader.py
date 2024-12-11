from __future__ import annotations
import qshot.qt.all as qt
from qshot.apps.cfx_manager import reader as cfx_reader
from qshot.apps.cfx_manager import data as cfx_data
from qshot.apps.cfx_manager import gui as cfx_gui


class CFxManager(object):
    def __init__(self, parent=None, gui=True):
        if gui:
            self.window = cfx_gui.Dialog(parent, self)
            self.window.sequenceSelected.connect(self.doDingDong)
        else:
            self.gui = None


    def doDingDong(self, sequence: dict) -> None:
        # Load qcache data
        qcache_data = cfx_reader.read_qcache_assetlists(
		    sequence['projectname'], sequence['code']
		)
        if not qcache_data and self.window:
            self.window.populate([])
            return

        massaged = {}
        for shot, shot_data in qcache_data.items():
            massaged[shot] = {'assets': shot_data['assets']}

        self.qshot_data = cfx_data.qcache_to_qshot(massaged)

        # Prepare table for new data
        self.window.populate(self.qshot_data)


if __name__ == "__main__":
    import sys
    app = qt.QApplication([])
    from qshot.qt.style import applyStyle

    # Apply the custom style to the application
    applyStyle()

    # Initialize and display the Dialog window
    manager = CFxManager(gui=True)
    manager.window.show()

    from qshot.lib.qdebug.widgets import make_debug_hotkeys
    make_debug_hotkeys(manager.window)

    # Execute the application's main loop
    sys.exit(app.exec_())



import sys
##
##if sys.version_info.major== 2:
##	import imp # type: ignore
##else:
##	import importlib.util # type: ignore


from qshot import api
from qshot import Path as QPath
from qshot.lib.qtemplates.pathobject import PathTemplate

def read_qcache_assetlists(project: str, seq: str) -> dict[str, dict]:
	"""
	Extracts asset data from the qcache folder for given project/sequence.

	Returns data formatted like this: ::

	    {
	    	'q005.0_s001.0': {'assets': ['ludvig', 'solan'], 'exists': True},
	    	'q005.0_s003.0': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': True},
	    	'q005.0_s003.5': {'assets': ['ludvig',  'solan'], 'exists': True},
	    	'q005.0_s004.0': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': False},
	    	'q005.0_s005.0': {'assets': [ 'solan'], 'exists': True},
	    	'q005.0_s006.0': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': True},
	    	'q005.0_s008.0': {'assets': ['pissetryne', 'solan'], 'exists': True}
	    }
	"""
	shots = api.find('Shot', projectname=project, seqname=seq, map_entity=True)
	if not shots:
		return []
	ppaths = PathTemplate(shots[0].project.path_root, seq=seq)
	shotdata = {}
	for s in shots: # s=shots[0]
		cachefile = ppaths.cache(
		    step='animcache', shot=s.code, version='latest', ext='qcache'
		    ) # type: QPath
		if cachefile.exists():
			text = cachefile.read()
			data = eval(text) # jesus
			shotdata[s.code] = {
				#'cachefile': cachefile,
				'exists': True,
				#'shot': s,
				'assets': [],
			}
			for assname, assdata in data['assets'].items():
				if str(assdata['asset_type']).lower()=='char':
					shotdata[s.code]['assets'].append(assname)
			shotdata[s.code]['assets'] = sorted(shotdata[s.code]['assets'])

		else:
			shotdata[s.code] = {
				#'cachefile': cachefile.str,
				'assets': [],
				'exists': False,
				#'shot': s
			}
	return shotdata

if __name__=='__main__':
	shots_assets = read_qcache_assetlists('fullgass', 'q001.3')
	shots_assets


