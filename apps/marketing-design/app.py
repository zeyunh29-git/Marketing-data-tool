from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file, session, Response
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import DateTime, String, Date, Integer, text
from datetime import datetime
import pyodbc
import uuid
import pandas as pd
import io
import os
from models import db, MarketingEvent, MarketingEventCriteria, MarketingEventVersion, MarketingMetadataCriteriaColumn, MarketingMetadataVersionColumn, MarketingMetadataOperator, MarketingMetadataReportColumn
import json

app = Flask(__name__)
app.secret_key = '253A78KDL03KDNALODPOD198'  # Required for session management

# Production Database Configuration
server = os.getenv("MARKETING_DB_SERVER", "YOUR_PRODUCTION_SERVER")
database = os.getenv("MARKETING_DB_NAME", "YOUR_PRODUCTION_DB")
username = os.getenv("MARKETING_DB_USER", "YOUR_USERNAME")
password = os.getenv("MARKETING_DB_PASSWORD", "YOUR_PASSWORD")

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f'mssql+pyodbc://{username}:{password}@{server}/{database}?driver=ODBC+Driver+18+for+SQL+Server&Encrypt=yes&TrustServerCertificate=no'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy
db.init_app(app)

@app.route('/')
def index():
    events = MarketingEvent.query.all()
    report_columns = MarketingMetadataReportColumn.query.all()
    return render_template('index.html', events=events, report_columns=report_columns)

@app.route('/validate_event_name', methods=['POST'])
def validate_event_name():
    event_name = request.form.get('event_name')
    if not event_name:
        return jsonify({'valid': False, 'message': 'Event name is required'})
    
    existing_event = MarketingEvent.query.filter_by(event_name=event_name).first()
    return jsonify({'valid': existing_event is None})

@app.route('/clone_event/<event_name>')
def clone_event(event_name):
    try:
        # Get the original event
        original_event_obj = MarketingEvent.query.filter_by(event_name=event_name).first()
        if not original_event_obj:
            return jsonify({'success': False, 'message': 'Event not found'})

        # Convert original_event to a dictionary to avoid serialization issues with relationships
        original_event = {
            c.name: getattr(original_event_obj, c.name)
            for c in original_event_obj.__table__.columns
        }
        # No formatting of email_date, event_startdate, or event_enddate here

        # Get the criteria and versions
        criteria_objects = MarketingEventCriteria.query.filter_by(event_name=event_name).all()
        version_objects = MarketingEventVersion.query.filter_by(event_name=event_name).all()

        # Convert criteria to dictionary format for session and template
        criteria_list = []
        for c in criteria_objects:
            criteria_dict = {
                'criteria_id': c.criteria_id,
                'event_name': c.event_name,
                'criteriatype': c.criteriatype,
                'criteriacolumn': c.criteriacolumn,
                'data_type': c.data_type,
                'operator': c.operator,
                'start': c.start,
                'end': c.end,
                'comments': c.comments
            }
            criteria_list.append(criteria_dict)

        print(f"Found {len(version_objects)} versions in database for event {event_name}")  # Debug log
        for version in version_objects:
            print(f"Version from database: {version.__dict__}")  # Debug log

        # Convert versions to dictionary format for session and template
        versions_list = []
        for version in version_objects:
            version_dict = {
                'version_id': version.version_id,
                'event_name': version.event_name,
                'reportmethod': version.reportmethod,
                'tablename': version.tablename,
                'tags': version.tags,
                'criteriacolumn': version.criteriacolumn,
                'data_type': version.data_type,
                'operator': version.operator,
                'start': version.start,
                'end': version.end,
                'comments': version.comments,
                'campaign_id': version.campaign_id
            }
            versions_list.append(version_dict)
            print(f"Converted version to dict: {version_dict}")  # Debug log

        # Store versions in session
        session['marketing_versions'] = versions_list
        session.modified = True
        print(f"Stored {len(versions_list)} versions in session")  # Debug log

        allowed_data_types = ['varchar', 'varchar__in', 'int', 'decimal(18,2)']
        return render_template('clone_event.html', 
                             event=original_event,
                             criteria=criteria_list,
                             versions=versions_list,
                             allowed_data_types=allowed_data_types)
    except Exception as e:
        print(f"Error in clone_event: {str(e)}")  # Debug log
        return jsonify({'success': False, 'message': str(e)})

