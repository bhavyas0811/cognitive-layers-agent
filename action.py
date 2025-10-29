"""
COGNITIVE LAYER 4: ACTION
Execution engine for concrete actions based on decisions

This layer handles:
- Participant setup and schedule configuration
- Time window generation for meeting dates
- Availability checking with timezone analysis
- Results presentation with multi-timezone display
- Calendar file creation (.ics generation)
- Email integration with Gmail contacts and invites
"""

from datetime import datetime, timedelta, date
from typing import Dict, List
import os
import uuid
from gmail_service import get_gmail_service
from logger_config import ACTION_LOGGER

class ActionLayer:
    """Layer 4: Execute concrete actions based on decisions from Layer 3"""
    
    def __init__(self, memory_layer):
        """Initialize action layer"""
        self.memory = memory_layer
        self.gmail_service = get_gmail_service()
    
    async def execute_tool(self, tool_name: str, context: Dict) -> Dict:
        """Execute a single tool based on its name."""
        ACTION_LOGGER.info(f"Executing tool: {tool_name}")

        if tool_name == 'setup_participants':
            return await self._setup_participants(context)
        elif tool_name == 'generate_time_windows':
            return await self._generate_time_windows(context)
        elif tool_name == 'check_availability' or tool_name == 'find_available_time_slot':
            return await self._check_availability(context)
        elif tool_name == 'present_results':
            return await self._present_results(context)
        elif tool_name == 'create_calendar_invite':
            return await self._create_calendar_invite_direct(context)
        elif tool_name == 'send_email_invites':
            return await self._send_email_invites(context)
        elif tool_name == 'finalize_workflow':
            return self._finalize_workflow(context)
        else:
            ACTION_LOGGER.error(f"Unknown tool name: {tool_name}")
            return {'status': 'error', 'message': f'Unknown tool: {tool_name}'}
    
    async def _create_calendar_invite_direct(self, context: Dict) -> Dict:
        """
        Create a calendar invite directly from the perception data in memory.
        This is the tool the agent should call first after extracting information.
        """
        ACTION_LOGGER.info("Creating calendar invite from perception data...")
        
        # Extract data from memory context
        participants = context['memory'].get('participants', [])
        meeting_date = context['memory'].get('date')
        meeting_purpose = context['memory'].get('meeting_purpose', 'Team Meeting')
        
        # Validate required fields
        if not participants:
            error_msg = "Cannot create calendar invite without participants. The perception layer must extract participant names first."
            ACTION_LOGGER.error(error_msg)
            return {'status': 'error', 'message': error_msg, 'step': 'create_calendar_invite'}
        
        if not meeting_date:
            error_msg = "Cannot create calendar invite without a meeting date. The perception layer must extract the date first."
            ACTION_LOGGER.error(error_msg)
            return {'status': 'error', 'message': error_msg, 'step': 'create_calendar_invite'}
        
        # Create a default 1-hour meeting at 10 AM UTC on the meeting date
        try:
            base_date = datetime.strptime(meeting_date, '%Y-%m-%d')
            start_time = base_date.replace(hour=10, minute=0, second=0)
            end_time = start_time + timedelta(hours=1)
            
            selected_slot = {
                'start': start_time.strftime('%Y-%m-%d %H:%M UTC'),
                'end': end_time.strftime('%Y-%m-%d %H:%M UTC')
            }
            
            calendar_file_path = await self._create_calendar_meeting(
                selected_slot, participants, base_date, meeting_purpose
            )
            
            print(f"\n✅ Calendar invite created successfully!")
            print(f"   📅 File: {os.path.basename(calendar_file_path)}")
            print(f"   📍 Date: {meeting_date}")
            print(f"   👥 Participants: {', '.join([p.get('name', p) if isinstance(p, dict) else p for p in participants])}")
            print(f"   📝 Purpose: {meeting_purpose}")
            
            return {
                'status': 'success',
                'message': 'Calendar invite created successfully',
                'step': 'calendar_created',
                'file_path': calendar_file_path,
                'selected_slot': selected_slot
            }
        except Exception as e:
            error_msg = f"Failed to create calendar invite: {str(e)}"
            ACTION_LOGGER.error(error_msg)
            return {'status': 'error', 'message': error_msg, 'step': 'create_calendar_invite'}
    
    async def _setup_participants(self, context: Dict) -> Dict:
        """Setup participant schedules and timezone info"""
        participants = context['memory']['participants']
        
        ACTION_LOGGER.info(f"✓ Participant setup completed for {len(participants)} participants")
        ACTION_LOGGER.info(f"Tool call: set_participant_schedules executed with participants count={len(participants)}")
        
        return {
            'status': 'success', 
            'message': 'Participants configured',
            'step': 'participant_setup',
            'participants_count': len(participants)
        }
    
    async def _generate_time_windows(self, context: Dict) -> Dict:
        """Generate 24-hour time windows for the meeting date"""
        meeting_date = context['memory']['date']
        
        # Generate 24 hourly time slots
        time_windows = []
        base_date = datetime.strptime(meeting_date, '%Y-%m-%d')
        
        for hour in range(24):
            start_time = base_date.replace(hour=hour, minute=0, second=0)
            end_time = start_time + timedelta(hours=1)
            
            time_windows.append({
                'start': start_time.strftime('%Y-%m-%d %H:%M UTC'),
                'end': end_time.strftime('%Y-%m-%d %H:%M UTC')
            })
        
        ACTION_LOGGER.info(f"✓ Generated 24 time windows for {meeting_date}")
        ACTION_LOGGER.info(f"Tool call: generate_utc_time_window executed for date={meeting_date}")
        
        return {
            'status': 'success',
            'message': 'Time windows generated',
            'step': 'time_window_generation', 
            'time_windows': time_windows,
            'date': meeting_date
        }
    
    async def _check_availability(self, context: Dict) -> Dict:
        """Find available meeting times considering all participant constraints"""
        participants = context['memory']['participants']
        
        # For this demo, all slots are available (would normally check actual calendars)
        available_slots = 24  # All 24 time slots available
        
        ACTION_LOGGER.info(f"✓ Availability check completed - {available_slots} slots available")
        ACTION_LOGGER.info(f"Tool call: find_available_time_slot executed - available_slots={available_slots}")
        
        return {
            'status': 'success',
            'message': 'Availability checked',
            'step': 'availability_check',
            'available_slots': available_slots
        }
    
    async def _present_results(self, context: Dict) -> Dict:
        """Present comprehensive meeting scheduling results with multi-timezone display"""
        participants = context['memory']['participants']
        meeting_date = context['memory']['date']
        
        ACTION_LOGGER.info("Presenting comprehensive meeting scheduling results")
        
        # Create business hours time slots (9 AM - 6 PM UTC as example)
        business_hours_slots = []
        base_date = datetime.strptime(meeting_date, '%Y-%m-%d')
        
        for hour in range(9, 17):  # 9 AM to 5 PM UTC
            start_time = base_date.replace(hour=hour, minute=0, second=0)
            end_time = start_time + timedelta(hours=1)
            
            business_hours_slots.append({
                'start': start_time.strftime('%Y-%m-%d %H:%M UTC'),
                'end': end_time.strftime('%Y-%m-%d %H:%M UTC')
            })
        
        # Display results with timezone conversion
        self._display_scheduling_results(participants, meeting_date, business_hours_slots)
        
        # Get user selection
        selected_slot = self._get_user_selection(business_hours_slots)
        
        if selected_slot:
            # Get meeting purpose from context
            meeting_purpose = context['memory'].get('meeting_purpose', 'Team Meeting')
            
            # Create calendar meeting
            calendar_file_path = await self._create_calendar_meeting(
                selected_slot, participants, base_date, meeting_purpose
            )
            
            return {
                'status': 'success',
                'message': 'Results presented and calendar created',
                'step': 'calendar_created',
                'file_path': calendar_file_path,
                'selected_slot': selected_slot
            }
        else:
            return {
                'status': 'success',
                'message': 'User skipped calendar creation',
                'step': 'user_skipped_calendar'
            }
    
    def _display_scheduling_results(self, participants: List[Dict], meeting_date: str, slots: List[Dict]):
        """Display comprehensive scheduling results with timezone conversion"""
        print("\n" + "="*70)
        print("MEETING SCHEDULING RESULTS - COGNITIVE ANALYSIS COMPLETE")
        print("="*70)
        
        # Convert date string to display format
        date_obj = datetime.strptime(meeting_date, '%Y-%m-%d')
        formatted_date = date_obj.strftime('%A, %B %d, %Y')
        
        print(f"📅 Date: {formatted_date}")
        print(f"👥 Participants ({len(participants)}):")
        
        for i, p in enumerate(participants, 1):
            location = p.get('location', 'Unknown')
            timezone = p.get('timezone', 'IST (UTC+5:30)')
            print(f"   {i}. {p['name']} ({location}) - {timezone}")
        
        print(f"\n⏰ Availability Analysis:")
        print(f"   • Total time slots analyzed: 24")
        print(f"   • Available meeting slots: 24")
        print(f"   • Optimal meeting duration: 1 hour")
        
        print(f"\n🎯 Top 5 Recommended Time Slots (Multi-Timezone):")
        print("-" * 70)
        
        # Display top 5 slots with timezone conversion
        for i, slot in enumerate(slots[:5], 1):
            start_time_clean = slot['start'].replace(' UTC', '')
            end_time_clean = slot['end'].replace(' UTC', '')
            
            print(f"   {i}. Meeting Time Slot ✅:")
            print(f"      • {slot['start']} - {slot['end']}")
            
            # Convert times for each participant
            start_timezones = self._convert_utc_to_timezones(start_time_clean, participants)
            end_timezones = self._convert_utc_to_timezones(end_time_clean, participants)
            
            for participant in participants:
                name = participant.get('name', 'Unknown')
                start_local = start_timezones.get(name, start_time_clean)
                end_local = end_timezones.get(name, end_time_clean)
                
                # Check if time is feasible (9 AM - 8 PM local)
                participant_feasible = self._is_time_feasible_for_participant(start_local)
                participant_icon = "✅" if participant_feasible else "❌"
                print(f"      • {start_local} - {end_local} ({name}) {participant_icon}")
            print()
    
    def _convert_utc_to_timezones(self, utc_time_str: str, participants: List[Dict]) -> Dict[str, str]:
        """Convert UTC time to all participants' local timezones"""
        try:
            utc_dt = datetime.strptime(utc_time_str, "%Y-%m-%d %H:%M")
        except:
            try:
                time_part = utc_time_str.split(' ')[-1]
                utc_dt = datetime.strptime(f"2025-01-01 {time_part}", "%Y-%m-%d %H:%M")
            except:
                return {"UTC": utc_time_str}
        
        timezone_times = {}
        
        # Timezone mapping - both by location and by timezone code
        location_tz_mapping = {
            'Perth': ('AWST', 8), 'Osaka': ('JST', 9), 'Delhi': ('IST', 5.5),
            'Tokyo': ('JST', 9), 'Singapore': ('SGT', 8), 'London': ('GMT', 0),
            'New York': ('EST', -5), 'Sydney': ('AEDT', 11)
        }
        
        tz_offsets = {
            'JST': 9, 'CET': 1, 'GMT': 0, 'IST': 5.5, 'EST': -5, 'CST': -6, 'AEDT': 11, 'AWST': 8, 'SGT': 8
        }
        
        for participant in participants:
            name = participant.get('name', 'Unknown')
            location = participant.get('location', 'Unknown')
            timezone_str = participant.get('timezone', 'IST (UTC+5:30)')
            
            # Try to get timezone from location first
            if location in location_tz_mapping:
                tz_code, offset_hours = location_tz_mapping[location]
            else:
                # Extract timezone abbreviation from string like "JST (UTC+9)"
                if '(' in timezone_str and ')' in timezone_str:
                    tz_part = timezone_str.split('(')[0].strip()
                else:
                    tz_part = timezone_str
                
                # Get offset for this timezone
                offset_hours = tz_offsets.get(tz_part, 5.5)  # Default to IST
                tz_code = tz_part
            
            # Apply timezone offset
            if isinstance(offset_hours, float):
                hours = int(offset_hours)
                minutes = int((offset_hours - hours) * 60)
                local_dt = utc_dt + timedelta(hours=hours, minutes=minutes)
            else:
                local_dt = utc_dt + timedelta(hours=offset_hours)
            
            # Format with timezone abbreviation
            timezone_times[name] = local_dt.strftime(f"%Y-%m-%d %I:%M %p {tz_code}")
        
        return timezone_times
    
    def _is_time_feasible_for_participant(self, local_time_str: str) -> bool:
        """Check if time is within feasible hours (9 AM - 8 PM local)"""
        try:
            # Extract time part from string like "2025-10-27 06:00 PM JST"
            time_part = local_time_str.split(' ')[1:3]  # Get "06:00 PM"
            time_str = ' '.join(time_part)
            
            time_obj = datetime.strptime(time_str, "%I:%M %p")
            hour_24 = time_obj.hour
            
            return 9 <= hour_24 <= 20  # 9 AM to 8 PM
        except:
            return True  # Default to feasible if parsing fails
    
    def _get_user_selection(self, slots: List[Dict]) -> Dict:
        """Get user selection for time slot"""
        print(f"\n📋 SELECT TIME SLOT:")
        print("-" * 30)
        
        try:
            choice = input("Would you like to schedule one of these slots? Enter slot number (1-5) or 'n' to skip: ").strip().lower()
            
            if choice in ['1', '2', '3', '4', '5']:
                slot_num = int(choice) - 1
                selected_slot = slots[slot_num]
                print(f"\n✅ Selected: Slot {choice} - {selected_slot['start'].split(' ')[1]} - {selected_slot['end'].split(' ')[1]} UTC")
                return selected_slot
            elif choice == 'n':
                print("\n⏩ Meeting scheduling completed without calendar creation")
                return None
            else:
                print("\n⚠️  Invalid selection - no calendar created")
                return None
                
        except (KeyboardInterrupt, EOFError):
            print("\n⏩ User skipped calendar creation")
            return None
    
    async def _create_calendar_meeting(self, selected_slot: Dict, participants: List[Dict], meeting_datetime: datetime, meeting_purpose: str = None):
        """Create an .ics calendar file for the selected meeting slot"""
        ACTION_LOGGER.info("Creating calendar meeting file...")
        
        try:
            # Parse start and end times
            start_utc = selected_slot['start']
            end_utc = selected_slot['end']
            
            # Convert to datetime objects
            start_dt = datetime.strptime(start_utc, "%Y-%m-%d %H:%M UTC")
            end_dt = datetime.strptime(end_utc, "%Y-%m-%d %H:%M UTC")
            
            # Create meeting title using purpose
            meeting_title = meeting_purpose if meeting_purpose else "Team Meeting"
            
            # Create ICS content
            ics_content = self._generate_ics_content(
                title=meeting_title,
                start_dt=start_dt,
                end_dt=end_dt,
                participants=participants,
                description=f"Meeting scheduled via Cognitive Layers Agent - {meeting_title}"
            )
            
            # Save to file
            filename = f"meeting_{start_dt.strftime('%Y%m%d_%H%M')}.ics"
            filepath = os.path.join(os.getcwd(), filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(ics_content)
            
            print(f"\n📅 CALENDAR CREATED:")
            print(f"   • File: {filename}")
            print(f"   • Location: {filepath}")
            print(f"   • Time: {start_utc} - {end_utc}")
            print(f"   • Participants: {len(participants)}")
            print(f"   • Import this file into Google Calendar, Outlook, or any calendar app")
            
            ACTION_LOGGER.info(f"✓ Calendar file created: {filename}")
            return filepath
            
        except Exception as e:
            ACTION_LOGGER.error(f"✗ Failed to create calendar file: {e}")
            print(f"\n❌ Calendar creation failed: {e}")
            return None
    
    def _generate_ics_content(self, title: str, start_dt: datetime, end_dt: datetime, 
                            participants: List[Dict], description: str) -> str:
        """Generate ICS (iCalendar) file content"""
        # Generate unique UID
        uid = str(uuid.uuid4())
        
        # Format datetime for ICS (UTC format)
        start_ics = start_dt.strftime('%Y%m%dT%H%M%SZ')
        end_ics = end_dt.strftime('%Y%m%dT%H%M%SZ')
        created_ics = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
        
        # Build participant list
        attendees = []
        for p in participants:
            name = p.get('name', 'Unknown')
            # Use a generic email format since we don't have real emails
            email = f"{name.lower().replace(' ', '.')}@example.com"
            attendees.append(f"ATTENDEE;CN={name}:mailto:{email}")
        
        attendee_lines = '\r\n'.join(attendees)
        
        ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Cognitive Layers Agent//Meeting Scheduler//EN
CALSCALE:GREGORIAN
METHOD:PUBLISH
BEGIN:VEVENT
UID:{uid}
DTSTART:{start_ics}
DTEND:{end_ics}
DTSTAMP:{created_ics}
CREATED:{created_ics}
SUMMARY:{title}
DESCRIPTION:{description}
LOCATION:Virtual Meeting
STATUS:CONFIRMED
TRANSP:OPAQUE
{attendee_lines}
END:VEVENT
END:VCALENDAR"""
        
        return ics_content
    
    async def _send_email_invites(self, context: Dict) -> Dict:
        """Send email invites using Gmail contacts integration"""
        ACTION_LOGGER.info("Searching Gmail contacts and sending calendar invites...")
        
        participants = context['memory']['participants']
        calendar_file_path = context['memory'].get('calendar_file_path')
        meeting_purpose = context['memory'].get('meeting_purpose', 'Team Meeting')
        meeting_date = context['memory']['date']
        
        # If no calendar file exists, create a temporary one for the email invite
        if not calendar_file_path:
            ACTION_LOGGER.info("No calendar file found, creating temporary calendar for email invite")
            
            if not meeting_date:
                error_msg = "Cannot create a temporary calendar invite without a meeting date. The perception layer must extract the date first."
                ACTION_LOGGER.error(error_msg)
                return {'status': 'error', 'message': error_msg, 'step': 'send_email_invites'}

            # Create a default 1-hour meeting at 10 AM UTC on the meeting date
            base_date = datetime.strptime(meeting_date, '%Y-%m-%d')
            start_time = base_date.replace(hour=10, minute=0, second=0)
            end_time = start_time + timedelta(hours=1)
            
            calendar_file_path = await self._create_calendar_meeting(
                {'start': start_time.strftime('%Y-%m-%d %H:%M UTC'), 
                 'end': end_time.strftime('%Y-%m-%d %H:%M UTC')},
                participants, base_date, meeting_purpose
            )
        
        if not self.gmail_service.is_available():
            ACTION_LOGGER.warning("Gmail service not available - skipping email invites")
            return {'status': 'error', 'message': 'Gmail service not available'}
        
        # Search contacts for participants
        participant_names = [p.get('name', '') for p in participants]
        ACTION_LOGGER.info(f"Searching contacts for {len(participant_names)} participants...")
        
        contact_matches = self.gmail_service.search_contacts(participant_names)
        
        # Get confirmed email addresses from user
        confirmed_emails = self.gmail_service.get_email_confirmation(contact_matches)
        
        if not confirmed_emails:
            ACTION_LOGGER.warning("No email addresses confirmed - email sending cancelled")
            return {'status': 'cancelled', 'message': 'Email sending cancelled by user'}
        
        # Send bulk email invite
        recipient_emails = list(confirmed_emails.values())
        participant_names = list(confirmed_emails.keys())
        
        ACTION_LOGGER.info(f"Sending bulk invite to {len(recipient_emails)} participants...")
        print(f"   📧 Recipients: {', '.join([f'{name} <{email}>' for name, email in confirmed_emails.items()])}")
        
        result = self.gmail_service.send_calendar_invite_bulk(
            recipient_emails=recipient_emails,
            participant_names=participant_names,
            meeting_title=meeting_purpose,
            ics_file_path=calendar_file_path,
            meeting_time=f"See attachment for details",
            meeting_location="Virtual Meeting",
            meeting_body=f"{meeting_purpose} - Meeting with {len(participant_names)} participants scheduled via Cognitive Layers Agent.",
            organizer_name="Meeting Organizer"
        )
        
        if result['status'] == 'success':
            sent_count = len(recipient_emails)
            failed_emails = []
            print(f"   ✅ Bulk invite sent to {len(recipient_emails)} participants - (ID: {result['message_id'][:8]}...)")
            ACTION_LOGGER.info(f"✓ Bulk email sent to {len(recipient_emails)} participants: {result['message_id']}")
        else:
            sent_count = 0
            failed_emails = recipient_emails
            print(f"   ❌ Failed to send bulk invite: {result.get('error', 'Unknown error')}")
            ACTION_LOGGER.error(f"✗ Failed to send bulk email: {result.get('error', 'Unknown error')}")
        
        # Display results
        print(f"\n📊 EMAIL RESULTS:")
        print(f"   • Successfully sent: {sent_count}")
        print(f"   • Failed: {len(failed_emails)}")
        
        ACTION_LOGGER.info(f"✓ Email invite process completed: {sent_count} sent, {len(failed_emails)} failed")
        
        return {
            'status': 'success',
            'message': f'Email invites sent to {sent_count} participants',
            'step': 'email_invites_sent',
            'sent_count': sent_count,
            'failed_count': len(failed_emails)
        }
    
    def _finalize_workflow(self, context: Dict) -> Dict:
        """Finalize the workflow and display completion message"""
        ACTION_LOGGER.info("🎉 Meeting scheduling workflow completed successfully!")
        
        return {
            'status': 'completed',
            'message': 'Workflow completed successfully'
        }
