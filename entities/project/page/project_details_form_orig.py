# -*- coding: utf-8-*-
from qshot.entities.project.page.project_details_orig import *

class DetailsForm(Details):
	def __init__(self, *args, **kwargs):
		super(DetailsForm, self).__init__(*args, **kwargs)