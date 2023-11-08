"""
	>>> tpl = qtp.get_template()
	>>> import qtemplates as qtp
	>>> tpl = qtp.get_template()
	>>> tpl
	<PathTemplate (template_2020.yml) at 0x46721C8>
	...
	>>> tpl.assetdir
	<TemplateEntry '{projectdir}/asset/{type}/{asset}' at 0x4689708>
	...
	>>> tpl.assetdir.help
	The root folder for each individual asset. For example 'movie/assets/prop/my_prop'
	Template: '{projectdir}/asset/{type}/{asset}'
	...
	>>> tpl.assetdir.format(projectdir='C:/movie', type='animals', asset='dog')
	Path(u'C:/movie/asset/animals/dog')
	...
	>>> qtp.get('assetdir', type='animals', asset='dog')
	Path(u'asset/animals/dog')
	...
	>>> qtp.get('assetdir', projectdir='C:/movie', type='animals', asset='dog')
	Path(u'C:/movie/asset/animals/dog')
	...
	>>> qtp.get('assetdir', project={'code': 'movie', 'id':1, 'path_root': 'C:/movie'}, type='animals', asset='dog')
	Path(u'C:/movie/asset/animals/dog')

"""
# from __future__ import absolute_import
__version__ = '1.0c'

from . import config
from . import resolve
from . import template
from . import template_load
from . import util

from .template import get, _get_value
from .template_load import get_template
from .util import normpath, _normpath,  join_rootdir
