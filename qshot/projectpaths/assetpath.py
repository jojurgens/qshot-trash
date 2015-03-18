#!/usr/bin/python
# -*- coding: utf-8-*-
from qshot import Path
try:
    from qshot.programs.maya.scene import MayaScene
except:
    class MayaScene(object):
        pass
from qshot.config import FEATURE, COMMERCIAL

_TEST = False

def projectdir(project=None, project_type='', client='', **swallow):
    projectname, root_dir, project_type, client = \
        _resolve_project_arguments(project, project_type, client)

    if not project_type or not projectname or not client:
        raise ArithmeticError('Must pass entity or project_type, projectname and client')

    if _TEST:
        return Path('C:/assetpath', projectname)
    else:
        if project_type in ('commercial', 'pitch', 'promotion'):
            return Path(COMMERCIAL, client, projectname)
        else:
            return Path(FEATURE, projectname)

get_projectdir = projectdir


def _resolve_project_arguments(project, project_type, client):
    if isinstance(project, basestring):
        projectname = project
        project = None
        root_dir = None
    else:
        if not project['entity_type']=='Project':
            raise ArithmeticError('entity must be Project')
        projectname = project['code']
        root_dir = project.get('root_dir')
        if not project_type:
            project_type = project['project_type']
        if not client:
            client = project.get('client')


    if project_type=='feature':
        client = -1

    return projectname, root_dir, project_type, client


class _AssetPathbase(Path):
    TYPE = 'AssetPath'
    template = '{projectdir}/asset/{asset_type}/{code}'
    #template_stepdir = '{projectdir}/assets/{asset_type}/{code}/{stepdir}'
    #template_step = '{projectdir}/assets/{asset_type}/{code}/{stepdir}'
    #template_devdir = '{projectdir}/assets/{asset_type}/{code}/{stepdir}/dev'
    #template_devfile = '{projectdir}/assets/{asset_type}/{code}/{stepdir}/dev/{code}_{step}.ma'
    #template_devfile = '{devdir}/{code}_{step}_'

    def __new__(class_, *args, **kwargs):
        path, loc = class_._init(**kwargs)
        return unicode.__new__(class_, unicode(path))

    def __init__(self,
                 projectname = '',
                 project_type = '',
                 project_client = '',
                 projectdir = '',
                 code = '',
                 asset_type = '',
                 root = '',
                 step = '',
                 stepdir = '',
                 master = '',
                 ASSET_ROOT = None,
                 projectdata = None,
                 assetdata = None,
                 ):
        loc = locals().copy()
        del(loc['self'], loc['master'])
        path, loc = self._init(**loc)
        self.__dict__ = loc
        self._master = master
        self.DICT = self.__dict__

        if not isinstance(self.root, AssetPath):
            self.root = self
        self.ID = id(self.root)


    @classmethod
    def _init(class_, **kwargs):
        if not kwargs.get('projectdir'):
            kwargs['projectdir'] = get_projectdir(kwargs['projectname'],
                                                  kwargs['project_type'],
                                                  kwargs.get('project_client'))


##		if not kwargs.get('dev_dir'):
##			if kwargs.get('is_dev'):
##				if kwargs.get('step') in ('design','output'):
##					kwargs['dev_dir'] = ''
##				else:
##					kwargs['dev_dir'] = '/dev'
##			else:
##				kwargs['dev_dir'] = ''

        kwargs['stepdir'] = ''
        step = kwargs.get('step')
        if step:
            if step in ('fur','hair','cloth','sim','shading'):
                kwargs['stepdir'] = '/look'
            elif step=='proxy':
                kwargs['stepdir'] = '/model'
            elif step=='skin':
                kwargs['stepdir'] = '/rig'
            else:
                kwargs['stepdir'] = '/'+step

        if kwargs.get('root') not in (None,'','None'):
            path = str(kwargs['root'])
            # temp hacky: Older projects have relative asset path; knutsen and solan2 have absolute paths.
            # Once they're finished, all projects will have relative paths in db
            if ':' not in path: # only works on windows!
                path = kwargs['projectdir'] + '/' + path
            path = path.replace('\\','/').replace('//', '/') # doesnt work with unc paths
        else:
            try:
##                if kwargs['is_devdir']:
##                	template = class_.template
                kwargs['asset_type'] = kwargs['asset_type'].lower()
                path = class_.template.format(**kwargs)
##                kwargs['root'] = path# Path('{projectdir}/assets/{asset_type}/{code}'.format(**kwargs))
            except KeyError as err:
                raise KeyError("Could not format path template '%s'. Missing key %s" % (class_.template, err))

