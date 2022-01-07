"""
``qshot.commands``and ``qshot.actions`` overlap a bit, but the basic rule
is that actions interact with the gui in various ways - like fetching
data from a page, reloading a page when done, displaying dialogs and so
on. Some actions can be run in QThreads, some may have guis - whereas
commands are just straight Python functions that know nothing about the gui.
"""

from qshot.qsix import reload
from qshot import api


import dialogs
import experimental


def getAction(name):
	if '.' in name:
		module = globals()[name.split('.')[0]]
		return getattr(module, name.split('.')[1])
	elif hasattr(experimental, name):
		return  getattr(experimental, name)
	return globals()[name]
	
def show_shot_editor(parent, project=None, sequence=None, page=None, **kwargs):
    if not sequence and kwargs['entities']:
        sequence = kwargs['entities'][0]['seqname']

    import qshot.entities.shot.editor.shot_editor_gui as gui
    reload(gui)
    dialog = gui.run(parent, project, sequence)

    def saved_shots_callback(shots):
        page.setSelectedSequences([shots[0]['seqname']])

    def selected_sequence_callback(seq):
        page.setSelectedSequences([seq])

    dialog.createdSequence.connect(selected_sequence_callback)
    dialog.selectedSequence.connect(selected_sequence_callback)