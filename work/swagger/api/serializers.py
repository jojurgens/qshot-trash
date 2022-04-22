from flask_restplus import fields
from restplus import api

##blog_post = api.model('Blog post', {
##    'id': fields.Integer(readOnly=True, description='The unique identifier of a blog post'),
##    'title': fields.String(required=True, description='Article title'),
##    'body': fields.String(required=True, description='Article content'),
##    'pub_date': fields.DateTime,
##    'category_id': fields.Integer(attribute='category.id'),
##    'category': fields.String(attribute='category.name'),
##})

pagination = api.model('A page of results', {
    'page': fields.Integer(description='Number of this page of results'),
    'pages': fields.Integer(description='Total number of pages of results'),
    'per_page': fields.Integer(description='Number of items per page of results'),
    'total': fields.Integer(description='Total number of results'),
})

##page_of_blog_posts = api.inherit('Page of blog posts', pagination, {
##    'items': fields.List(fields.Nested(blog_post))
##})
##
##category = api.model('Blog category', {
##    'id': fields.Integer(readOnly=True, description='The unique identifier of a blog category'),
##    'name': fields.String(required=True, description='Category name'),
##})
##
##category_with_posts = api.inherit('Blog category with posts', category, {
##    'posts': fields.List(fields.Nested(blog_post))
##})

project = api.model('Project', {
    'id': fields.Integer(readOnly=True, description='The unique identifier of a blog post'),
    'code': fields.String(required=True, description='Article title'),
    'name': fields.String(required=True, description='Article title'),
})

entity = api.model('Entity', {
    'id': fields.Integer(readOnly=True, description='The unique identifier of a blog post'),
    'code': fields.String(required=True, description='Entity code - some entity types have `name` as well'),
    'project': fields.Nested(project, allow_null=False, as_list=False),
})

entity_post = api.model('EntityPost', {
    #'id': fields.Integer(readOnly=True, description='The database id of an entity'),
    'entity_type': fields.String(required=True, description='Which entity typ to create.'),
    'code': fields.String(required=True, description='Entity code - some entity types have `name` as well'),
    'project_id': fields.Integer(readOnly=True, description='The database id of a project. Most entity types require this.'),
})

step = api.model('Step', {
    'weight': fields.Integer(readOnly=True, description='Sort order'),
    'code': fields.String(required=True, description='Internal name'),
    'name': fields.String(required=True, description='Display name'),
    'icon': fields.String(required=True, description='Funky png'),
})

status = api.inherit('Task statuses', step, {
    'progress': fields.Integer(readOnly=True, description='Snipp snepp snerps'),
})