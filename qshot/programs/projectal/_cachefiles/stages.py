import qshot.programs.projectal.bootstrap
from projectal import Stage
stages = {
    'fullgass': [
        {'uuId': '231b1409-57f6-4113-b027-6af3f0b91c92', 'name': 'Application', 'description': 'Project is currently in application stage'},
        {'uuId': '11967082-f3ca-406d-873b-9285b46e1544', 'name': 'Approved', 'color': '#4dbd74', 'description': 'Qtask: ', 'identifier': 'apr'},
        {'uuId': '0c05567c-c2e1-4406-84e0-d9df49988fed', 'name': 'Bidding', 'description': 'Project is currently in bidding with customer.'},
        {'uuId': '61340853-aa05-4da7-aa0d-d4f46b67c8d5', 'name': 'Booked', 'color': '#4dbd74', 'description': 'Staff resource request has been approved', 'identifier': ''},
        {'uuId': '287c529d-6b99-4203-b461-b65dcdac1757', 'name': 'Complete', 'description': 'Qtask: ', 'identifier': 'cmpt'},
        {'uuId': '2404173f-fe4b-48f9-a513-a8edc129ddb9', 'name': 'Delivered', 'description': 'Qtask: ', 'identifier': 'dlvr'},
        {'uuId': 'd2ecaecf-5fab-4cca-99a8-56f554aba428', 'name': 'Denied', 'color': '#ff0400', 'description': 'Staff resource request has been rejected', 'identifier': ''},
        {'uuId': 'b766c70c-3c46-486c-95e9-955696553ff6', 'name': 'Final', 'color': '#005581', 'description': 'Qtask: ', 'identifier': 'fin'},
        {'uuId': '1a97b011-e22f-4a15-b7c2-bef207fba7d8', 'name': 'Finished', 'color': '#4dbd74', 'description': 'Project is finished'},
        {'uuId': 'e9c6be8b-7f7a-42f0-a8e2-897db855fcf0', 'name': 'Greenlit', 'color': '#f86c6b', 'description': 'Project is Greenlit and we are working towards start up'},
        {'uuId': '22724bf1-08e7-4475-bd48-25bc92ddd614', 'name': 'Handout', 'description': 'Qtask: ', 'identifier': 'hand'},
        {'uuId': 'c49a231c-a65d-4c02-89ca-d2af0e33c325', 'name': 'Ignore', 'description': 'Qtask: ', 'identifier': 'ign'},
        {'uuId': 'c664af23-e494-4c1e-8b20-a5c72d49474c', 'name': 'In Production', 'color': '#4dbd74', 'description': 'Project is in production'},
        {'uuId': '860513e3-d965-4d26-9aa4-d73c72560429', 'name': 'In Progress', 'color': '#29b6f6', 'description': 'Qtask: ', 'identifier': 'ip'},
        {'uuId': '7365087d-adae-4535-974f-239f63af9c7d', 'name': 'Not Ready', 'description': 'Qtask: ', 'identifier': 'wtg'},
        {'uuId': 'b9ccf21f-99af-47bc-9018-7bdc5ca1e039', 'name': 'Omit', 'description': 'Qtask: ', 'identifier': 'omt'},
        {'uuId': '162d0b5e-3586-4032-8e09-e73d51ca1b23', 'name': 'On Hold', 'description': 'Qtask: ', 'identifier': 'hld'},
        {'uuId': 'dbbf5da2-27ee-420c-8266-c813706d04b7', 'name': 'On Hold', 'description': 'Qtask: OUTDATED\n', 'identifier': 'smhld'},
        {'uuId': '77669e0a-aab5-459b-81fd-97553749e9d0', 'name': 'Pending', 'color': '#fff45d', 'description': 'Qtask: ', 'identifier': 'pend'},
        {'uuId': 'b6947431-17fb-41d6-9b21-407a7700da13', 'name': 'Pre Greenlight', 'color': '#f86c6b', 'description': 'Project is in pre greenlight stage'},
        {'uuId': 'bd376681-8e17-4175-9b6a-e783581bbdf9', 'name': 'Pre-Prod', 'color': '#f86c6b', 'description': 'Project is started and we are in pre-production'},
        {'uuId': 'a9354f15-741d-4974-87a3-1dfec3b397d8', 'name': 'Preview', 'description': 'Qtask: ', 'identifier': 'prw'},
        {'uuId': '5ab79992-affb-44dd-92ad-28903e91f502', 'name': 'Ready', 'color': '#4dbd74', 'description': 'Qtask: ', 'identifier': 'rdy'},
        {'uuId': '77962295-35be-4756-9d92-f4f1244e0d12', 'name': 'Rejected', 'color': '#ff0400', 'description': 'Qtask: ', 'identifier': 'rej'},
        {'uuId': '9de40353-142e-4467-945a-6edf2ad17162', 'name': 'Requested', 'color': '#fff45d', 'description': 'Staff resource request is pending', 'identifier': ''},
        {'uuId': 'c2bec2db-4e67-48f3-8ca7-55161ea7f6b7', 'name': 'Resume', 'description': 'Qtask: ', 'identifier': 'rsum'},
        {'uuId': 'a6751626-060f-438a-bc4a-9a440b8b276c', 'name': 'Running', 'description': 'Qtask: ', 'identifier': 'run'},
        {'uuId': '515f3325-9101-4960-9e4a-9dc9d657926c', 'name': 'Slap', 'description': 'Qtask: ', 'identifier': 'slap'},
        {'uuId': 'cdd82f10-5310-4600-a2ae-198ac03fbbe4', 'name': 'Started', 'description': 'Qtask: ', 'identifier': 'started'},
        {'uuId': '74b99650-213c-42f4-94ff-63789bafb31c', 'name': 'TechCheck', 'description': 'Qtask: ', 'identifier': 'tchk'},
        {'uuId': '75018976-2927-45b7-a6ab-4a0deff5bc96', 'name': 'TechFix', 'description': 'Qtask: ', 'identifier': 'tfix'},
        {'uuId': 'bad9cf39-26c5-405d-a2b5-33742dd25335', 'name': 'To Approval', 'description': 'Qtask: ', 'identifier': 'rev'},
        {'uuId': 'd686a36c-07ff-49f9-8310-ff51bef55d95', 'name': 'Urgent', 'description': 'Qtask: ', 'identifier': 'urg'},
        {'uuId': '814cb9c5-e9ec-4921-98c4-f2fcd314341d', 'name': 'View', 'description': 'Qtask: ', 'identifier': 'view'},
        {'uuId': '12cbcfce-7d43-464a-b2ef-9240213b834f', 'name': 'Wait', 'description': 'Qtask: ', 'identifier': 'wait'},
        {'uuId': '8109dad6-a0f8-46ea-9eea-41b2185601ad', 'name': 'Wishlist', 'description': 'Qtask: ', 'identifier': 'wish'},
    ]
}
##stagparty = Stage.get(Stage.list())
##{'uuId': '22724bf1-08e7-4475-bd48-25bc92ddd614',
## 'name': 'Handout',
## 'description': 'Qtask: ',
## 'identifier': 'hand'}

