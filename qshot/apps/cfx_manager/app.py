
from typing import Union as un, Optional as op

import qshot.qt.all as qt
from qshot.apps.cfx_manager import reader as cfx_reader
from qshot.apps.cfx_manager import data as cfx_data
from qshot.apps.cfx_manager import gui as cfx_gui


class CFxManager(object):
    def __init__(self, parent=None, gui=True):
        if gui:
            self.window = cfx_gui.Dialog(parent, self)
            self.window.sequenceSelected.connect(self.load_sequence)
            self.window.save.connect(self.save)
            self.window.write.connect(self.write)
        else:
            self.gui = None


    def load_sequence(self, sequence: un[dict, list]):
        if isinstance(sequence, list):
            sequence = sequence[0]
        seqname = sequence['code']

        # Look for previously saved data
        from qshot.sql.model import Stuff
        saved_data = Stuff.find(Stuff.link_type=='Sequence', Stuff.link_id==sequence['id'])

        # Load qcache data
        qcache_data = cfx_reader.read_qcache_assetlists('fullgass', seqname)
        if not qcache_data and self.window:
            self.window.clear()
            return

        massaged = {}
        for shot, shot_data in qcache_data.items():
            massaged[shot] = {'assets': shot_data['assets']}

        if saved_data:
            self.qshot_data = cfx_data.merge_qcache_into_qshot(massaged, saved_data)
        else:
            self.qshot_data = cfx_data.qcache_to_qshot(massaged)

        # Prepare table for new data
        self.window.populate(seqname, self.qshot_data)

    def save(self, data):
        """Receives Qshot data and saves it... somewhere"""
        raise NotImplementedError('sorry')

    def write(self, project, sequence, data, save=True):
        """
        Receives Qshot data and converts it to Houdini format. Then Henrik does his thing.

        Houdini data looks like this: ::

        {
            's001': {'ludvig': {'cloth': 2, 'cloth_frustum': False, 'groom': 1, 'groom_frustum': True}},
            's002': {'reodor': {'cloth': 1, 'cloth_frustum': True,  'groom': 2, 'groom_frustum': True},
                     'solan':  {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True}},
            's004': {'reodor': {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True},
                     'solan':  {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True}}
        }
        """
        assert data is self.qshot_data
##        self.save()
        houdini_data = cfx_data.qshot_to_houdini(data)

        # HENRY DOES HIS THING
        self.print_table(houdini_data)


        # Qshot doesn't normally use the Studio packlage, so init a
        # temporary studio environment in order to import required modules
        # from their default locatiuons.
        from studio.environment.temp_env import StudioEnv
        with StudioEnv('houdini', project, qsd='dev'):

            import qshot.core.support
            qshot.core.support.Environment.get('houdini', project, qsd='dev')

            import qsd.builders.metadata.write_usd_metadata as wum # type: ignore
            filepaths = wum.write_data('cfx', houdini_data)

        from qshot import Path
        import sys
        filepath = Path(filepaths[0])
        from qshot.qt import QtGui
        msg_box = QtGui.QMessageBox(self.window)
        msg_box.setText('Saved file to %s etc' % filepath)

        if sys.platform != 'darwin':
             # defaultButton to the left on Windows/Linux, or Randi will complain
            msg_box.addButton("Ok", QtGui.QMessageBox.AcceptRole)

        show_file_button = msg_box.addButton("Show File", QtGui.QMessageBox.ActionRole)
        show_file_button.clicked.connect(lambda: Path(filepath).selectfile())

        if sys.platform == 'darwin':
             # defaultButton to the right on Mac, or Erlend will complain
            msg_box.addButton("Ok", QtGui.QMessageBox.AcceptRole)
        msg_box.exec_()

    def print_table(self, houdini_data):
        from qshot.lib.prettytable import PrettyTable

        table = PrettyTable()
        table.field_names = ["Shot/Asset", "Cloth", "Groom", "Cloth Frst", "Groom Frst", ]
        previous_shot = ''
        for shot, assets in houdini_data.items():
            for asset, details in assets.items():
                if shot != previous_shot:
                    table.add_row([shot, "", "", "", ""])  # Add shot as a separate row
                    previous_shot = shot
                table.add_row([
                    asset,
                    details['cloth'],
                    details['groom'],
                    'x' if details['cloth_frustum'] else '',
                    'x' if details['groom_frustum'] else ''
                ])
        table.align["Shot/Asset"] = 'r'

        print(table)
