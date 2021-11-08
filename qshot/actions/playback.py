from qshot import api
import qshot.gui.pages.playback as playback
import qshot.reader_new as read3

def play_asset_shots(page, asset):
    asset = api.resolve('Asset', asset)
    shots = api.find('Shot', id=[s.id for s in asset.shots
                                 if not s.retired and s.status!='omt'])
    read3.add_master_version_to_shot(shots, inject=True)
    kaka = playback.do_rv('Shot',  [s for s in shots],
                          page.app18.preferences2018.playPrefs,
                          error_callback = page.app18.gui.show_error)
    kaka.play()
    return kaka

def play_shots_in_sequence(page, shot):
    kaka = playback.do_rv('Sequence',  {'id': shot['sequence_id']},
                          page.app18.preferences2018.playPrefs,
                          error_callback = page.app18.gui.show_error)
    kaka.play()
    return kaka