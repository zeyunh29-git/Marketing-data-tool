from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid
from sqlalchemy import DateTime, String, Date, Integer, Text, UniqueIdentifier

db = SQLAlchemy()

class MarketingEvent(db.Model):
    __tablename__ = 'Marketing_Event'
    __table_args__ = {'schema': 'MKT'}

    event_Id = db.Column(UniqueIdentifier, primary_key=True, default=uuid.uuid4)
    event_category = db.Column(String(50), nullable=False)
    event_name = db.Column(String(255), nullable=False)
    email_date = db.Column(Date, nullable=True)
    event_startdate = db.Column(DateTime, nullable=True)
    event_enddate = db.Column(DateTime, nullable=True)
    owner = db.Column(String(255), nullable=True)
    comments = db.Column(String(255), nullable=True)
    createddate = db.Column(DateTime, nullable=True)
    createdby = db.Column(UniqueIdentifier, nullable=True)
    updateddate = db.Column(DateTime, nullable=True)
    updatedby = db.Column(UniqueIdentifier, nullable=True)
    sql_query = db.Column(Text, nullable=True)
    event_status = db.Column(String(20), nullable=True)

    criteria = db.relationship('MarketingEventCriteria', 
                             backref='event',
                             cascade='all, delete-orphan',
                             primaryjoin="MarketingEvent.event_name == MarketingEventCriteria.event_name")
    
    versions = db.relationship('MarketingEventVersion', 
                             backref='event',
                             cascade='all, delete-orphan',
                             primaryjoin="MarketingEvent.event_name == MarketingEventVersion.event_name")

class MarketingEventCriteria(db.Model):
    __tablename__ = 'Marketing_Event_Criteria'
    __table_args__ = {'schema': 'MKT'}

    event_name = db.Column(String(200), db.ForeignKey('MKT.Marketing_Event.event_name'), nullable=False, primary_key=True)
    criteriatype = db.Column(String(50), nullable=True)
    criteriacolumn = db.Column(String(120), nullable=True)
    data_type = db.Column(String(50), nullable=True)
    operator = db.Column(String(20), nullable=True)
    start = db.Column(String(100), nullable=True)
    end = db.Column(String(100), nullable=True)
    comments = db.Column(String(500), nullable=True)

class MarketingEventVersion(db.Model):
    __tablename__ = 'Marketing_Event_Version'
    __table_args__ = {'schema': 'MKT'}

    event_name = db.Column(String(255), db.ForeignKey('MKT.Marketing_Event.event_name'), nullable=False, primary_key=True)
    reportmethod = db.Column(String(50), nullable=True)
    tablename = db.Column(String(255), nullable=True)
    tags = db.Column(String(255), nullable=True)
    criteriacolumn = db.Column(String(120), nullable=True)
    data_type = db.Column(String(50), nullable=True)
    operator = db.Column(String(20), nullable=True)
    start = db.Column(String(100), nullable=True)
    end = db.Column(String(100), nullable=True)
    comments = db.Column(String(500), nullable=True)
    campaign_id = db.Column(String(50), nullable=True)

class MarketingEventCategory(db.Model):
    __tablename__ = 'Marketing_Event_Category'
    __table_args__ = {'schema': 'MKT'}

    Event_Category = db.Column(String(50), nullable=True)

class MarketingEventReport(db.Model):
    __tablename__ = 'Marketing_Event_Report'
    __table_args__ = {'schema': 'MKT'}

    reportmethod = db.Column(String(50), primary_key=True)
    reportcolumn = db.Column(String(120), nullable=False)
    membercolumn = db.Column(String(120), nullable=False)

class MarketingRun(db.Model):
    __tablename__ = 'marketing_event_run'
    __table_args__ = {'schema': 'MKT'}

    run_id = db.Column(String(36), primary_key=True)
    event_name = db.Column(String(255), db.ForeignKey('MKT.Marketing_Event.event_name'), nullable=False)
    status = db.Column(String(20), nullable=False)  # Running, Succeeded, Failed
    started_at = db.Column(DateTime, nullable=False)
    finished_at = db.Column(DateTime, nullable=True)
    kind = db.Column(String(50), nullable=False)  # invite, reminder, reminder_simple
    artifact_path = db.Column(String(500), nullable=True)  # Path to generated file

class MarketingMetadataCriteriaColumn(db.Model):
    __tablename__ = 'marketing_metadata_criteriacolumns'
    __table_args__ = {'schema': 'MKT'}

    criteriacolumn = db.Column(db.String(120), primary_key=True)
    data_type = db.Column(db.String(50))
    default_operator = db.Column(db.String(20))
    default_value = db.Column(db.String(100))

class MarketingMetadataVersionColumn(db.Model):
    __tablename__ = 'marketing_metadata_versioncolumns'
    __table_args__ = {'schema': 'MKT'}

    criteriacolumn = db.Column(db.String(120), primary_key=True)
    data_type = db.Column(db.String(50))
    default_operator = db.Column(db.String(20))
    default_value = db.Column(db.String(100))

class MarketingMetadataOperator(db.Model):
    __tablename__ = 'marketing_metadata_operators'
    __table_args__ = {'schema': 'MKT'}

    operator = db.Column(db.String(20), primary_key=True)

class MarketingMetadataReportColumn(db.Model):
    __tablename__ = 'marketing_metadata_reportcolumns'
    __table_args__ = {'schema': 'MKT'}

    reportcolumn = db.Column(db.String(120), primary_key=True)
    membercolumn = db.Column(db.String(120))

class MarketingReportTemplate(db.Model):
    __tablename__ = 'marketing_report_template'
    __table_args__ = {'schema': 'MKT'}

    category = db.Column(String(50), nullable=False)
    templatename = db.Column(String(255), primary_key=True)
    sqltext = db.Column(Text, nullable=True) 