# Define the mapping of stages and statuses
stage_status_mapping = {
    'Handout': 'hand',
    'Delivered': 'dlvr',
    'Ignore': 'ign',
    'Greenlit': None,  # No clear match
    'Pre-Prod': 'pend',
    'Finished': 'fin',
    'In Progress': 'ip',
    'View': 'view',
    'Final': 'cmpt',
    'Ready': 'rdy',
    'Rejected': 'rej',
    'Bidding': None,  # No clear match
    'Approved': 'apr',
    'Not Ready': None,  # No clear match
    'Omit': 'omt',
    'To Approval': 'prw_apr',
    'TechCheck': 'tchk',
    'On Hold': 'hld',
    'Preview': 'prw',
    'Urgent': 'urg',
    'Complete': 'cmpt',
    'Slap': 'slap',
    'Started': 'started',
    'Pre Greenlight': None,  # No clear match
    'In Production': 'run',
    'Booked': None,  # No clear match
    'Requested': None,  # No clear match
    'Application': None,  # No clear match
    'Pending': 'pend',
    'TechFix': 'tfix',
    'Wishlist': 'wish',
    'Wait': 'wait',
    'Resume': 'rsum',
    'Running': 'run',
    'Denied': 'rej'
}

# Identify stages without a qshot status match
no_match_stages = [stage for stage, status in stage_status_mapping.items() if status is None]

