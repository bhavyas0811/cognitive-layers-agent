"""
Gmail Service for sending calendar invitations
Simplified wrapper around Gmail API for cognitive meeting scheduler
"""

import os
import logging
import base64
from typing import Dict, Any, Optional
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import List, Tuple

logger = logging.getLogger(__name__)


class GmailCalendarService:
    """Simplified Gmail service for sending calendar invitations"""
    
    def __init__(
        self,
        creds_file_path: str = "credentials.json",
        token_path: str = "token.json",
        scopes: list = None
    ):
        """
        Initialize Gmail service.
        
        Args:
            creds_file_path: Path to OAuth credentials file
            token_path: Path to store/retrieve tokens
            scopes: List of Gmail API scopes
        """
        if scopes is None:
            scopes = [
                'https://www.googleapis.com/auth/gmail.send',
                'https://www.googleapis.com/auth/gmail.readonly',
                'https://www.googleapis.com/auth/contacts.readonly'
            ]
        
        self.creds_file_path = creds_file_path
        self.token_path = token_path
        self.scopes = scopes
        
        # Check if credentials exist
        if not os.path.exists(self.creds_file_path):
            logger.warning(f"Credentials file not found: {self.creds_file_path}")
            self.service = None
            self.user_email = None
            return
        
        try:
            self.token = self._get_token()
            self.service = self._get_service()
            self.contacts_service = self._get_contacts_service()
            self.user_email = self._get_user_email()
            logger.info(f"Gmail service initialized for: {self.user_email}")
        except Exception as e:
            logger.error(f"Failed to initialize Gmail service: {e}")
            self.service = None
            self.contacts_service = None
            self.user_email = None
    
    def is_available(self) -> bool:
        """Check if Gmail service is available and authenticated"""
        return self.service is not None
    
    def _get_token(self) -> Credentials:
        """Get or refresh Google API token"""
        token = None
        
        if os.path.exists(self.token_path):
            logger.info('Loading token from file')
            token = Credentials.from_authorized_user_file(
                self.token_path, self.scopes
            )
        
        if not token or not token.valid:
            if token and token.expired and token.refresh_token:
                logger.info('Refreshing token')
                token.refresh(Request())
            else:
                logger.info('Fetching new token')
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.creds_file_path, self.scopes
                )
                token = flow.run_local_server(port=0)
            
            with open(self.token_path, 'w') as token_file:
                token_file.write(token.to_json())
                logger.info(f'Token saved to {self.token_path}')
        
        return token
    
    def _get_service(self) -> Any:
        """Initialize Gmail API service"""
        try:
            service = build('gmail', 'v1', credentials=self.token)
            return service
        except HttpError as error:
            logger.error(f'Error building Gmail service: {error}')
            raise
    
    def _get_contacts_service(self) -> Any:
        """Initialize Google Contacts API service"""
        try:
            service = build('people', 'v1', credentials=self.token)
            return service
        except HttpError as error:
            logger.error(f'Error building Contacts service: {error}')
            raise
    
    def _get_user_email(self) -> str:
        """Get authenticated user's email address"""
        try:
            profile = self.service.users().getProfile(userId='me').execute()
            return profile.get('emailAddress', '')
        except HttpError as error:
            logger.error(f'Error getting user email: {error}')
            return ''
    
    def send_calendar_invite_bulk(
        self,
        recipient_emails: List[str],
        participant_names: List[str],
        meeting_title: str,
        ics_file_path: str,
        meeting_time: str,
        meeting_location: str,
        meeting_body: str = "",
        organizer_name: str = "Meeting Organizer"
    ) -> Dict[str, Any]:
        """
        Send calendar invitation to multiple participants in one email with .ics attachment.
        
        Args:
            recipient_emails: List of recipient email addresses
            participant_names: List of participant names
            meeting_title: Meeting subject/title
            ics_file_path: Path to .ics calendar file
            meeting_time: Human-readable meeting time
            meeting_location: Meeting location
            meeting_body: Additional meeting description
            organizer_name: Name of meeting organizer
            
        Returns:
            Dict with status, message_id, and error (if any)
        """
        if not self.is_available():
            return {
                "status": "error",
                "error": "Gmail service not available. Check credentials.",
                "message_id": None
            }
        
        try:
            # Create multipart message
            msg = MIMEMultipart()
            msg['From'] = self.user_email
            msg['To'] = ', '.join(recipient_emails)  # All participants in TO field
            msg['Subject'] = f"Meeting Invitation: {meeting_title}"
            
            # Create participant list for email body
            participant_list = ', '.join(participant_names)
            
            # Create email body
            email_text = f"""
You're all invited to a meeting!

Meeting: {meeting_title}
When: {meeting_time}
Location: {meeting_location}
Participants: {participant_list}

{meeting_body}

Please find the calendar invitation attached. Open the .ics file to add this meeting to your calendar and send your RSVP.

Best regards,
{organizer_name}

---
This meeting was scheduled using the Cognitive Layers Meeting Scheduler
"""
            
            # Attach email body
            msg.attach(MIMEText(email_text, 'plain'))
            
            # Attach .ics file if provided
            if ics_file_path and os.path.exists(ics_file_path):
                with open(ics_file_path, 'rb') as attachment:
                    part = MIMEBase('text', 'calendar')
                    part.set_payload(attachment.read())
                    encoders.encode_base64(part)
                    filename = os.path.basename(ics_file_path)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename={filename}'
                    )
                    msg.attach(part)
                    logger.info(f"Attached .ics file: {filename}")
            else:
                logger.warning(f".ics file not found: {ics_file_path}")
                return {
                    "status": "error",
                    "error": f".ics file not found: {ics_file_path}",
                    "message_id": None
                }
            
            # Send email
            raw_message = base64.urlsafe_b64encode(msg.as_bytes()).decode()
            send_result = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            return {
                "status": "success",
                "message_id": send_result['id'],
                "error": None
            }
            
        except Exception as e:
            logger.error(f"Failed to send bulk calendar invite: {e}")
            return {
                "status": "error",
                "error": str(e),
                "message_id": None
            }

    def send_calendar_invite(
        self,
        recipient_email: str,
        meeting_title: str,
        ics_file_path: str,
        meeting_time: str,
        meeting_location: str,
        meeting_body: str = "",
        organizer_name: str = "Meeting Organizer"
    ) -> Dict[str, Any]:
        """
        Send calendar invitation via email with .ics attachment.
        
        Args:
            recipient_email: Recipient's email address
            meeting_title: Meeting subject/title
            ics_file_path: Path to .ics calendar file
            meeting_time: Human-readable meeting time
            meeting_location: Meeting location
            meeting_body: Additional meeting description
            organizer_name: Name of meeting organizer
            
        Returns:
            Dict with status, message_id, and error (if any)
        """
        if not self.is_available():
            return {
                "status": "error",
                "error": "Gmail service not available. Check credentials.",
                "message_id": None
            }
        
        try:
            # Create multipart message
            msg = MIMEMultipart()
            msg['From'] = self.user_email
            msg['To'] = recipient_email
            msg['Subject'] = f"Meeting Invitation: {meeting_title}"
            
            # Create email body
            email_text = f"""
You're invited to a meeting!

Meeting: {meeting_title}
When: {meeting_time}
Location: {meeting_location}

{meeting_body}

Please find the calendar invitation attached. Open the .ics file to add this meeting to your calendar and send your RSVP.

Organizer: {organizer_name} ({self.user_email})

---
This invitation was sent by the Cognitive Meeting Scheduler.
"""
            
            # Attach body
            msg.attach(MIMEText(email_text, 'plain'))
            
            # Attach .ics file
            if os.path.exists(ics_file_path):
                with open(ics_file_path, 'rb') as attachment:
                    part = MIMEBase('text', 'calendar')
                    part.set_payload(attachment.read())
                
                encoders.encode_base64(part)
                filename = os.path.basename(ics_file_path)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename={filename}'
                )
                msg.attach(part)
                logger.info(f"Attached .ics file: {filename}")
            else:
                logger.warning(f".ics file not found: {ics_file_path}")
                return {
                    "status": "error",
                    "error": f".ics file not found: {ics_file_path}",
                    "message_id": None
                }
            
            # Encode and send
            encoded_message = base64.urlsafe_b64encode(msg.as_bytes()).decode()
            create_message = {'raw': encoded_message}
            
            send_message = self.service.users().messages().send(
                userId="me",
                body=create_message
            ).execute()
            
            message_id = send_message['id']
            logger.info(f"Calendar invite sent to {recipient_email}: {message_id}")
            
            return {
                "status": "success",
                "message_id": message_id,
                "recipient": recipient_email,
                "error": None
            }
            
        except Exception as error:
            logger.error(f"Error sending calendar invite: {error}")
            return {
                "status": "error",
                "error": str(error),
                "message_id": None
            }
    
    def search_contacts(self, participant_names: List[str]) -> Dict[str, List[Dict[str, str]]]:
        """
        Search Gmail contacts for participant names and return matching email addresses.
        
        Args:
            participant_names: List of participant names to search for
            
        Returns:
            Dict mapping participant names to list of possible matches with name and email
        """
        if not self.is_available() or not self.contacts_service:
            logger.warning("Contacts service not available")
            return {}
        
        try:
            # Get all contacts
            logger.info("Fetching contacts from Gmail address book...")
            results = self.contacts_service.people().connections().list(
                resourceName='people/me',
                personFields='names,emailAddresses',
                pageSize=1000
            ).execute()
            
            connections = results.get('connections', [])
            logger.info(f"Retrieved {len(connections)} contacts")
            
            # Build searchable contact list
            contacts_db = []
            for person in connections:
                names = person.get('names', [])
                emails = person.get('emailAddresses', [])
                
                if names and emails:
                    for name_info in names:
                        display_name = name_info.get('displayName', '')
                        given_name = name_info.get('givenName', '')
                        family_name = name_info.get('familyName', '')
                        
                        for email_info in emails:
                            email = email_info.get('value', '')
                            if email:
                                contacts_db.append({
                                    'display_name': display_name,
                                    'given_name': given_name,
                                    'family_name': family_name,
                                    'email': email,
                                    'full_name': f"{given_name} {family_name}".strip()
                                })
            
            # Match participants to contacts
            matches = {}
            for participant_name in participant_names:
                # Clean participant name (remove location info)
                clean_name = participant_name.split('(')[0].strip()
                participant_matches = []
                
                # Search for matches with more flexible criteria
                clean_name_words = set(clean_name.lower().split())
                
                for contact in contacts_db:
                    # Check various name combinations
                    search_names = [
                        contact['display_name'].lower(),
                        contact['given_name'].lower(),
                        contact['family_name'].lower(),
                        contact['full_name'].lower(),
                        f"{contact['given_name']} {contact['family_name']}".lower()
                    ]
                    
                    # More flexible matching: partial matches, word-by-word, and fuzzy matching
                    match_found = False
                    confidence = 0.0
                    
                    for search_name in search_names:
                        if not search_name:
                            continue
                            
                        # Exact match (highest confidence)
                        if clean_name.lower() == search_name:
                            match_found = True
                            confidence = max(confidence, 1.0)
                        # Contains match
                        elif clean_name.lower() in search_name or search_name in clean_name.lower():
                            match_found = True
                            confidence = max(confidence, 0.8)
                        # Word-by-word matching
                        else:
                            search_words = set(search_name.split())
                            if clean_name_words.intersection(search_words):
                                overlap_ratio = len(clean_name_words.intersection(search_words)) / len(clean_name_words)
                                if overlap_ratio >= 0.5:  # At least 50% word overlap
                                    match_found = True
                                    confidence = max(confidence, overlap_ratio * 0.7)
                    
                    if match_found:
                        participant_matches.append({
                            'name': contact['display_name'] or contact['full_name'],
                            'email': contact['email'],
                            'match_confidence': confidence
                        })
                
                # Sort by confidence and remove duplicates
                participant_matches = sorted(participant_matches, key=lambda x: x['match_confidence'], reverse=True)
                unique_matches = []
                seen_emails = set()
                for match in participant_matches:
                    if match['email'] not in seen_emails:
                        unique_matches.append(match)
                        seen_emails.add(match['email'])
                
                matches[participant_name] = unique_matches[:5]  # Top 5 matches for better suggestions
            
            logger.info(f"Contact matching completed for {len(participant_names)} participants")
            return matches
            
        except Exception as error:
            logger.error(f"Error searching contacts: {error}")
            return {}
    
    def _calculate_match_confidence(self, participant_name: str, contact: Dict[str, str]) -> float:
        """Calculate confidence score for name matching"""
        participant_lower = participant_name.lower().strip()
        
        # Exact match scores
        if participant_lower == contact['display_name'].lower():
            return 1.0
        if participant_lower == contact['full_name'].lower():
            return 0.95
        if participant_lower == contact['given_name'].lower():
            return 0.9
        
        # Partial match scores
        words_participant = set(participant_lower.split())
        words_display = set(contact['display_name'].lower().split())
        words_full = set(contact['full_name'].lower().split())
        
        # Calculate overlap
        display_overlap = len(words_participant.intersection(words_display)) / max(len(words_participant), 1)
        full_overlap = len(words_participant.intersection(words_full)) / max(len(words_participant), 1)
        
        return max(display_overlap * 0.8, full_overlap * 0.8)
    
    def get_email_confirmation(self, contact_matches: Dict[str, List[Dict[str, str]]]) -> Dict[str, str]:
        """
        Interactive method to confirm email addresses with user.
        
        Args:
            contact_matches: Dict of participant names to contact matches
            
        Returns:
            Dict mapping participant names to confirmed email addresses
        """
        confirmed_emails = {}
        
        print("\n" + "="*60)
        print("📧 EMAIL ADDRESS CONFIRMATION")
        print("="*60)
        print("Found contacts for meeting participants. Please confirm email addresses:")
        
        for participant_name, matches in contact_matches.items():
            print(f"\n👤 {participant_name}:")
            
            if matches:
                print("   📋 Contact suggestions:")
                for i, match in enumerate(matches, 1):
                    confidence = match['match_confidence'] * 100
                    confidence_icon = "🎯" if confidence >= 80 else "📝" if confidence >= 50 else "💡"
                    print(f"   {i}. {match['name']} <{match['email']}> {confidence_icon} {confidence:.0f}%")
                
                print("   0. ✏️  Enter email manually")
                print("   s. ⏩ Skip this participant")
                
                while True:
                    try:
                        choice = input(f"   Select option for {participant_name} (1-{len(matches)}/0/s): ").strip().lower()
                        
                        if choice == 's':
                            print(f"   ⏩ Skipped {participant_name}")
                            break
                        elif choice == '0':
                            manual_email = input(f"   Enter email for {participant_name}: ").strip()
                            if '@' in manual_email:
                                confirmed_emails[participant_name] = manual_email
                                print(f"   ✅ Using: {manual_email}")
                                break
                            else:
                                print("   ❌ Invalid email format")
                        elif choice.isdigit() and 1 <= int(choice) <= len(matches):
                            selected_match = matches[int(choice) - 1]
                            confirmed_emails[participant_name] = selected_match['email']
                            print(f"   ✅ Using: {selected_match['name']} <{selected_match['email']}>")
                            break
                        else:
                            print(f"   Please enter 1-{len(matches)}, 0, or 's'")
                    except (ValueError, KeyboardInterrupt):
                        print("   Please enter a valid option")
            else:
                print("   💡 No similar contacts found in your address book")
                print("   ✏️  Please enter email address manually")
                manual_email = input(f"   Email for {participant_name} (or 's' to skip): ").strip()
                if manual_email.lower() != 's' and '@' in manual_email:
                    confirmed_emails[participant_name] = manual_email
                    print(f"   ✅ Using: {manual_email}")
                elif manual_email.lower() != 's':
                    print("   ❌ Invalid email format (missing @)")
        
        print(f"\n📋 CONFIRMED EMAILS ({len(confirmed_emails)}):")
        for participant, email in confirmed_emails.items():
            print(f"   • {participant}: {email}")
        
        if confirmed_emails:
            final_confirm = input(f"\nProceed with sending {len(confirmed_emails)} calendar invites? (y/n): ").strip().lower()
            if final_confirm != 'y':
                print("   📤 Email sending cancelled by user")
                return {}
        
        return confirmed_emails


# Global Gmail service instance
_gmail_service = None


def get_gmail_service() -> GmailCalendarService:
    """Get or create global Gmail service instance"""
    global _gmail_service
    if _gmail_service is None:
        _gmail_service = GmailCalendarService()
    return _gmail_service


def send_email_with_attachment(to_emails, subject, body, attachment_path):
    """
    Send email with attachment using the Gmail service.
    
    Args:
        to_emails: List of recipient email addresses
        subject: Email subject
        body: Email body
        attachment_path: Path to attachment file
        
    Returns:
        Dict with message_id if successful, None if failed
    """
    service = get_gmail_service()
    
    if not service.is_available():
        logger.error("Gmail service not available")
        return None
    
    # For now, send to the first email in the list
    recipient = to_emails[0] if to_emails else "test@example.com"
    
    result = service.send_calendar_invite(
        recipient_email=recipient,
        meeting_title=subject,
        ics_file_path=attachment_path,
        meeting_time="See attachment for details",
        meeting_location="Virtual Meeting",
        meeting_body=body
    )
    
    if result["status"] == "success":
        return {"id": result["message_id"]}
    else:
        logger.error(f"Failed to send email: {result['error']}")
        return None
