"""
``qshot.commands``and ``qshot.actions`` overlap a bit, but the basic rule
is that actions interact with the gui in various ways - like fetching
data from a page, reloading a page when done, displaying dialogs and so
on. Some actions can be run in QThreads, some may have guis - whereas
commands are just straight Python functions that know nothing about the gui.
"""
from qshot import api
from create_files import create_mayafile

def show_shot_editor(parent, project=None, sequence=None, page=None, **kwargs):
    if not sequence:
        sequence = kwargs['entities'][0]['seqname']
    if not project:
        project = kwargs['entities'][0]['project']

    import qshot.entities.shot.editor.shot_editor_gui as gui
    reload(gui)
    dialog = gui.run(parent, project, sequence)

    def save_callback():
        page
    dialog.savedShots.connect(save_callback)