STATUS_CONFIG = [
    ['wtg',        'Not Ready',           'qicons.qshot.waiting_to_start'],
    ['hand',       'Handout',             'qicons.qshot.handout'],
    ['rdy',        'Ready',               'qicons.shotgun.rdy'],
    ['dlvr',       'Delivered',           'qicons.shotgun.dlvr'],
    ['slap',       'Slap',                {'icon': 'qicons.qshot.handout',  'steps': ['comp']}],
    ['prw',        'Preview',             'qicons.shotgun.prw'],
    ['prw_apr',    'Preview Approved',     'qicons.shotgun.prw_apr'],
    ['urg',        'Urgent',              'qicons.qshot.urgent'],
    ['ip',         'In Progress',         'qicons.qshot.sg_ip_yellow'],
    ['wait',       'Wait',                'qicons.shotgun.hld'],
    ['rsum',       'Resume',              'qicons.qshot.resume'],
    ['prv_ip',     'Preview in Progress', 'qicons.shotgun.prw'],
    ['prv_fin',    'Preview Done',        'qicons.shotgun.prw_apr'],
    ['pend',       'Pending',             'qicons.apps.qube_grey'],
    ['cloud_pend', 'Cloud Pending',       'qicons.qshot.cloud_pend'],
    ['cloud_run',  'Cloud Running',       'qicons.qshot.cloud_run'],
    ['started',    'Started',             'qicons.apps.qube_green_dot'],
    ['run',        'Running',             'qicons.apps.qube'],
    ['view',       'View',                'qicons.qshot.tv'],
    ['rev',        'To Approval',         'qicons.shotgun.rev'],
    ['apr',        'Approved',            'qicons.shotgun.apr'],
    ['rej',        'Rejected',            'qicons.shotgun.rej'],
    ['cmpt',       'Complete',            'qicons.shotgun.cmpt'],
    ['tchk',       'TechCheck',           'qicons.qshot.techCheck'],
    ['tchk',       'TechCheck',           'qicons.qshot.techCheck'],
    ['tfix',       'TechFix',             'qicons.qshot.techFix'],
    ['wish',       'Wishlist',            'qicons.qshot.wish'],
    ['fin',        'Final',               'qicons.shotgun.fin'],
    ['omt',        'Omit',                'qicons.shotgun.omt'],
    ['Omit',       'Omit',                'qicons.shotgun.omt'], # error, just not risking anything
    ['ign',        'Ignore',              'qicons.shotgun.omt'],

    ['hld',        'On Hold',             'qicons.qshot.paused'], # hld & smhld are the same!
    ['hld2',       'On Hold',             'qicons.qshot.paused'], # hld & smhld are the same!
    ['paused',     'On Hold',             'qicons.qshot.paused'], # hld & smhld are the same!
    ['smhld',      'On Hold',             'qicons.shotgun.hld'], # hld & smhld are the same!

    ['stop',       'Stopped',             'qicons.qshot.stop'],

    ['vwd',        'Viewed',              'qicons.qshot.green_check12'],
    ['shoot_done', 'Shoot Done',          'qicons.qshot.sg_task'],
    ['resized',    'Resized',             'qicons.qshot.sg_task'],
    ['denoised',   'Denoised',            'qicons.qshot.sg_task'],

    ['stbrd_1',        'Stboard 1', ''],
    ['edit_1',         'Edit 1'   , ''],
    ['audio_xsheet_error','Audio/Xsheet Error',    'qicons.qshot.audio_error'],
    ['audio_error',    'Playback Audio Error',     'qicons.qshot.audio_skip'],
    ['audio_fixed',    'Audio Fixed',              'qicons.qshot.audio_fx'],
    ['audio_correct',  'Audio Correct', ''],
    ['edit_error',     'Edit Error',               'qicons.qshot.edit_error'],
    ['conform_error',  'Conform Error',            'qicons.qshot.conform_error'],
    ['conform_error_fixed','Conform Error Fixed',  'qicons.qshot.conform_error_fixed'],
    ['merge_shots',    'Merge Shots',              'qicons.qshot.shot_merge'],
    ['split_shots',    'Split Shots',              'qicons.qshot.shot_split'],
    ['retime',         'Retime',                   'qicons.qshot.shot_retime'],
    ['length_change',  'Length Changed',           'qicons.qshot.shot_length_change'],
    ['tv_crowd',       'Tv/Crowd',                 ''], # qicons.qshot.tv_crowd

    ['missing',       'Missing',         ''], #'qicons.qshot.movie_missing'],
    ['new',           'New',             'qicons.icons.star'],
    ['in_edit',       'In Edit',         'qicons.qshot.edit_error'],

    ['test',          'Test',            'qicons.qshot.watermark'],
    ['unknown',       'Unknown',         'qicons.icons.questionmark'],
    ['use_cleanup',   'Use Cleanup',     'qicons.tasks.cleanup_12'],
    ['deflickered',   'Deflickered',     'qicons.qshot.focus'],
    ['autocrop',      'AutoCrop',        'qicons.actions.crop_darkbg'],
    ['purge',         'Purge',           'qicons.actions.kill'],
    ['deleted',       'Deleted',         'qicons.actions.trash'],
    ['purged',        'Purged',          'qicons.actions.kill'],
    ['moved',         'Moved',           'qicons.actions.move_files'],
    ['redo',          'Redo',            'qicons.actions.redo_red'],
    ['resubmit',      'Resubmit',        'qicons.actions.redo_red'],
    ['anim_ready',    'Anim Ready',      'qicons.icons.very_happy'],

    ['unread',        'Unread',          'qicons.icons.star'], # note
    ['read',          'Read',            'qicons.gui.checkbox_12_grey'], # note
    ['closed',        'Closed',          'qicons.actions.lock'], # note

    # TaskWork
    ['check',       'Check',             'qicons.qshot.techCheck'],
    ['fix',         'Fix',               'qicons.qshot.techFix'],
    ['move',        'Move',              'qicons.shotgun.dlvr'],

    # taskworks
    ['chk', 'Review', 'qicons.qshot.green_check12']

]
_qshot_statuses = {st[0]: st for st in STATUS_CONFIG}


class PoStage(object):
    def __init__(self, uuId, name, color, description, identifier):
        self.uuId = uuId
        self.name = name
        self.color = color
        self.description = description
        self.identifier = identifier
        self.tasks = []  # Tasks linked to this stage
        self._qshot_statusdata = _qshot_statuses.get(self.identifier, {})
        if self._qshot_statusdata:
            self.qshot_status:str = self._qshot_statusdata[0]
        else:
            self.qshot_status:str = ''

    def __repr__(self):
        return f"<PoStage {self.name}/{self.qshot_status[0] if self.qshot_status else None})>"

STAGES = {}
for stage in stages['fullgass']:
    STAGES[stage['uuId']] = PoStage(
        stage['uuId'], stage['name'], stage.get('color', None),
        stage['description'], stage.get('identifier', None)
    )

STATUSES = {pstag.qshot_status: pstag for pstag in STAGES.values() if pstag.qshot_status}
STATUSES