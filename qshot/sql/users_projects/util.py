from sqlalchemy import Column, Integer, String, Boolean, Integer, Date, ForeignKey, Text, DateTime


class QprojectMixin(object):
    sync_status = Column(String(2222))
    sync_date = Column(DateTime)