@app.route('/get_event_details/<event_name>')
def get_event_details(event_name):
    event = MarketingEvent.query.filter_by(event_name=event_name).first()
    if not event:
        return jsonify({'success': False, 'message': 'Event not found'}), 404

    criteria = MarketingEventCriteria.query.filter_by(event_name=event_name).all()
    versions = MarketingEventVersion.query.filter_by(event_name=event_name).all()

    event_data = {
        'event_name': event.event_name,
        'event_category': event.event_category,
        'email_date': event.email_date.strftime('%Y-%m-%d') if event.email_date else '',
        'event_startdate': event.event_startdate.strftime('%Y-%m-%d %H:%M:%S') if event.event_startdate else '',
        'event_enddate': event.event_enddate.strftime('%Y-%m-%d %H:%M:%S') if event.event_enddate else '',
        'owner': event.owner,
        'comments': event.comments,
        'sql_query': event.sql_query,
        'event_status': event.event_status,
        'criteria': [{'criteriatype': c.criteriatype, 'criteriacolumn': c.criteriacolumn, 'data_type': c.data_type, 'operator': c.operator, 'start': c.start, 'end': c.end, 'comments': c.comments} for c in criteria],
        'versions': [{'reportmethod': v.reportmethod, 'tablename': v.tablename, 'tags': v.tags, 'criteriacolumn': v.criteriacolumn, 'data_type': v.data_type, 'operator': v.operator, 'start': v.start, 'end': v.end, 'comments': v.comments, 'campaign_id': v.campaign_id} for v in versions]
    }
    return jsonify({'success': True, 'event': event_data})

