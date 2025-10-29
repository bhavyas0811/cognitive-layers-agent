"""
COGNITIVE LAYER 1: PERCEPTION
Raw sensory data processing and extraction from unstructured input

This layer handles:
- Natural language parsing of user requests
- Participant name and location extraction 
- Date parsing and normalization
- Timezone detection via LLM
- Location-to-timezone mapping
"""

from datetime import date, timedelta, datetime
from typing import Dict, List
import json
import logging
import re
from pydantic import ValidationError
from models import PerceptionOutput, Participant
from logger_config import PERCEPTION_LOGGER, setup_logging

logger = PERCEPTION_LOGGER

def parse_llm_response(response_text: str) -> PerceptionOutput:
    """
    Parses the structured text response from the LLM to extract perception data.
    This function does not make an LLM call itself.
    """
    logger.info("Parsing LLM response for perception data...")
    try:
        # This is a simplified parser. A more robust implementation would use
        # regex or a more structured parsing approach to find the JSON block.
        json_str = response_text.split("```json")[1].split("```")[0].strip()
        data = json.loads(json_str)
        
        # Validate with Pydantic
        perception_data = PerceptionOutput(**data)
        logger.info(f"Successfully parsed perception data: {perception_data}")
        return perception_data
    except (IndexError, json.JSONDecodeError, ValidationError) as e:
        logger.error(f"Failed to parse perception data from LLM response: {e}\nResponse was: {response_text}")
        return None

class PerceptionLayer:
    """
    Layer 1: Extracts structured data from natural language.
    This layer does not have its own LLM call but parses the output from the main agent's call.
    """
    def __init__(self):
        pass # No model initialization needed here

    def parse_llm_response(self, response_text: str) -> PerceptionOutput:
        """
        Parses the structured text response from the LLM to extract perception data.
        Extracts the 'extracted_data' from the 'reasoning.perception' block and
        timezone information from the 'reasoning.memory.known' block.
        """
        logger.info("Parsing LLM response for perception data...")
        try:
            # Extract the JSON block from markdown code fences
            json_part = response_text.split("```json")[1].split("```")[0].strip()
            full_response = json.loads(json_part)
            
            # Navigate to the perception.extracted_data portion
            extracted_data = full_response.get("reasoning", {}).get("perception", {}).get("extracted_data", {})
            
            if not extracted_data:
                logger.warning("No extracted_data found in LLM response")
                return None
            
            # Extract timezone info from memory layer
            memory_known = full_response.get("reasoning", {}).get("memory", {}).get("known", {})
            memory_participants = memory_known.get("participants", [])
            
            # Build timezone map from memory layer
            timezone_map = {}
            for mp in memory_participants:
                if isinstance(mp, dict):
                    location = mp.get("location")
                    timezone = mp.get("timezone")
                    if location and timezone:
                        timezone_map[location] = timezone
            
            logger.info(f"Extracted timezone map from LLM memory layer: {timezone_map}")
            
            # Map the extracted data to PerceptionOutput format
            participants_list = extracted_data.get("participants", [])
            # Convert to Participant objects - handle both string names and dict with name+location
            participants = []
            for p in participants_list:
                if isinstance(p, str):
                    # Simple string name
                    participants.append({"name": p, "location": "Unknown", "schedule": []})
                elif isinstance(p, dict):
                    # Dict with name and possibly location and timezone
                    location = p.get("location", "Unknown")
                    participants.append({
                        "name": p.get("name", "Unknown"),
                        "location": location,
                        "schedule": []
                    })
                else:
                    logger.warning(f"Unexpected participant format: {p}")
                    participants.append({"name": str(p), "location": "Unknown", "schedule": []})
            
            perception_data = {
                "participants": participants,
                "date": extracted_data.get("date"),
                "time_preference": extracted_data.get("time"),
                "duration": "1 hour(s)",  # Default
                "meeting_purpose": extracted_data.get("purpose"),
                "timezone_info": timezone_map,  # Use timezone map from memory layer
                "has_specific_date": extracted_data.get("date") is not None,
                "has_specific_time": extracted_data.get("time") is not None,
                "needs_clarification": []
            }
            
            # Validate and structure the data using Pydantic models
            perception_output = PerceptionOutput(**perception_data)
            logger.info(f"Successfully parsed perception data: {perception_output}")
            return perception_output
        except (IndexError, json.JSONDecodeError, ValidationError, KeyError) as e:
            logger.error(f"Could not parse or validate perception JSON from LLM response: {e}")
            logger.debug(f"Full response text: {response_text}")
            return None

    def _extract_participants_regex(self, text: str) -> list[str]:
        """
        Extracts participant names and locations using regex.
        """
        # Regex pattern to match 'Name from Location' or 'Name in Location'
        pattern = r"([A-Z][a-z]+(?: [A-Z][a-z]+)?) (?:from|in) ([A-Z][a-zA-Z\s]*)"
        matches = re.findall(pattern, text)
        return [{"name": match[0], "location": match[1]} for match in matches]

    def _extract_date_regex(self, text: str) -> str:
        """
        Extracts date using regex.
        """
        # Simplified date extraction (YYYY-MM-DD format)
        pattern = r"(\d{4})-(\d{2})-(\d{2})"
        match = re.search(pattern, text)
        return match.group(0) if match else None

    def _extract_time(self, text: str) -> str:
        """
        Extracts time information from the text.
        """
        # This is a placeholder implementation. Actual time extraction logic will vary.
        pattern = r"(\d{1,2}:\d{2} [APap][Mm])"
        match = re.search(pattern, text)
        return match.group(0) if match else None

    def _extract_purpose(self, text: str) -> str:
        """
        Extracts the meeting purpose from the text.
        """
        # This is a placeholder implementation. Actual purpose extraction logic will vary.
        if "discuss" in text:
            return text.split("discuss")[-1].strip()
        return "No specific purpose found"