##		if kwargs.get('root'):
##			kwargs['root'] = Path(kwargs['root'])
##		else:
##			kwargs['root'] = Path('{projectdir}/assets/{asset_type}/{code}'.format(**kwargs))

        if kwargs['stepdir']:
            path += kwargs['stepdir']

##		if _TEST:
##			path = path.replace('N:', 'C:/assetpath_test')
##			kwargs['projectdir'] = kwargs['projectdir'].replace('N:', 'C:/assetpath_test')
##			kwargs['root'] = kwargs['root'].replace('N:', 'C:/assetpath_test')
        return path, kwargs

    def _apply_dict(self, paths):
        if isinstance(paths, basestring):
            paths.__dict__ = self.__dict__.copy()
            return paths
        for p in paths:
            p.__dict__ = self.__dict__.copy()
        return paths

##	def __repr__(self):
##		return "%s(%s, project='%s', code='%s', type='%s')" % (self.__class__.__name__, self,
##		                                                       self.projectname, self.code, self.asset_type)

class AssetPath(_AssetPathbase):

##	#@property
##	def dev(self):
##		return Path(self, 'dev')
    def __getattr__(self, key):
        if key=='dev':
            raise AttributeError('Asset root folders have no dev folder. You need to get a pipeline step folder first')
        if key=='master':
            raise AttributeError('Asset root folders have no master file. You need to get a pipeline step folder first. You may also try AssetFile.published')
        super(AssetPath, self).__getattr__(key)

    create = _AssetPathbase.mkdir

    # --------------------------------------------------------------------------
    def default_files(self):
        return []

    def default_dirs(self):
        #path = AssetStepDir('{root}/{step}'.format(**self.__dict__))
        #path.__dict__ = self.__dict__.copy()
        dirs = [self.design, self.sculpt, self.proxy, self.model, self.shapes,
                self.texture, self.look, self.rig, self.skin]
        return sorted(set(dirs))

    def _template_file(self):
        default_files_folder = Path(self.projectdir, 'asset/resources')
        if not default_files_folder.exists():
            default_files_folder = Path(__file__, 'resources')

        for f in self.default_files():
            f.parent.mkdir()
            if f.ext=='.mb':
                fisk = default_files_folder / 'asset_startfile.mb'
                fisk.copy(f)
            elif f.ext=='.ma':
                fisk = default_files_folder / 'asset_startfile.ma'
                fisk.copy(f)


##	def mkdefault_files(self):
##		default_files_folder = Path(self.projectdir, 'asset/resources')
##		if not default_files_folder.exists():
##			default_files_folder = Path(__file__, 'resources')
##
##		for f in self.default_files():
##			f.parent.mkdir()
##			if f.ext=='.mb':
##				fisk = default_files_folder / 'asset_startfile.mb'
##				fisk.copy(f)
##			elif f.ext=='.ma':
##				fisk = default_files_folder / 'asset_startfile.ma'
##				fisk.copy(f)
##
##	def mkdefault_dirs(self):
##		for f in self.default_dirs():
##			f.mkdir()
    # --------------------------------------------------------------------------

    def _get_data(self, step):
        kwargs = self.__dict__.copy()
        del(kwargs['DICT'], kwargs['ID'])
        kwargs['step'] = step
        kwargs.pop('_master', None)
##        if not self.ASSET_ROOT:
##        	kwargs['ASSET_ROOT'] = self
        return kwargs

    # --------------------------------------------------------------------------


    def get(self, step):
        if step in ('design','sculpt','model','proxy','shapes','texture','fur',
                    'hair','cloth','shading','look','rig','skin'):
            return AssetDesign(**self._get_data(step))
        else:
            raise ValueError("Unknown step: '%s'" % step)


    @property
    def published(self):
        pth = Path(self, self.code + '.mb')
        return self._apply_dict(pth)

    @property
    def design(self):
        return AssetDesign(**self._get_data('design'))
    @property
    def sculpt(self):
        return AssetSculpt(**self._get_data('sculpt'))
    @property
    def model(self):
        return AssetModel(**self._get_data('model'))
    @property
    def proxy(self):
        return AssetModel(**self._get_data('proxy'))
    @property
    def shapes(self):
        return AssetShapes(**self._get_data('shapes'))
    @property
    def texture(self):
        return AssetTexture(**self._get_data('texture'))
    @property
    def fur(self):
        return AssetLook(**self._get_data('fur'))
    @property
    def hair(self):
        return AssetLook(**self._get_data('hair'))
    @property
    def cloth(self):
        return AssetLook(**self._get_data('cloth'))
    @property
    def shading(self):
        return AssetLook(**self._get_data('shading'))
    @property
    def look(self):
        return AssetLook(**self._get_data('look'))
    @property
    def sim(self):
        raise NotImplementedError
    @property
    def rig(self):
        return AssetRig(**self._get_data('rig'))
    @property
    def skin(self):
        return AssetRig(**self._get_data('skin'))


    @property
    def parent(self):
        return Path(str(self)).parent

    def replace(self, text):
        path = unicode(self).replace