@app.route('/save_clone', methods=['POST'])
def save_clone():
    try:
        # Get the new event name
        new_event_name = request.form.get('new_event_name')
        if not new_event_name:
            return jsonify({'success': False, 'message': 'New event name is required'})
        
        print(f"Cloning event to: {new_event_name}")  # Debug log
        
        # Get form data
        event_category = request.form.get('event_type')
        email_date = request.form.get('email_date')
        event_startdate = request.form.get('event_startdate')
        event_enddate = request.form.get('event_enddate')
        owner = request.form.get('owner')
        comments = request.form.get('event_description', '')  # Default to empty string
        
        # Format datetime values with milliseconds
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
        user_id = str("3CD82C94-234D-438D-9B07-F3AAF309FA5E")  # Ensure UUID is cast to string
        
        # Fetch existing event if it exists
        existing_event = MarketingEvent.query.filter_by(event_name=new_event_name).first()

        # If a field is blank, use the existing value
        if existing_event:
            if not event_category:
                event_category = existing_event.event_category
            if not email_date:
                email_date = existing_event.email_date.strftime('%Y-%m-%d') if existing_event.email_date else ''
            if not event_startdate:
                event_startdate = existing_event.event_startdate.strftime('%Y-%m-%dT%H:%M') if existing_event.event_startdate else ''
            if not event_enddate:
                event_enddate = existing_event.event_enddate.strftime('%Y-%m-%dT%H:%M') if existing_event.event_enddate else ''
            if not owner:
                owner = existing_event.owner
            if not comments:
                comments = existing_event.comments

        # Parse and format event fields as displayed in the form
        def parse_date(val):
            if not val:
                return None
            try:
                return datetime.strptime(val, '%Y-%m-%d').date()
            except Exception:
                return None
        def parse_datetime(val):
            if not val:
                return None
            try:
                return datetime.strptime(val, '%Y-%m-%dT%H:%M')
            except Exception:
                return None
        parsed_email_date = parse_date(email_date)
        parsed_event_startdate = parse_datetime(event_startdate)
        parsed_event_enddate = parse_datetime(event_enddate)

        # --- CHANGE DETECTION BEFORE DB UPDATE ---
        event_changed = (
            not existing_event or
            existing_event.event_category != event_category or
            str(existing_event.email_date) != str(parsed_email_date) or
            str(existing_event.event_startdate) != str(parsed_event_startdate) or
            str(existing_event.event_enddate) != str(parsed_event_enddate) or
            existing_event.owner != owner or
            (existing_event.comments or '') != (comments or '')
        )
        # Prepare criteria and versions for change detection
        existing_criteria = list(MarketingEventCriteria.query.filter_by(event_name=new_event_name).all())
        incoming_criteria = [json.loads(c) for c in request.form.getlist('criteria[]')]
        def criteria_equal(a, b):
            return (
                a.get('criteriatype') == b.criteriatype and
                a.get('criteriacolumn') == b.criteriacolumn and
                a.get('data_type') == b.data_type and
                a.get('operator') == b.operator and
                (a.get('start') or '') == (b.start or '') and
                (a.get('end') or '') == (b.end or '') and
                (a.get('comments') or '') == (b.comments or '')
            )
        criteria_changed = (
            len(existing_criteria) != len(incoming_criteria) or
            any(not any(criteria_equal(ic, ec) for ec in existing_criteria) for ic in incoming_criteria)
            or any(not any(criteria_equal(ic, ec) for ic in incoming_criteria) for ec in existing_criteria)
        )
        existing_versions = list(MarketingEventVersion.query.filter_by(event_name=new_event_name).all())
        incoming_versions = [json.loads(v) for v in request.form.getlist('versions[]')]
        def version_equal(a, b):
            return (
                a.get('reportmethod') == b.reportmethod and
                a.get('tablename') == b.tablename and
                (a.get('tags') or '') == (b.tags or '') and
                a.get('criteriacolumn') == b.criteriacolumn and
                a.get('data_type') == b.data_type and
                a.get('operator') == b.operator and
                (a.get('start') or '') == (b.start or '') and
                (a.get('end') or '') == (b.end or '') and
                (a.get('comments') or '') == (b.comments or '') and
                (a.get('campaign_id') or '') == (b.campaign_id or '')
            )
        versions_changed = (
            len(existing_versions) != len(incoming_versions) or
            any(not any(version_equal(iv, ev) for ev in existing_versions) for iv in incoming_versions)
            or any(not any(version_equal(iv, ev) for iv in incoming_versions) for ev in existing_versions)
        )
        if not (event_changed or criteria_changed or versions_changed):
            return jsonify({'success': True, 'event_name': new_event_name, 'message': 'No changes detected, nothing saved.'})
        # --- END CHANGE DETECTION ---

        # If event exists, update it; otherwise, create new
        if existing_event:
            existing_event.event_category = event_category
            existing_event.email_date = parsed_email_date
            existing_event.event_startdate = parsed_event_startdate
            existing_event.event_enddate = parsed_event_enddate
            existing_event.owner = owner
            existing_event.comments = comments or ''
            existing_event.updateddate = current_time
            existing_event.updatedby = str(user_id)
            db.session.add(existing_event)
        else:
            new_event = MarketingEvent(
                event_name=new_event_name,
                event_category=event_category,
                email_date=parsed_email_date,
                event_startdate=parsed_event_startdate,
                event_enddate=parsed_event_enddate,
                owner=owner,
                comments=comments or '',
                createddate=current_time,
                updateddate=current_time,
                createdby=str(user_id),
                updatedby=str(user_id)
            )
            db.session.add(new_event)
        db.session.flush()

        # Remove existing criteria for this event_name if changed
        existing_criteria = list(MarketingEventCriteria.query.filter_by(event_name=new_event_name).all())
        incoming_criteria = [json.loads(c) for c in request.form.getlist('criteria[]')]
        def criteria_equal(a, b):
            return (
                a.get('criteriatype') == b.criteriatype and
                a.get('criteriacolumn') == b.criteriacolumn and
                a.get('data_type') == b.data_type and
                a.get('operator') == b.operator and
                (a.get('start') or '') == (b.start or '') and
                (a.get('end') or '') == (b.end or '') and
                (a.get('comments') or '') == (b.comments or '')
            )
        criteria_changed = (
            len(existing_criteria) != len(incoming_criteria) or
            any(not any(criteria_equal(ic, ec) for ec in existing_criteria) for ic in incoming_criteria)
            or any(not any(criteria_equal(ic, ec) for ic in incoming_criteria) for ec in existing_criteria)
        )
        if criteria_changed:
            MarketingEventCriteria.query.filter_by(event_name=new_event_name).delete()
            for criteria in incoming_criteria:
                new_criteria = MarketingEventCriteria(
                    criteria_id=str(uuid.uuid4()),
                    event_name=new_event_name,
                    criteriatype=criteria.get('criteriatype'),
                    criteriacolumn=criteria.get('criteriacolumn'),
                    data_type=criteria.get('data_type'),
                    operator=criteria.get('operator'),
                    start=criteria.get('start'),
                    end=criteria.get('end'),
                    comments=criteria.get('comments', '')
                )
                db.session.add(new_criteria)

        # Remove existing versions for this event_name if changed
        existing_versions = list(MarketingEventVersion.query.filter_by(event_name=new_event_name).all())
        incoming_versions = [json.loads(v) for v in request.form.getlist('versions[]')]
        def version_equal(a, b):
            return (
                a.get('reportmethod') == b.reportmethod and
                a.get('tablename') == b.tablename and
                (a.get('tags') or '') == (b.tags or '') and
                a.get('criteriacolumn') == b.criteriacolumn and
                a.get('data_type') == b.data_type and
                a.get('operator') == b.operator and
                (a.get('start') or '') == (b.start or '') and
                (a.get('end') or '') == (b.end or '') and
                (a.get('comments') or '') == (b.comments or '') and
                (a.get('campaign_id') or '') == (b.campaign_id or '')
            )
        versions_changed = (
            len(existing_versions) != len(incoming_versions) or
            any(not any(version_equal(iv, ev) for ev in existing_versions) for iv in incoming_versions)
            or any(not any(version_equal(iv, ev) for iv in incoming_versions) for ev in existing_versions)
        )
        if versions_changed:
            MarketingEventVersion.query.filter_by(event_name=new_event_name).delete()
            for version in incoming_versions:
                new_version = MarketingEventVersion(
                    version_id=str(uuid.uuid4()),
                    event_name=new_event_name,
                    reportmethod=version.get('reportmethod'),
                    tablename=version.get('tablename'),
                    tags=version.get('tags'),
                    criteriacolumn=version.get('criteriacolumn'),
                    data_type=version.get('data_type'),
                    operator=version.get('operator'),
                    start=version.get('start'),
                    end=version.get('end'),
                    comments=version.get('comments', ''),
                    campaign_id=version.get('campaign_id', '')
                )
                db.session.add(new_version)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'event_name': new_event_name,
            'message': 'Event cloned successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Clone error: {str(e)}")  # Debug log
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/criteria_columns')
def get_criteria_columns():
    columns = MarketingMetadataCriteriaColumn.query.with_entities(
        MarketingMetadataCriteriaColumn.criteriacolumn
    ).all()
    return jsonify([col[0] for col in columns])

