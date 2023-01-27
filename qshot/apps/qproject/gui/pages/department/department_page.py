import os, sys, datetime
from qshot import constants as c
from qshot import loggers
import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
import qshot.apps.qproject.gui.pages.position.form.position_form as form


class Page(entity_page.EntityPage):
	page_type = 'Department'

