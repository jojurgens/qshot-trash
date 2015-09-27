import qconfig.environment as _env
IMAGEMAGICK = _env.getenv('IMAGEMAGICK_LOCAL', _env.getenv('IMAGEMAGICK', True), True, 'warn')
