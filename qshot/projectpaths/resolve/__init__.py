from .helpers import normpath, ResolvePathError
#from .project import split_projectdir
#from .project import resolve_project
from .version import resolve_version, is_versionnumber, get_versiondata, resolve_version

def resolve_path(entity_type, path):
    if entity_type.lower()=='project':
        return resolve_project(path)
    elif entity_type.lower()=='version':
        return resolve_version(path)
    elif entity_type.lower()=='versiondata':
        return get_versiondata(path)