"""
COGNITIVE LAYER 2: MEMORY
Context management and persistent state tracking

This layer handles:
- Storing perception data in structured memory
- Workflow state transitions and management
- History tracking of completed steps
- Participant preference analysis from memory files
- Context persistence across cognitive cycles
"""

from typing import Dict, List, Optional
import os
import re
from models import PerceptionOutput
from logger_config import MEMORY_LOGGER

class PreferencesManager:
    """Manages structured parsing and analysis of participant preferences"""
    
    def __init__(self, preferences_file: str = "preferences.txt"):
        self.preferences_file = preferences_file
        self._preferences_cache = None
    
    def _load_preferences(self) -> str:
        """Load preferences from file with caching"""
        if self._preferences_cache is None:
            try:
                if os.path.exists(self.preferences_file):
                    with open(self.preferences_file, 'r', encoding='utf-8') as f:
                        self._preferences_cache = f.read()
                else:
                    self._preferences_cache = ""
                    MEMORY_LOGGER.warning(f"Preferences file {self.preferences_file} not found")
            except Exception as e:
                MEMORY_LOGGER.error(f"Error loading preferences: {e}")
                self._preferences_cache = ""
        return self._preferences_cache
    
    def get_participant_insights(self, participants: List[Dict]) -> List[str]:
        """Extract structured insights for all participants"""
        preferences = self._load_preferences()
        if not preferences:
            return []
        
        insights = []
        for participant in participants:
            name = participant.get('name', '')
            timezone = participant.get('timezone', '')
            
            participant_insights = self._extract_participant_preferences(
                name, timezone, preferences
            )
            insights.extend(participant_insights)
        
        return insights
    
    def _extract_participant_preferences(self, name: str, timezone: str, preferences: str) -> List[str]:
        """Extract preferences for a specific participant"""
        insights = []
        
        if not name:
            return insights
        
        # Add timezone information if available and not default
        if timezone and timezone != 'IST (UTC+5:30)':
            tz_display = timezone.replace(' (default)', '')
            insights.append(f"{name}: Located in {tz_display}")
        
        # Search for participant-specific preferences with exact name matching
        lines = preferences.split('\n')
        for line in lines:
            if line.strip().startswith('-') and line.strip():
                # Extract the person name from the line (first word after -)
                # Example: "- Bhavya does not prefer..." -> "Bhavya"
                line_content = line.strip().replace('- ', '', 1)
                
                # Get the first word as the person name
                if ' ' in line_content:
                    line_person = line_content.split(' ')[0].strip()
                else:
                    continue  # Skip if no space found
                
                # Check for exact name match (case insensitive)  
                # Match if the participant's first name matches the line person
                participant_first_name = name.split()[0].lower() if name else ""
                
                if participant_first_name == line_person.lower():
                    # Extract the full preference content after the person's name
                    pref_content = line_content.replace(line_person, '', 1).strip()
                    
                    if pref_content and len(pref_content) > 5:
                        insights.append(f"{name}: {pref_content}")
        
        return insights[:3]  # Limit to top 3 insights per participant
    
    def get_scheduling_constraints(self, participants: List[Dict]) -> Dict[str, List[str]]:
        """Extract scheduling-specific constraints for participants"""
        preferences = self._load_preferences()
        constraints = {
            'time_preferences': [],
            'availability_windows': [],
            'timezone_considerations': []
        }
        
        if not preferences:
            return constraints
        
        for participant in participants:
            name = participant.get('name', '')
            timezone = participant.get('timezone', '')
            
            if not name:
                continue
            
            # Extract time-related preferences
            time_patterns = [
                r'(morning|afternoon|evening|night)',
                r'(\d{1,2}:\d{2}|\d{1,2}\s*[ap]m)',
                r'(before|after)\s+(\d{1,2}:\d{2}|\d{1,2}\s*[ap]m)',
                r'(weekday|weekend|monday|tuesday|wednesday|thursday|friday|saturday|sunday)'
            ]
            
            participant_lines = [
                line for line in preferences.split('\n') 
                if name.lower() in line.lower()
            ]
            
            for line in participant_lines:
                line_lower = line.lower()
                for pattern in time_patterns:
                    if re.search(pattern, line_lower):
                        constraint_text = line.split(':', 1)[1].strip() if ':' in line else line.strip()
                        if constraint_text:
                            constraints['time_preferences'].append(f"{name}: {constraint_text}")
                        break
            
            # Add timezone constraints
            if timezone and timezone != 'IST (UTC+5:30)':
                constraints['timezone_considerations'].append(
                    f"{name}: Consider {timezone} for scheduling"
                )
        
        return constraints
    
    def refresh_cache(self):
        """Force refresh of preferences cache"""
        self._preferences_cache = None

