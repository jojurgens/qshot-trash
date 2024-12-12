from qshot.config.debug2 import DEBUGGERI
ACCORDION2 = DEBUGGERI.accordion2

if ACCORDION2:
	from .accordion2 import *
else:
	from .accordion import *