class AssetFile(Path):

    def create(self):
        if self.exists():
            raise OSError("%s already exists" % self)
        self.parent.mkdir()
        return self.write('')

class Folder(Path):
    def create(self):
        return self.mkdir()

    @property
    def parent(self):
        return self._parent


class MayaScene(MayaScene):
    def create(self):
        if self.exists():
            raise OSError("%s already exists" % self)
        #default_files_folder = Path(self.projectdir, 'asset/resources')
        startfile = Path(self.projectdir, 'asset/resources', 'asset_startfile' + self.ext.lower())

##		if self.ext.lower()=='.ma':
##			startfile = default_files_folder / 'asset_startfile.ma'
##		else:
##			startfile = default_files_folder / 'asset_startfile.mb'

        if not startfile.exists():
            startfile = Path(Path(__file__).parent, 'resources/asset_startfile' + self.ext.lower())

        startfile.copy(self)
        try:
            startfile.touch()
        except:
            pass
        return self


class AssetStepDir(_AssetPathbase):
    #def __init__(self, *args, **kwargs):
    #	super(AssetStepDir, self).__init__(*args, **kwargs)

    def __getattr__(self, key):
        if hasattr(AssetPath, key):
            raise AttributeError("The attribute '%s' is only available on the AssetPath class (the asset root folder)"%key)
        raise AttributeError("class %s has no attribute '%s'" % (self.__class__.__name__, key))

    def create(self):
        self.mkdir()

    @property
    def dev(self):
        path = Folder(str(self) + '/dev')
        path.__dict__ = self.__dict__.copy()
        path._parent = self
        return path

##	#@property
##	def master(self):
##		if self._master:
##			if '/' not in self._master and '\\' not in self._master:
##				return Path(self.root, self._master)
##			else:
##				return Path(self._master)
##		return Path(self.root, self.code + '.mb')

    @property
    def master(self):
        path =  AssetFile(self.dev,  ('%s_%s.ma' % (self.code, self.step)))
        return self._apply_dict(path)

    @property
    def published(self):
        path = AssetFile(str(self), '%s_%s.mb' % (self.code, self.step))
        return self._apply_dict(path)

    def ancestor(self):
        return 'model'

    def descendants(self):
        return self.root.rig, 'skin'

    def default_dirs(self):
        files = [
            self,
            Folder('{root}/{step}/dev'.format(**self.__dict__))]
        #return files

        if '_master' in self.__dict__:
            KeyError('_master')

        return self._apply_dict(files)

    def default_files(self):
        files = map(MayaScene, [
            '{root}/{step}/dev/{code}_{step}.ma'.format(**self.__dict__),
            '{root}/{step}/{code}_{step}.mb'.format(**self.__dict__)])
        return self._apply_dict(files)


class AssetDesign(AssetStepDir):
    TYPE = 'AssetDesign'

    def default_files(self):
        return []

    def default_dirs(self):
##		dev = Folder('{root}/{step}/dev'.format(**self.__dict__))
##		dev.__dict__ = self.__dict__.copy()
##		dev._parent = self
        ref = Folder(str(self)+'/reference')
        ref.__dict__ = self.__dict__.copy()
        ref._parent = self
        return [self, ref]

class AssetModel(AssetStepDir):
    TYPE = 'AssetModel'
class AssetProxy(AssetStepDir):
    TYPE = 'AssetProxy'

class AssetSculpt(AssetStepDir):
    TYPE = 'AssetSculpt'
    def default_files(self):
        return []

class AssetShapes(AssetStepDir):
    TYPE = 'AssetShapes'
class AssetShapes(AssetStepDir):
    TYPE = 'AssetShapes'
class AssetTexture(AssetStepDir):
    TYPE = 'AssetTexture'
    def default_files(self):
        return []