class MemoryLayer:
    """Layer 2: Store perception data and maintain context"""
    
    def __init__(self):
        """Initialize memory with empty context"""
        self.context = {
            'perception': {},
            'memory': {
                'participants': [],
                'date': None,
                'meeting_purpose': None,
                'total_participants': 0,
                'calendar_file_path': None,
                'selected_slot': None
            },
            'history': [],
            'workflow_state': 'need_participant_setup'
        }
        self.preferences_manager = PreferencesManager()
    
    def store_perception_data(self, perception_data: PerceptionOutput):
        """Store perception data and update workflow state"""
        MEMORY_LOGGER.info("Storing perception data and updating workflow state")
        
        # Convert Pydantic model to dict for storage and add timezone info
        participants_dict = []
        for participant in perception_data.participants:
            p_dict = {
                'name': participant.name,
                'location': participant.location,
                'email': participant.email,
                'schedule': []  # Initialize empty schedule
            }
            # Add timezone info from timezone_info map
            if participant.location and participant.location in perception_data.timezone_info:
                p_dict['timezone'] = perception_data.timezone_info[participant.location]
            else:
                p_dict['timezone'] = 'IST (UTC+5:30)'  # Default timezone
            participants_dict.append(p_dict)
        
        self.context['perception'] = perception_data.dict()
        self.context['memory']['participants'] = participants_dict
        self.context['memory']['date'] = perception_data.date
        self.context['memory']['meeting_purpose'] = perception_data.meeting_purpose
        self.context['memory']['total_participants'] = len(participants_dict)
        
        # Determine workflow state based on history
        completed_steps = [h.get('step') for h in self.context['history']]
        user_skip_count = completed_steps.count('user_skipped_calendar')
        
        if 'participant_setup' not in completed_steps:
            self.context['workflow_state'] = 'need_participant_setup'
        elif 'time_window_generation' not in completed_steps:
            self.context['workflow_state'] = 'need_time_windows'  
        elif 'availability_check' not in completed_steps:
            self.context['workflow_state'] = 'need_availability_check'
        elif 'calendar_created' not in completed_steps and user_skip_count == 0:
            self.context['workflow_state'] = 'ready_for_final_result'
        elif user_skip_count >= 2:
            # User skipped multiple times - workflow complete
            self.context['workflow_state'] = 'completed_by_user'
        elif ('calendar_created' in completed_steps or user_skip_count == 1) and 'email_invites_sent' not in completed_steps:
            self.context['workflow_state'] = 'need_email_invites'
        else:
            self.context['workflow_state'] = 'completed_with_invites'
        
        # Log participants with timezone info
        participant_info = []
        for p in self.context['memory']['participants']:
            name = p.get('name', 'Unknown')
            location = p.get('location', 'Unknown')
            timezone = p.get('timezone', 'IST (UTC+5:30)')
            participant_info.append(f"{name} ({location}) - {timezone}")
        
        MEMORY_LOGGER.info(f"Context updated - State: {self.context['workflow_state']}")
        MEMORY_LOGGER.info(f"Participants ({len(self.context['memory']['participants'])}): {'; '.join(participant_info)}")
    
    def add_history_entry(self, step: str, status: str = 'success', details: str = ""):
        """Add a step to the workflow history"""
        entry = {
            'step': step,
            'status': status,
            'details': details
        }
        self.context['history'].append(entry)
        MEMORY_LOGGER.info(f"Added history entry: {step} - {status}")
    
    def get_workflow_state(self) -> str:
        """Get current workflow state"""
        return self.context['workflow_state']
    
    def set_workflow_state(self, state: str):
        """Set workflow state manually"""
        self.context['workflow_state'] = state
        MEMORY_LOGGER.info(f"Workflow state updated to: {state}")
    
    def get_participants(self) -> List[Dict]:
        """Get stored participants"""
        return self.context['memory']['participants']
    
    def get_meeting_date(self) -> str:
        """Get stored meeting date"""
        return self.context['memory']['date']
    
    def store_calendar_file(self, file_path: str):
        """Store calendar file path in memory"""
        self.context['memory']['calendar_file_path'] = file_path
        MEMORY_LOGGER.info(f"Calendar file path stored: {file_path}")
    
    def store_selected_slot(self, slot: Dict):
        """Store selected time slot in memory"""
        self.context['memory']['selected_slot'] = slot
        MEMORY_LOGGER.info(f"Selected slot stored: {slot.get('start')} - {slot.get('end')}")
    
    def get_context(self) -> Dict:
        """Get full context for other layers"""
        return self.context
    
    def update_workflow_state(self):
        """Update workflow state based on completed history steps"""
        completed_steps = [h.get('step') for h in self.context['history']]
        MEMORY_LOGGER.info(f"Updating workflow state based on completed steps: {completed_steps}")
        
        if 'participant_setup' not in completed_steps:
            self.context['workflow_state'] = 'need_participant_setup'
        elif 'time_window_generation' not in completed_steps:
            self.context['workflow_state'] = 'need_time_windows'  
        elif 'availability_check' not in completed_steps:
            self.context['workflow_state'] = 'need_availability_check'
        elif 'calendar_created' not in completed_steps:
            self.context['workflow_state'] = 'ready_for_final_result'
        elif ('calendar_created' in completed_steps or 'user_skipped_calendar' in completed_steps) and 'email_invites_sent' not in completed_steps:
            self.context['workflow_state'] = 'need_email_invites'
        else:
            self.context['workflow_state'] = 'completed_with_invites'
        
        MEMORY_LOGGER.info(f"Workflow state updated to: {self.context['workflow_state']}")

    def analyze_memory_context(self) -> str:
        """Analyze memory context to generate insights for decision making"""
        try:
            participants = self.context['memory']['participants']
            insights = self.preferences_manager.get_participant_insights(participants)
            return '; '.join(insights) if insights else ""
        except Exception as e:
            MEMORY_LOGGER.error(f"Error analyzing memory context: {e}")
            return ""
    
    def get_scheduling_constraints(self) -> Dict[str, List[str]]:
        """Get structured scheduling constraints from preferences"""
        try:
            participants = self.context['memory']['participants']
            return self.preferences_manager.get_scheduling_constraints(participants)
        except Exception as e:
            MEMORY_LOGGER.error(f"Error getting scheduling constraints: {e}")
            return {
                'time_preferences': [],
                'availability_windows': [],
                'timezone_considerations': []
            }
    
    def refresh_preferences(self):
        """Refresh preferences cache for updated data"""
        self.preferences_manager.refresh_cache()
        MEMORY_LOGGER.info("Preferences cache refreshed")
    
    def get_completed_steps(self) -> List[str]:
        """Get list of completed workflow steps"""
        return [h.get('step') for h in self.context['history']]
    
    def is_step_completed(self, step: str) -> bool:
        """Check if a specific step has been completed"""
        return step in self.get_completed_steps()
    
    def get_total_participants(self) -> int:
        """Get total number of participants"""
        return self.context['memory']['total_participants']
    
    def clear_context(self):
        """Clear all context data (for new session)"""
        self.__init__()
        MEMORY_LOGGER.info("Context cleared for new session")
