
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

        # Load qcache data
        qcache_data = cfx_reader.read_qcache_assetlists('fullgass', seqname)
        if not qcache_data and self.window:
            self.window.clear()
            return

        massaged = {}
        for shot, shot_data in qcache_data.items():
            massaged[shot] = {'assets': shot_data['assets']}

        self.qshot_data = cfx_data.qcache_to_qshot(massaged)

        # Prepare table for new data
        self.window.populate(seqname, self.qshot_data)

    def save(self, data):
        """Receives Qshot data and saves it... somewhere"""
        raise NotImplementedError('sorry')

    def write(self, project, sequence, data):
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
        houdini_data = cfx_data.qshot_to_houdini(data)

        # HENRY DOES HIS THING
        self.print_table(houdini_data)




        # Qshot doesn't normally use the Studio packlage. Init a temporary studio environment
        # in order to grab the data we need, such as QCache path and version.
        import qshot.core.support
        import os
##		env = qshot.core.support.Environment.get('houdini', projectname, qsd='dev')

        env = qshot.core.support.Environment.get('houdini', project, qsd='dev')
        env_vars = (os.environ._data if qshot._PY3 else os.environ.data).copy()

##        import studio.environment.config.packages as pkg # type: ignore
##        reload(pkg) # yes, totally, just in case

        import qsd.builders.metadata.write_usd_metadata as wum
        outfile = wum.write_data('cfx', houdini_data)


##    ##    QCACHE = pkg.QCACHE
        qshot.core.support.Environment.restore()  # Restore original environment settings



##        import studio
##        studio.bootstrap()
##        sys.path.insert(0, r'S:\pipeline\qscripts\qsd\qsd-dev')
##        sys.path.insert(1, r'S:\pipeline\qscripts\qtemplates\qtemplates-master')
####        sys.path.insert(2, r'C:\Program Files\Autodesk\MayaUSD\Maya2022\0.27.0_202402071410-bf4bd3e\mayausd\USD3\lib\python')
##        import qsd.builders.metadata.write_usd_metadata as wum
##        sys.path.pop(0)
        wum.write_data(step, custom_data)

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