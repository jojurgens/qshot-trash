from qshot import api
import qshot.gui.pages.playback as playback
import qshot.gui.readers as rd

def play_asset_shots(page, asset):
    asset = api.resolve('Asset', asset)
    shots = api.find('Shot', id=[s.id for s in asset.shots
                                 if not s.retired and s.status!='omt'])
    rd.add_latest_version_to_shots(shots, inject=True)
    kaka = playback.do_rv(
        'Shot',
        entities = [s for s in shots],
        playback_settings = page._pageApp.preferences2018.playPrefs,
        error_callback = page._pageApp.show_error
    )
    kaka.play()
    return kaka

def play_shots_in_sequence(page, shot):
    kaka = playback.do_rv(
        'Sequence',
        entities = [{
            'id': shot['sequence_id'],
            'projectname': shot['projectname']
        }],
        playback_settings = page._pageApp.preferences2018.playPrefs,
        error_callback = page._pageApp.show_error
    )
    kaka.play()
    return kaka