@app.route('/api/version_columns')
def get_version_columns():
    columns = MarketingMetadataVersionColumn.query.with_entities(
        MarketingMetadataVersionColumn.criteriacolumn
    ).all()
    return jsonify([col[0] for col in columns])

@app.route('/api/column_metadata/<column_name>')
def get_column_metadata(column_name):
    # Try to get metadata from criteria columns first
    metadata = MarketingMetadataCriteriaColumn.query.filter_by(
        criteriacolumn=column_name
    ).first()
    
    if not metadata:
        # If not found in criteria columns, try version columns
        metadata = MarketingMetadataVersionColumn.query.filter_by(
            criteriacolumn=column_name
        ).first()
    
    if metadata:
        return jsonify({
            'data_type': metadata.data_type,
            'default_operator': metadata.default_operator,
            'default_value': metadata.default_value
        })
    
    return jsonify({'error': 'Column not found'}), 404

@app.route('/test_db')
def test_db():
    try:
        # Try to query the database
        result = MarketingEvent.query.first()
        return jsonify({
            'success': True,
            'message': 'Database connection successful',
            'test_result': str(result) if result else 'No records found'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Database connection failed: {str(e)}'
        })

@app.route('/export_to_excel/<table_name>')
def export_to_excel(table_name):
    try:
        # Map table names to their corresponding models
        table_models = {
            'Marketing_Event': MarketingEvent,
            'Marketing_Event_Criteria': MarketingEventCriteria,
            'Marketing_Event_Version': MarketingEventVersion,
            'marketing_metadata_criteriacolumns': MarketingMetadataCriteriaColumn,
            'marketing_metadata_versioncolumns': MarketingMetadataVersionColumn,
            'marketing_metadata_operators': MarketingMetadataOperator,
            'marketing_metadata_reportcolumns': MarketingMetadataReportColumn
        }
        
        if table_name not in table_models:
            return jsonify({'success': False, 'message': 'Invalid table name'})
        
        # Query the data
        model = table_models[table_name]
        data = model.query.all()
        
        # Convert to DataFrame
        df = pd.DataFrame([{c.name: getattr(row, c.name) for c in model.__table__.columns} for row in data])
        
        # Create Excel file in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df.to_excel(writer, sheet_name=table_name, index=False)
            
            # Auto-adjust columns' width
            worksheet = writer.sheets[table_name]
            for idx, col in enumerate(df.columns):
                max_length = max(df[col].astype(str).apply(len).max(), len(col)) + 2
                worksheet.set_column(idx, idx, max_length)
        
        output.seek(0)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'{table_name}_{timestamp}.xlsx'
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Export failed: {str(e)}'})

