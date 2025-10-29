"""
COGNITIVE LAYER 3: DECISION
Intelligent action selection based on current context and memory insights

This layer handles:
- Workflow state analysis
- Action selection with reasoning
- Memory insights integration
- State transition logic
- Decision context evaluation
"""

from typing import Dict
import json
from pydantic import ValidationError
from logger_config import DECISION_LOGGER
from models import DecisionOutput as Decision

logger = DECISION_LOGGER

class DecisionLayer:
    """Layer 3: Determine next action based on workflow state"""
    
    def __init__(self):
        """Initialize decision layer"""
        pass
    
    def parse_llm_response(self, response_text: str) -> Decision:
        """
        Parses the structured text response from the LLM to extract the decision.
        """
        logger.info("Parsing LLM response for decision data...")
        try:
            # A more robust implementation would use regex to find the JSON block
            json_part = response_text.split("```json")[1].split("```")[0]
            full_response = json.loads(json_part)
            
            # Extract the 'decision' part of the response
            decision_data = full_response.get("decision")

            if not decision_data:
                logger.error("No 'decision' key found in the LLM's JSON response.")
                return None

            # Validate and structure the data using Pydantic models
            decision = Decision(**decision_data)
            logger.info(f"Successfully parsed decision: {decision}")
            return decision
        except (IndexError, json.JSONDecodeError, ValidationError) as e:
            logger.error(f"Could not parse or validate decision JSON from LLM response: {e}")
            logger.debug(f"Full response text: {response_text}")
            return None

    def fallback_decision(self, context: Dict) -> Decision:
        """Fallback to rule-based decision making if LLM fails."""
        logger.warning("Falling back to rule-based decision logic.")
        state = context.get('workflow_state', 'unknown')
        
        if state == 'need_participant_setup':
            return Decision(decision_type='setup_participants', reasoning='Fallback: Need to set up participants.', confidence=0.8)
        if state == 'need_time_windows':
            return Decision(decision_type='generate_time_windows', reasoning='Fallback: Need to generate time windows.', confidence=0.8)
        if state == 'need_availability_check':
            return Decision(decision_type='check_availability', reasoning='Fallback: Need to check availability.', confidence=0.8)
        if state == 'ready_for_final_result':
            return Decision(decision_type='present_results', reasoning='Fallback: Ready to show results.', confidence=0.8)
        if state == 'need_email_invites':
            return Decision(decision_type='send_email_invites', reasoning='Fallback: Need to send invites.', confidence=0.8)
        if context.get('needs_clarification'):
            return Decision(decision_type='clarify_information', reasoning=f"Fallback: Missing info: {context['needs_clarification']}", confidence=0.85)
        
        return Decision(decision_type='error', reasoning=f'Fallback: Unknown state "{state}"', confidence=0.0)

