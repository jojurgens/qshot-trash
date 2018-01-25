"""This doesnt actually do squad diddley - just testing, man"""
from qshot.gui import getTabModule
tabmodule = getTabModule()

class EntityTabWidget(tabmodule.EntityTabWidget):
    _widget_namex = 'Task'
    __debug = loggers.register_logger('hakke_asset.EntityTabWidget').debug

    def _buildLinkedTasksTab(self, page_type):
        self.tabs['Task'] =  LinkedTasksTab(self, self.config_page)
        label = ['Tasks','Related Tasks'][page_type in ('Assetfile', 'Task')]
        self.addTab(self.tabs['Task'], qicons2.shotgun.Task.getQIcon(), label)

SHOW_SUBPANEL = False
class LinkedTasksTab(tabmodule.LinkedTasksTab):
    _widget_namex = 'Task'
    __debug = loggers.register_logger('hakke_asset.LinkedTasksTab').debug

    def build(self):
        self.__debug('')
        args = self.args
        # silly hack - forcing grouping on parent_step should be passed in a much
        # better way. But just testing import mechanism anyway
        #self.args['config_page']['gridConfig']['grouping_NEW_CONFIG'] = 'parent_step'
        #self.args['config_page']['gridConfig']['squad diddley'] = 'digga digga dooh'
        self.content = self.page_module.Page(self, self.appx, **self.args)

        self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
        self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
        self.content.HACKSHIT_EntityTab = self
        self.content.build()