@app.route('/export_event_to_excel/<event_name>')
def export_event_to_excel(event_name):
    try:
        # Get query parameters
        include_criteria = request.args.get('include_criteria', 'true').lower() == 'true'
        include_versions = request.args.get('include_versions', 'true').lower() == 'true'
        
        # Get the event and its related data
        event = MarketingEvent.query.filter_by(event_name=event_name).first()
        if not event:
            return jsonify({'success': False, 'message': 'Event not found'})
        
        # Create Excel file in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            # Export event details
            event_df = pd.DataFrame([{
                'Event Name': event.event_name,
                'Category': event.event_category,
                'Email Date': event.email_date,
                'Start Date': event.event_startdate,
                'End Date': event.event_enddate,
                'Owner': event.owner,
                'Comments': event.comments,
                'Created Date': event.createddate,
                'Created By': event.createdby,
                'Updated Date': event.updateddate,
                'Updated By': event.updatedby,
                'SQL Query': event.sql_query,
                'Status': event.event_status
            }])
            event_df.to_excel(writer, sheet_name='Event Details', index=False)
            
            # Export criteria if requested
            if include_criteria:
                criteria = MarketingEventCriteria.query.filter_by(event_name=event_name).all()
                if criteria:
                    criteria_df = pd.DataFrame([{
                        'Criteria ID': c.criteria_id,
                        'Event Name': c.event_name,
                        'Criteria Type': c.criteriatype,
                        'Criteria Column': c.criteriacolumn,
                        'Data Type': c.data_type,
                        'Operator': ("'=" if c.operator == '=' else c.operator),
                        'Start': c.start,
                        'End': c.end,
                        'Comments': c.comments
                    } for c in criteria])
                    criteria_df.to_excel(writer, sheet_name='Criteria', index=False)
            
            # Export versions if requested
            if include_versions:
                versions = MarketingEventVersion.query.filter_by(event_name=event_name).all()
                if versions:
                    versions_df = pd.DataFrame([{
                        'Version ID': v.version_id,
                        'Event Name': v.event_name,
                        'Report Method': v.reportmethod,
                        'Table Name': v.tablename,
                        'Tags': v.tags,
                        'Criteria Column': v.criteriacolumn,
                        'Data Type': v.data_type,
                        'Operator': ("'=" if v.operator == '=' else v.operator),
                        'Start': v.start,
                        'End': v.end,
                        'Comments': v.comments,
                        'Campaign ID': v.campaign_id
                    } for v in versions])
                    versions_df.to_excel(writer, sheet_name='Versions', index=False)
            
            # Auto-adjust columns' width for all sheets
            workbook = writer.book
            for sheet_name in writer.sheets:
                worksheet = writer.sheets[sheet_name]
                # Get the DataFrame for this sheet
                if sheet_name == 'Event Details':
                    df = event_df
                elif sheet_name == 'Criteria':
                    df = criteria_df
                elif sheet_name == 'Versions':
                    df = versions_df
                
                # Adjust column widths
                for idx, col in enumerate(df.columns):
                    # Get the maximum length of the column
                    max_length = max(
                        df[col].astype(str).apply(len).max(),
                        len(col)
                    ) + 2
                    # Set the column width
                    worksheet.set_column(idx, idx, max_length)
        
        output.seek(0)
        
        # Generate filename with event name and timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'Event_{event_name}_{timestamp}.xlsx'
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        print(f"Export error: {str(e)}")  # Add debug logging
        return jsonify({'success': False, 'message': f'Export failed: {str(e)}'})

