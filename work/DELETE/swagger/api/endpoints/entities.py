import os, sys, time
import datetime as dt
import logging

from flask import request
from flask_restplus import Resource
from ..restplus import api
from .. import parsers
from .. import serializers
import qshot.api

log = logging.getLogger(__name__)
ns = api.namespace('entities', description='Main api operations on entities')


@ns.route('/')
class EntityCollection(Resource):
    @api.expect(parsers.entities_arguments)
    def get(self):
        args = parsers.entities_arguments.parse_args(request)
        #logging.info('qshot find {type}/{project_id}'.format(**args))
        filters = []
        if args['project']:
            if all([x.isdigit() for x in args['project']]):
                if args['type']=='Project':
                    filters.append(['id', 'is', args['project']])
                else:
                    filters.append(['project_id', 'is', args['project']])
            else:
                if args['type']=='Project':
                    filters.append(['code', 'is', args['project']])
                else:
                    filters.append(['projectname', 'is', args['project']])

        if args['entity']:
            if all([x.isdigit() for x in args['entity']]):
                filters.append(['id', 'is', args['entity']])
            else:
                filters.append(['code', 'is', args['entity']])


        entities = qshot.api._fnd(args['type'], filters,
                                  map_entity = True)
        result = [x.extract() for x in entities]

        for x in result:
            x['project'] = x['project']['_HASH']
            for k in ('projectname', 'retired','project_id', 'animatable',):
                x.pop(k, None)
            for k, v in x.items():
                if k.startswith('_'):
                    x.pop(k)
                elif isinstance(v, dt.datetime):
                    x[k] = str(v)
        logging.debug('Found {0} bananas'.format(len(result)))
        return result

    @api.expect(serializers.entity_post)
    def post(self):
        """
        Creates a new blog post.
        """
        #create_blog_post(request.json)
        logging.debug('Supposedly created an entity, but just retuirning dummy data, you know')
        return {'a':1}, 201


##@ns.route('/<int:id>')
##@api.response(404, 'Post not found.')
##class EntityItem(Resource):
##
##    @api.marshal_with(blog_post)
##    def get(self, id):
##        """
##        Returns a blog post.
##        """
##        return Post.query.filter(Post.id == id).one()
##
##    @api.expect(blog_post)
##    @api.response(204, 'Post successfully updated.')
##    def put(self, id):
##        """
##        Updates a blog post.
##        """
##        data = request.json
##        update_post(id, data)
##        return None, 204
##
##    @api.response(204, 'Post successfully deleted.')
##    def delete(self, id):
##        """
##        Deletes blog post.
##        """
##        delete_post(id)
##        return None, 204
##
##
####@ns.route('/archive/<int:year>/')
####@ns.route('/archive/<int:year>/<int:month>/')
####@ns.route('/archive/<int:year>/<int:month>/<int:day>/')
####class PostsArchiveCollection(Resource):
####
####    @api.expect(entities_arguments, validate=True)
####    @api.marshal_with(page_of_blog_posts)
####    def get(self, year, month=None, day=None):
####        """
####        Returns list of blog posts from a specified time period.
####        """
####        args = entities_arguments.parse_args(request)
####        page = args.get('page', 1)
####        per_page = args.get('per_page', 10)
####
####        start_month = month if month else 1
####        end_month = month if month else 12
####        start_day = day if day else 1
####        end_day = day + 1 if day else 31
####        start_date = '{0:04d}-{1:02d}-{2:02d}'.format(year, start_month, start_day)
####        end_date = '{0:04d}-{1:02d}-{2:02d}'.format(year, end_month, end_day)
####        posts_query = Post.query.filter(Post.pub_date >= start_date).filter(Post.pub_date <= end_date)
####
####        posts_page = posts_query.paginate(page, per_page, error_out=False)
####
####        return posts_page
