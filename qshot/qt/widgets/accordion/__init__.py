from qshot.config.debug2 import DEBUGGERI

if DEBUGGERI.accordion2:
	from .accordion2 import *
else:
	from .accordion import *