@app.route('/delete_criteria/<criteria_id>', methods=['DELETE'])
def delete_criteria(criteria_id):
    try:
        criteria = MarketingEventCriteria.query.get(criteria_id)
        if criteria:
            db.session.delete(criteria)
            db.session.commit()
            return jsonify({'success': True})
        return jsonify({'success': False, 'message': 'Criteria not found'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@app.route('/delete_version/<version_id>', methods=['DELETE'])
def delete_version(version_id):
    try:
        version = MarketingEventVersion.query.get(version_id)
        if version:
            db.session.delete(version)
            db.session.commit()
            return jsonify({'success': True})
        return jsonify({'success': False, 'message': 'Version not found'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/columns')
def get_available_columns():
    try:
        columns = MarketingMetadataVersionColumn.query.with_entities(
            MarketingMetadataVersionColumn.criteriacolumn
        ).all()
        return [col[0] for col in columns]
    except Exception as e:
        print(f"Error getting available columns: {str(e)}")  # Debug log
        return []

@app.route('/api/operators')
def get_operators():
    operators = MarketingMetadataOperator.query.all()
    return jsonify([op.operator for op in operators])

@app.route('/api/reportmethods')
def get_report_methods():
    sql = text("SELECT DISTINCT reportmethod FROM MKT.marketing_event_report")
    result = db.session.execute(sql).fetchall()
    methods = [row[0] for row in result]
    return jsonify(methods)

@app.route('/api/metadata/report_columns')
def get_metadata_report_columns():
    try:
        columns = MarketingMetadataReportColumn.query.all()
        return jsonify([{'reportcolumn': c.reportcolumn, 'membercolumn': c.membercolumn} for c in columns])
    except Exception as e:
        print(f"Error getting metadata report columns: {e}")
        return jsonify([]), 500

@app.route('/api/report_method/exists/<report_method_name>')
def report_method_exists(report_method_name):
    try:
        # Use a simple query to check for the existence of the report method name
        sql = text("SELECT 1 FROM MKT.marketing_event_report WHERE reportmethod = :report_method_name")
        result = db.session.execute(sql, {'report_method_name': report_method_name}).fetchone()
        # Return True if a record was found, otherwise False
        return jsonify({'exists': result is not None})
    except Exception as e:
        print(f"Error checking if report method exists: {e}")
        # Return an error to the client to be handled
        return jsonify({'success': False, 'message': 'Could not verify report name.'}), 500

@app.route('/api/report/<report_method>')
def get_report_details(report_method):
    sql = text("""
        SELECT reportcolumn, membercolumn
        FROM MKT.marketing_event_report
        WHERE reportmethod = :report_method
    """)
    try:
        result = db.session.execute(sql, {'report_method': report_method})
        columns = [key for key in result.keys()]
        data = [dict(zip(columns, row)) for row in result.fetchall()]
        return jsonify({'success': True, 'columns': columns, 'data': data})
    except Exception as e:
        # Handle cases where the table might not exist or other DB errors
        print(f"Error fetching from marketing_event_report: {e}")
        return jsonify({'success': False, 'message': 'Could not retrieve report data.'}), 500

@app.route('/api/report_method', methods=['POST'])
def save_report_method():
    data = request.get_json()
    reportmethod = data.get('reportmethod')
    columns = data.get('columns') # Expects a list of strings for the 'reportcolumn' values

    if not reportmethod or columns is None:
        return jsonify({'success': False, 'message': 'Missing reportmethod or columns.'}), 400

    try:
        # Using a transaction to ensure atomicity
        with db.session.begin():
            # Delete all existing columns for this report method to ensure a clean slate
            delete_sql = text("DELETE FROM MKT.marketing_event_report WHERE reportmethod = :reportmethod")
            db.session.execute(delete_sql, {'reportmethod': reportmethod})

            # 2. Insert all the new columns
            if columns:
                insert_sql = text("""
                    INSERT INTO MKT.marketing_event_report (reportmethod, reportcolumn, membercolumn) 
                    VALUES (:reportmethod, :reportcolumn, :membercolumn)
                """)
                for column_data in columns:
                    db.session.execute(insert_sql, {
                        'reportmethod': reportmethod, 
                        'reportcolumn': column_data.get('reportcolumn'),
                        'membercolumn': column_data.get('membercolumn')
                    })
        
        return jsonify({'success': True})
    
    except Exception as e:
        # The transaction is rolled back automatically if an exception occurs.
        print(f"Error saving report method: {e}")
        return jsonify({'success': False, 'message': f"An error occurred: {e}"}), 500

@app.route('/add_report_column', methods=['POST'])
def add_report_column():
    data = request.get_json()
    reportcolumn = data.get('reportcolumn')
    membercolumn = data.get('membercolumn')

    if not reportcolumn or not membercolumn:
        return jsonify({'success': False, 'message': 'Both report column and member column are required.'})

    existing_column = MarketingMetadataReportColumn.query.filter_by(reportcolumn=reportcolumn).first()
    if existing_column:
        return jsonify({'success': False, 'message': 'Report column already exists.'})

    new_column = MarketingMetadataReportColumn(
        reportcolumn=reportcolumn,
        membercolumn=membercolumn
    )
    db.session.add(new_column)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Report column added successfully.'})

@app.route('/update_report_column', methods=['POST'])
def update_report_column():
    data = request.get_json()
    original_reportcolumn = data.get('original_reportcolumn')
    reportcolumn = data.get('reportcolumn')
    membercolumn = data.get('membercolumn')

    if not original_reportcolumn or not reportcolumn or not membercolumn:
        return jsonify({'success': False, 'message': 'Missing data for update.'})

    column_to_update = MarketingMetadataReportColumn.query.filter_by(reportcolumn=original_reportcolumn).first()

    if not column_to_update:
        return jsonify({'success': False, 'message': 'Report column not found.'})

    # If the primary key is being changed, we need to check if the new one already exists
    if original_reportcolumn != reportcolumn:
        existing_column = MarketingMetadataReportColumn.query.filter_by(reportcolumn=reportcolumn).first()
        if existing_column:
            return jsonify({'success': False, 'message': 'New report column name already exists.'})

    column_to_update.reportcolumn = reportcolumn
    column_to_update.membercolumn = membercolumn
    db.session.commit()
    return jsonify({'success': True, 'message': 'Report column updated successfully.'})

@app.route('/delete_report_column/<string:reportcolumn>', methods=['DELETE'])
def delete_report_column(reportcolumn):
    column_to_delete = MarketingMetadataReportColumn.query.filter_by(reportcolumn=reportcolumn).first()
    if column_to_delete:
        db.session.delete(column_to_delete)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Report column deleted.'})
    return jsonify({'success': False, 'message': 'Report column not found.'})

@app.route('/api/allowed_data_types')
def get_allowed_data_types():
    return jsonify(['varchar', 'varchar__in', 'int', 'decimal(18,2)'])

@app.route('/edit_criteria/<criteria_id>')
def edit_criteria(criteria_id):
    criteria = None
    if criteria_id != 'new':
        criteria = MarketingEventCriteria.query.get_or_404(criteria_id)
    else:
        criteria = MarketingEventCriteria()
        criteria.event_name = request.args.get('event_name', '')
    
    criteria_columns = MarketingMetadataCriteriaColumn.query.with_entities(
        MarketingMetadataCriteriaColumn.criteriacolumn
    ).all()
    operators = MarketingMetadataOperator.query.with_entities(
        MarketingMetadataOperator.operator
    ).all()
    allowed_data_types = ['varchar', 'varchar_in', 'int', 'decimal(18,2)']
    return render_template('editcriteria.html', 
                         criteria=criteria,
                         criteria_columns=[col[0] for col in criteria_columns],
                         operators=[op[0] for op in operators],
                         allowed_data_types=allowed_data_types)

@app.route('/edit_version')
def edit_version():
    try:
        version_id = request.args.get('version_id')
        event_name = request.args.get('event_name')
        print(f"Editing version: {version_id} for event: {event_name}")  # Debug log
        
        # Get versions from session
        versions = session.get('marketing_versions', [])
        print(f"Found {len(versions)} versions in session")  # Debug log
        print(f"All versions in session: {versions}")  # Debug log for all versions
        
        # Find existing version or create new one
        version = None
        if version_id:
            print(f"Looking for version with ID: {version_id}")  # Debug log
            for v in versions:
                print(f"Checking version: {v}")  # Debug log for each version
                if v.get('version_id') == version_id:
                    version = v
                    print(f"Found matching version: {version}")  # Debug log
                    break
            print(f"Found existing version: {version}")  # Debug log
        
        if not version:
            print("Creating new version object")  # Debug log
            version = {
                'version_id': str(uuid.uuid4()),
                'event_name': event_name,
                'reportmethod': '',
                'tablename': '',
                'tags': '',
                'criteriacolumn': '',
                'data_type': '',
                'operator': '',
                'start': '',
                'end': '',
                'comments': '',
                'campaign_id': ''
            }
        
        # Get available columns and operators
        available_columns = get_available_columns()
        if isinstance(available_columns, Response):
            available_columns = available_columns.get_json()
        
        operators = get_operators()
        if isinstance(operators, Response):
            operators = operators.get_json()
        
        allowed_data_types = ['varchar', 'varchar_in', 'int', 'decimal(18,2)']
        
        print(f"Available columns: {available_columns}")  # Debug log
        print(f"Operators: {operators}")  # Debug log
        
        # Get distinct report methods
        try:
            report_methods_sql = text("SELECT DISTINCT reportmethod FROM MKT.marketing_event_report ORDER BY reportmethod")
            report_methods_result = db.session.execute(report_methods_sql)
            report_methods = [row[0] for row in report_methods_result]
        except Exception as e:
            print(f"Error fetching report methods: {e}")
            report_methods = []

        return render_template('editversion.html', 
                             version=version,
                             available_columns=available_columns,
                             operators=operators,
                             allowed_data_types=allowed_data_types,
                             report_methods=report_methods)
                             
    except Exception as e:
        print(f"Error in edit_version: {str(e)}")  # Debug log
        return str(e), 500

@app.route('/update_criteria', methods=['POST'])
def update_criteria():
    try:
        data = request.get_json()
        print("Received criteria data:", data)  # Debug log
        
        # Initialize marketing_criteria array if it doesn't exist
        if 'marketing_criteria' not in session:
            session['marketing_criteria'] = []
        
        criteria_id = data.get('criteria_id')
        print("Criteria ID:", criteria_id)  # Debug log
        
        # Find existing criteria if criteria_id exists and is not empty
        existing_criteria = None
        if criteria_id and criteria_id != 'new':
            for criteria in session['marketing_criteria']:
                if criteria['criteria_id'] == criteria_id:
                    existing_criteria = criteria
                    break
        
        if existing_criteria:
            print("Updating existing criteria:", existing_criteria)  # Debug log
            # Update existing criteria
            existing_criteria.update({
                'event_name': data['event_name'],
                'criteriatype': data['criteriatype'],
                'criteriacolumn': data['criteriacolumn'],
                'data_type': data['data_type'],
                'operator': data['operator'],
                'start': data['start'],
                'end': data['end'],
                'comments': data['comments']
            })
            session.modified = True
            print("Updated criteria:", existing_criteria)  # Debug log
            return jsonify({
                'success': True,
                'message': 'Criteria updated successfully',
                'criteria': existing_criteria
            })
        else:
            print("Creating new criteria")  # Debug log
            # Create new criteria
            new_criteria = {
                'criteria_id': str(uuid.uuid4()),
                'event_name': data['event_name'],
                'criteriatype': data['criteriatype'],
                'criteriacolumn': data['criteriacolumn'],
                'data_type': data['data_type'],
                'operator': data['operator'],
                'start': data['start'],
                'end': data['end'],
                'comments': data['comments']
            }
            session['marketing_criteria'].append(new_criteria)
            session.modified = True
            print("Created new criteria:", new_criteria)  # Debug log
            return jsonify({
                'success': True,
                'message': 'New criteria created successfully',
                'criteria': new_criteria
            })
            
    except Exception as e:
        print("Error in update_criteria:", str(e))  # Debug log
        return jsonify({
            'success': False,
            'message': f'Error updating criteria: {str(e)}'
        }), 500

@app.route('/update_version', methods=['POST'])
def update_version():
    try:
        data = request.get_json()
        version_id = data.get('version_id')

        if not version_id:
            return jsonify({'success': False, 'message': 'Version ID is missing.'}), 400

        if 'marketing_versions' not in session:
            return jsonify({'success': False, 'message': 'No versions found in session.'}), 404

        existing_version = None
        existing_index = -1
        for i, version in enumerate(session['marketing_versions']):
            if version.get('version_id') == version_id:
                existing_version = version
                existing_index = i
                break
        
        if not existing_version:
            return jsonify({'success': False, 'message': f'Version with ID {version_id} not found in session.'}), 404
        
        updated_version = {
            'version_id': version_id,
            'event_name': data['event_name'],
            'reportmethod': data['reportmethod'],
            'tablename': data['tablename'],
            'tags': data['tags'],
            'criteriacolumn': data['criteriacolumn'],
            'data_type': data['data_type'],
            'operator': data['operator'],
            'start': data['start'],
            'end': data['end'],
            'comments': data['comments'],
            'campaign_id': data.get('campaign_id', '')
        }
        session['marketing_versions'][existing_index] = updated_version
        session.modified = True
        
        return jsonify({
            'success': True,
            'message': 'Version updated successfully',
            'version': updated_version
        })
            
    except Exception as e:
        print(f"Error in update_version: {str(e)}")
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True) 