class AssetLook(AssetStepDir):
    TYPE = 'AssetLook'

    def default_files(self):
        #return self.master, + self.published()
        files = [
            AssetFile('{root}/look/dev/{code}_look__{code}.xgen'.format(**self.__dict__)),
            MayaScene('{root}/look/dev/{code}_look.ma'.format(**self.__dict__)),
            AssetFile('{root}/look/{code}_assignment.yaml'.format(**self.__dict__)),
            AssetFile('{root}/look/{code}_{code}.xgen'.format(**self.__dict__)),
            MayaScene('{root}/look/{code}_materials.mb'.format(**self.__dict__)),
            AssetFile('{root}/look/{code}_pref.py'.format(**self.__dict__))]
        return self._apply_dict(files)

    def default_dirs(self):
        files = [
            self,
            Folder('{root}/look/dev'.format(**self.__dict__))]
        if '_master' in self.__dict__:
            KeyError('_master')
        return self._apply_dict(files)

    #@property
    def master(self):
        f = MayaScene('{root}/look/dev/{code}_look.ma'.format(**self.__dict__))
        return self._apply_dict(f)

    #@property
    def published(self):
        f = MayaScene('{root}/look/{code}_materials.ma'.format(**self.__dict__))
        return self._apply_dict(f)


class AssetShading(AssetLook):
    TYPE = 'AssetShading'
class AssetRig(AssetStepDir):
    TYPE = 'AssetRig'

def _resolve(project, asset):
    import time
    from qshot.api._base import resolve
    tm =  time.time()
    import qshot.api.db as db
    connection = db.ConnectionWrapper()
    project = resolve('Project', project, declarative=False, connection=connection)
    print 'Fetch project', round(time.time()-tm, 3), project['code']

    asset =  resolve('Asset', asset, project=project, declarative=False, connection=connection)
    print 'Fetch asset', round(time.time()-tm, 3), asset['code']

    connection.close()
    print 'close', round(time.time()-tm, 3), asset['code']

    return project, asset

def assetdir(project, asset, step=''):
    """
    assetdir('project', 'asset')

    projectname, project_type, project_client, projectdir, code, asset_type, root = '',
    step, stepdir, master
    """
    project, asset = _resolve(project, asset)



    ASSET_ROOT = None

##    if len(args)==1:
##        x, y, step = None, args[0], None
##    elif len(args)==2:
##        x, y, step = args[0], args[1], None
##    elif len(args)==3:
##        x, y, step = args
##    else:
##        raise ArithmeticError('Not enough arguments.')

    path = AssetPath(projectname = project['code'],
                     project_type = project['project_type'],
                     project_client = project['client'],
                     projectdir = project['path_root'],
                     code = asset['code'],
                     asset_type = asset['type'],
                     root = asset['path_root'],
                     master = asset['path_ref'],
                     projectdata = project,
                     assetdata = asset)
    if step:
        path = path.get_step(step)
    return path

##	records = kwargs.get('records', {})
##	if records:
##		if isinstance(kwargs.get('records'), (list, tuple)):
##			records = dict((ass.code, ass) for ass in kwargs['records'])
##
##	from qshot.sql.model import Asset
##	if isinstance(x, Asset):
##		project = x.project
##		asset = x
##	elif isinstance(y, Asset):
##		project = y.project
##		asset = y
##	else:
##		if not isinstance(x, (basestring, int, long)) \
##		   or not isinstance(y, (basestring, int, long)):
##			raise ValueError('Need project and asset name. How else am i gonna do my magic?')
##
##		if y in records:
##			asset = records[y]
##		else:
##			args = []
##			if isinstance(x, basestring):
##				args.append(Asset.projectname==x)
##			else:
##				args.append(Asset.project_id==x)
##			if isinstance(y, basestring):
##				args.append(Asset.code==y)
##			else:
##				args.append(Asset.id==y)
##
##			asset = Asset.find_one(*args)
##
##		project = asset.project
##
##	#if asset.rootdir:
##	projectdir = project.path_root
##	root = asset.path_root
##	if _TEST:
##		projectdir = str(projectdir).capitalize().replace(FEATURE, 'C:/assetpath/')
##		root = str(root).capitalize().replace(FEATURE, 'C:/assetpath/')


##if __name__=='__main__':
##    from qshot.sql.model import Asset
##    p2assets = Asset.find(Asset.projectname=='kurt')
##    for ass in p2assets:
##        if ass.path_root:
##            ass.path_root = ass.path_root.replace('R:/feature/kurt','')
##            print ass.code, ass.path_root, ass.path_ref
##        ass

