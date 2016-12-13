#rock_n_roll/apps.py
from django.apps import AppConfig

class Qshot1Config(AppConfig): # Our app config class
    name = 'qshot1'
    verbose_name = "Rock'n roll"
    
    def hello_world(self):  
        print __file__
        
    @property
    def qshot(self):
        import qshot
        return qshot
        
    @property
    def api(self):
        import qshot.api
        return qshot.api
        
    @property
    def sql(self):
        import qshot.sql.model
        return qshot.sql.model
        
    @property
    def gui(self):
        import qshot
        return qshot.qshot()