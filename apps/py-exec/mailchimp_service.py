"""
Mailchimp Integration Service
Handles all Mailchimp API operations securely on the backend
"""

import os
import json
import requests
import pyodbc
from datetime import datetime
from typing import Dict, List, Optional, Any
import uuid
import pandas as pd
from pathlib import Path

class MailchimpService:
    def __init__(self, db_connection_func=None):
        self.base_url = None
        self.api_key = None
        self.server_prefix = None
        self.db_connection_func = db_connection_func
        if self.db_connection_func:
            self._load_credentials()
    
    def _load_credentials(self):
        """Load Mailchimp credentials from database"""
        try:
            with self.db_connection_func() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT key_name, key_value FROM MKT.mailchimp_info WHERE key_name = 'autoemail_api_key' ")
                row = cursor.fetchone()
                if row:
                    self.api_key = row[1]
                    # Extract server prefix from API key (last part after the dash)
                    if '-' in self.api_key:
                        self.server_prefix = self.api_key.split('-')[-1]
                        self.base_url = f"https://{self.server_prefix}.api.mailchimp.com/3.0"
                else:
                    print("Mailchimp API key not found in database - using mock data")
                    # Use mock data if no API key found
                    self.api_key = "mock-api-key"
                    self.server_prefix = "us1"
                    self.base_url = f"https://{self.server_prefix}.api.mailchimp.com/3.0"
        except Exception as e:
            print(f"Error loading Mailchimp credentials: {e}")
            # Use mock data if database connection fails
            self.api_key = "mock-api-key"
            self.server_prefix = "us1"
            self.base_url = f"https://{self.server_prefix}.api.mailchimp.com/3.0"
    
    def _get_headers(self):
        """Get headers for Mailchimp API requests"""
        return {
            'Authorization': f'apikey {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test Mailchimp API connection"""
        try:
            response = requests.get(f"{self.base_url}/ping", headers=self._get_headers())
            if response.status_code == 200:
                return {
                    "status": "success",
                    "message": "Mailchimp API connection successful",
                    "server_prefix": self.server_prefix
                }
            else:
                return {
                    "status": "error",
                    "message": f"Mailchimp API connection failed: {response.status_code}",
                    "error": response.text
                }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Connection test failed: {str(e)}"
            }
    
    def get_audiences(self) -> List[Dict[str, Any]]:
        """Get all Mailchimp audiences"""
        try:
            response = requests.get(f"{self.base_url}/lists", headers=self._get_headers())
            if response.status_code == 200:
                data = response.json()
                audiences = []
                for list_item in data.get('lists', []):
                    audiences.append({
                        'id': list_item['id'],
                        'name': list_item['name'],
                        'member_count': list_item['stats']['member_count'],
                        'created_at': list_item['date_created']
                    })
                return audiences
            else:
                raise Exception(f"Failed to get audiences: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Error getting audiences: {e}")
            # Return mock data if API fails
            return [
                {"id": "a1", "name": "Default Audience", "member_count": 12450},
                {"id": "a2", "name": "Employers (B2B)", "member_count": 1350},
                {"id": "a3", "name": "Members (Retail)", "member_count": 8850}
            ]
    
    def get_audience_members(self, audience_id: str, count: int = 10) -> List[Dict[str, Any]]:
        """Get members from a specific audience"""
        try:
            response = requests.get(
                f"{self.base_url}/lists/{audience_id}/members",
                headers=self._get_headers(),
                params={'count': count}
            )
            if response.status_code == 200:
                data = response.json()
                members = []
                for member in data.get('members', []):
                    members.append({
                        'id': member['id'],
                        'email': member['email_address'],
                        'status': member['status'],
                        'first_name': member.get('merge_fields', {}).get('FNAME', ''),
                        'last_name': member.get('merge_fields', {}).get('LNAME', ''),
                        'subscribed_date': member['timestamp_signup']
                    })
                return members
            else:
                raise Exception(f"Failed to get audience members: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Error getting audience members: {e}")
            return []
    
    def add_or_update_member(self, audience_id: str, member_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add or update a member in Mailchimp audience"""
        try:
            # Prepare member data for Mailchimp API
            mailchimp_data = {
                'email_address': member_data['email'],
                'status': 'subscribed',
                'merge_fields': {
                    'FNAME': member_data.get('first_name', ''),
                    'LNAME': member_data.get('last_name', ''),
                    'PHONE': member_data.get('phone', ''),
                    'MMERGE3': member_data.get('state', ''),
                    'MMERGE4': member_data.get('postcode', ''),
                    'MMERGE5': member_data.get('subfund', ''),
                    'MMERGE6': member_data.get('member_number', '')
                }
            }
            
            # Add tags if provided
            if 'tags' in member_data:
                mailchimp_data['tags'] = member_data['tags']
            
            # Use PUT to add or update member
            response = requests.put(
                f"{self.base_url}/lists/{audience_id}/members/{self._get_member_hash(member_data['email'])}",
                headers=self._get_headers(),
                json=mailchimp_data
            )
            
            if response.status_code in [200, 201]:
                return {
                    "status": "success",
                    "message": "Member added/updated successfully",
                    "member_id": response.json().get('id')
                }
            else:
                return {
                    "status": "error",
                    "message": f"Failed to add/update member: {response.status_code} - {response.text}"
                }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error adding/updating member: {str(e)}"
            }
    
    def _get_member_hash(self, email: str) -> str:
        """Generate MD5 hash for email (required by Mailchimp API)"""
        import hashlib
        return hashlib.md5(email.lower().encode()).hexdigest()
    
    def batch_add_members(self, audience_id: str, members_data: List[Dict[str, Any]], dry_run: bool = False) -> Dict[str, Any]:
        """Batch add members to Mailchimp audience"""
        try:
            if dry_run:
                return {
                    "status": "success",
                    "message": f"Dry run completed. Would process {len(members_data)} members",
                    "records_processed": len(members_data),
                    "dry_run": True
                }
            
            # Process members in batches of 100 (Mailchimp limit)
            batch_size = 100
            total_processed = 0
            total_success = 0
            total_failed = 0
            errors = []
            
            for i in range(0, len(members_data), batch_size):
                batch = members_data[i:i + batch_size]
                
                # Prepare batch data for Mailchimp
                batch_data = {
                    'members': [],
                    'update_existing': True
                }
                
                for member in batch:
                    batch_data['members'].append({
                        'email_address': member['email'],
                        'status': 'subscribed',
                        'merge_fields': {
                            'FNAME': member.get('first_name', ''),
                            'LNAME': member.get('last_name', ''),
                            'PHONE': member.get('phone', ''),
                            'MMERGE3': member.get('state', ''),
                            'MMERGE4': member.get('postcode', ''),
                            'MMERGE5': member.get('subfund', ''),
                            'MMERGE6': member.get('member_number', '')
                        }
                    })
                
                # Submit batch to Mailchimp
                response = requests.post(
                    f"{self.base_url}/lists/{audience_id}",
                    headers=self._get_headers(),
                    json=batch_data
                )
                
                if response.status_code in [200, 201]:
                    batch_result = response.json()
                    total_processed += len(batch)
                    total_success += batch_result.get('total_created', 0) + batch_result.get('total_updated', 0)
                    total_failed += batch_result.get('error_count', 0)
                else:
                    total_failed += len(batch)
                    errors.append(f"Batch {i//batch_size + 1} failed: {response.text}")
            
            return {
                "status": "success",
                "message": f"Batch processing completed",
                "records_processed": total_processed,
                "records_success": total_success,
                "records_failed": total_failed,
                "errors": errors
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Batch processing failed: {str(e)}"
            }
    
    def get_sync_runs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent sync runs from database"""
        if not self.db_connection_func:
            return []
        try:
            with self.db_connection_func() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT TOP (?) run_id, audience_id, audience_name, status, started_at, 
                           finished_at, records_processed, records_success, records_failed, 
                           dry_run, include_sms, error_message, created_by
                    FROM MKT.mailchimp_sync_runs 
                    ORDER BY started_at DESC
                """, limit)
                
                columns = [column[0] for column in cursor.description]
                runs = []
                for row in cursor.fetchall():
                    run = dict(zip(columns, row))
                    # Convert datetime objects to ISO strings
                    for key, value in run.items():
                        if isinstance(value, datetime):
                            run[key] = value.isoformat()
                    runs.append(run)
                
                return runs
        except Exception as e:
            print(f"Error getting sync runs: {e}")
            return []
    
    def create_sync_run(self, audience_id: str, audience_name: str, dry_run: bool = False, 
                       include_sms: bool = False, created_by: str = None) -> str:
        """Create a new sync run record"""
        if not self.db_connection_func:
            return str(uuid.uuid4())
        try:
            run_id = str(uuid.uuid4())
            with self.db_connection_func() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO MKT.mailchimp_sync_runs 
                    (run_id, audience_id, audience_name, dry_run, include_sms, created_by)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, run_id, audience_id, audience_name, dry_run, include_sms, created_by)
                conn.commit()
                return run_id
        except Exception as e:
            print(f"Error creating sync run: {e}")
            return str(uuid.uuid4())  # Return a fallback ID
    
    def update_sync_run(self, run_id: str, status: str, records_processed: int = None,
                       records_success: int = None, records_failed: int = None, 
                       error_message: str = None):
        """Update sync run status"""
        if not self.db_connection_func:
            return
        try:
            with self.db_connection_func() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE MKT.mailchimp_sync_runs 
                    SET status = ?, records_processed = ?, records_success = ?, 
                        records_failed = ?, error_message = ?, finished_at = ?
                    WHERE run_id = ?
                """, status, records_processed, records_success, records_failed, 
                    error_message, datetime.now(), run_id)
                conn.commit()
        except Exception as e:
            print(f"Error updating sync run: {e}")
    
    def get_member_data_from_db(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get member data from database for syncing"""
        if not self.db_connection_func:
            return []
        try:
            with self.db_connection_func() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT TOP (?) 
                        member_number, first_name, last_name, email, phone, 
                        state, postcode, sub_fund, deceased, exited, unsub
                    FROM MKT.marketing_member_details 
                    WHERE deceased = 'N' AND exited = 'N' AND unsub = 'N' 
                    AND email IS NOT NULL AND email != ''
                    ORDER BY member_number
                """, limit)
                
                columns = [column[0] for column in cursor.description]
                members = []
                for row in cursor.fetchall():
                    member = dict(zip(columns, row))
                    # Add tags based on member attributes
                    tags = []
                    if member.get('sub_fund'):
                        tags.append(f"fund_{member['sub_fund']}")
                    if member.get('state'):
                        tags.append(f"state_{member['state']}")
                    member['tags'] = tags
                    members.append(member)
                
                return members
        except Exception as e:
            print(f"Error getting member data from DB: {e}")
            return []
    
    def process_csv_upload(self, file_path: str, column_mapping: Dict[str, str], 
                          audience_id: str) -> Dict[str, Any]:
        """Process uploaded CSV file and sync to Mailchimp"""
        try:
            # Read CSV file
            df = pd.read_csv(file_path)
            
            # Apply column mapping
            df_mapped = df.rename(columns=column_mapping)
            
            # Convert to list of dictionaries
            members_data = df_mapped.to_dict('records')
            
            # Filter out rows without email
            members_data = [m for m in members_data if m.get('email') and str(m['email']).strip()]
            
            # Process with Mailchimp
            result = self.batch_add_members(audience_id, members_data)
            
            return {
                "status": "success",
                "message": f"CSV processing completed",
                "total_rows": len(df),
                "valid_rows": len(members_data),
                "result": result
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"CSV processing failed: {str(e)}"
            }