if __name__=='__main__':
    ass_pelle = assetdir('pelle2','pelle')
    ass_knutsen = assetdir('knutsen','knutsen')
    ass_klatremus = assetdir('hakkebakke','klatremus')
    ass_solan = assetdir('solan2','solan')

    assert ass_pelle     == 'R:/feature/pelle2/asset/char/main/pelle'
    assert ass_knutsen   == 'N:/knutsen/asset/char/knutsen'
    assert ass_klatremus == 'N:/hakkebakke/asset/char/klatremus'
    assert ass_solan     == 'N:/solan2/asset/char/solan'

    ass = AssetPath(projectname='knutsen',
                    project_type='feature',
                    code='knutsen',
                    asset_type='char')

    PENIS = {
        'asset':                 ass,
        'asset.default_files':   ass.default_files(),
        'asset.default_dirs':    ass.default_dirs(),
        #'asset.dev()':          ass.dev,
        #'asset.master,':        ass.master,
        'asset.published()':     ass.published,

        'design':                ass.design,
        'design.default_files':  ass.design.default_files(),
        'design.default_dirs':   ass.design.default_dirs(),
        'design.dev()':          ass.design.dev,
        'design.master,':        ass.design.master,
        'design.published()':    ass.design.published,

        'sculpt':                ass.sculpt,
        'sculpt.default_files':  ass.sculpt.default_files(),
        'sculpt.default_dirs':   ass.sculpt.default_dirs(),
        'sculpt.dev()':          ass.sculpt.dev,
        'sculpt.master,':        ass.sculpt.master,
        'sculpt.published()':    ass.sculpt.published,

        'proxy':                 ass.proxy,
        'proxy.default_files':   ass.proxy.default_files(),
        'proxy.default_dirs':    ass.proxy.default_dirs(),
        'proxy.dev()':           ass.proxy.dev,
        'proxy.master,':         ass.proxy.master,
        'proxy.published()':     ass.proxy.published,

        'model':                 ass.model,
        'model.default_files':   ass.model.default_files(),
        'model.default_dirs':    ass.model.default_dirs(),
        'model.dev()':           ass.model.dev,
        'model.master,':         ass.model.master,
        'model.published()':     ass.model.published,

        'shapes':                ass.shapes,
        'shapes.default_files':  ass.shapes.default_files(),
        'shapes.default_dirs':   ass.shapes.default_dirs(),
        'shapes.dev()':          ass.shapes.dev,
        'shapes.master,':        ass.shapes.master,
        'shapes.published()':    ass.shapes.published,

        'texture':               ass.texture,
        'texture.default_files': ass.texture.default_files(),
        'texture.default_dirs':  ass.texture.default_dirs(),
        'texture.dev()':         ass.texture.dev,
        'texture.master,':       ass.texture.master,
        'texture.published()':   ass.texture.published,

        'look':                  ass.look,
        'look.default_files':    ass.look.default_files(),
        'look.default_dirs':     ass.look.default_dirs(),
        'look.dev()':            ass.look.dev,
        'look.master,':          ass.look.master,
        'look.published()':      ass.look.published,

        'rig':                   ass.rig,
        'rig.default_files':     ass.rig.default_files(),
        'rig.default_dirs':      ass.rig.default_dirs(),
        'rig.dev()':             ass.rig.dev,
        'rig.master,':           ass.rig.master,
        'rig.published()':       ass.rig.published,
    }
    typ = 'asset'
    data = []
    for k in sorted(PENIS.keys()):
        if '.' not in k:
            print '\n' + ('*'*80) + '\n'
        v = PENIS[k]
        if isinstance(v, list):
            if not v:
                print k.ljust(25,'.') + '[]'
            else:
                print k.ljust(25,'.') + repr(v[0])
                if len(v) > 1:
                    print (' '*25) + ('\n'+(' '*25)).join([repr(x) for x in v[1:]])
        else:
            print k.ljust(25,'.') + str(v)
        #print k.ljust(20,'.')+str(PENIS[k])

##
##        entry = {}
##        if k.split('.')[0]!=typ:
##            print
##        typ = k.split('.')[0]
##        try:
##            ID = PENIS[k].ID
##        except:
##            ID = None
##        if 'default' in k and PENIS[k]:
##            entry['path'] = [str(f.replace(f.root.parent, '')) for f in (PENIS[k])]
##            #print '        ', k.ljust(20), [str(f.replace(f.root.parent, '')) for f in (PENIS[k])]
##        else:
##            print ID, k.ljust(20), PENIS[k]
##            entry['path'] = PENIS[k]
##        data.append(entry)
##    ass.look
##    ass.look.model
##    data