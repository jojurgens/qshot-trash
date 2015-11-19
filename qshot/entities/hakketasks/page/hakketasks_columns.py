import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot.entities.task.page.task_columns import *
import qshot.entities.hakketasks.page.hakketasks_cell as cell
from qshot.config_tasks import get_steps3

class ColumnConfig(ColumnConfig):

    def getColumns(self):
        gridConfig = self.gridConfig
        defaultWidths = self.args['defaultColumnWidths']
        isSubTab = self.gridConfig['config_page']['is_subtab']

        columnConfig = [
            ('hack',          '.',         'str',      False,  {'hidden':True, 'private':True}),
            ('SORT_FIELD',   '',          'int',      False,   {'hidden':True, 'private':True}),
            #TaskThumbnailColumn(width=defaultWidths['thumbnail'], gridConfig=gridConfig),
            ('id',            '',          'id',       False,   {'hidden': True}),

            #('projectname',   'Project',   'str',      False  , {'hidden': isSubTab, 'private': isSubTab}),

            ('code',    'Task name',          'str',        False, {'hidden': True}),
            ('link',    'Link',          'str',        False,
             {'hidden': True,
              'cellClass':task_cell.TaskLinkCell,
              'cellDelegateClass': task_cell.TaskLinkDelegate
              }),

            #TaskUserColumn(gridConfig=gridConfig),
            ('approved_by',   'Approved\nBy',    'str',   False  , {'width': 66}),
            #('approver_comment', 'Comment',    'str',   False  , {}),
        ]

        from qshot.qt.color import Color2
        designGreen   = Color2((76, 108, 83))
        sculptLilla   = Color2((103, 81, 123))
        puppetBlue    = Color2((54,99,113))


        #colors = ['design':

        for step in get_steps3('Asset', 'hakkebakke'):
            if ':' in step.code: # huh - if ':' in step includes 'puppet'
                color = {
                    'design': designGreen,
                    'sculpt': sculptLilla,
                    'puppet': puppetBlue}[step.code.split(':')[0].lower()]
                name = step.name
                if hasattr(step, 'prettyname'):
                    name = step.prettyname
                columnConfig.append(
                    cell.TaskStatusColumn(code=step.code+'-status',
                                          nicename=name,
                                          mapShitbangHackLalala=True,
                                          yet_another_color_config = color,
                                          gridConfig=gridConfig))
        return columnConfig