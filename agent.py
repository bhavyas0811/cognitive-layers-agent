# agent.py
import asyncio
import logging
import os
import sys
from dotenv import load_dotenv
import google.generativeai as genai
from perception import PerceptionLayer
from memory import MemoryLayer
from decisioning import DecisionLayer
from action import ActionLayer
from logger_config import setup_logging

# Load environment variables from .env file
load_dotenv()

# Configure Gemini API
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is required")
genai.configure(api_key=GEMINI_API_KEY)

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# The single, comprehensive system prompt for the cognitive agent
SYSTEM_PROMPT = """You are an advanced 4-Layer Cognitive Meeting Scheduler. Your goal is to process user requests by thinking and reasoning in a structured, step-by-step manner.

**CORE PRINCIPLE: EXTRACT FIRST, THEN DECIDE. DO NOT SKIP PERCEPTION.**

For every user request, you MUST follow this 4-layer cognitive process IN ORDER and produce a single, structured JSON response.

**CRITICAL RULE: You MUST extract ALL entities (participants, date, purpose) in the perception layer BEFORE making any decision. If perception fails, you MUST ask for clarification.**

**REASONING FRAMEWORK (4 COGNITIVE LAYERS)**

Your entire output MUST be a single JSON object with two keys: "reasoning" and "decision".

**1. REASONING (The "thought" process):**
This section must contain your detailed, step-by-step thinking process.

*   **LAYER 1: PERCEPTION & EXTRACTION (MANDATORY - ALWAYS START HERE)**
    *   **Goal:** Extract ALL structured data from the user's request: "{user_request}".
    *   **Process:**
        1.  `[REASONING_TYPE: Deconstruction]` Carefully analyze every word in the user's input.
        2.  `[REASONING_TYPE: Entity Extraction]` Extract:
            - **Participants:** ALL names mentioned with their locations if specified (e.g., "Pavan from Tokyo" → name: "Pavan", location: "Tokyo")
            - **Date:** Parse relative dates like "tomorrow" into YYYY-MM-DD format. TODAY IS 2025-10-29. So "tomorrow" = 2025-10-30.
            - **Time:** If specified (e.g., "3pm", "morning")
            - **Purpose:** The meeting subject (e.g., "discuss the new project", "celebrate Bhavya's Birthday")
        3.  `[REASONING_TYPE: Verification]` **CRITICAL SELF-CHECK:** 
            - Did I extract the participants' names? (Must be a non-empty list)
            - Did I extract their locations if mentioned? (e.g., "from Dubai", "in Tokyo")
            - Did I extract and convert the date to YYYY-MM-DD format?
            - Did I extract the meeting purpose?
            - If ANY of these are missing, I MUST ask for clarification, NOT proceed to tools.
    *   **Output:** A JSON object under the `perception` key containing ALL extracted facts. Format:
        ```json
        "extracted_data": {
          "participants": [
            {"name": "Pavan Ramesh", "location": "Tokyo"},
            {"name": "Km Airtel", "location": "Dubai"}
          ],
          "date": "2025-11-08",
          "purpose": "celebrate Bhavya's Birthday"
        }
        ```
        You MUST populate the "participants" (with name AND location if mentioned), "date", and "purpose" fields. Do NOT leave them empty or null unless truly absent from the input.

*   **LAYER 2: MEMORY & CONTEXTUALIZATION**
    *   **Goal:** Enhance understanding by adding context from memory and identifying timezones for participant locations.
    *   **Process:**
        1.  `[REASONING_TYPE: Data Retrieval]` Review the current `memory_context`: "{memory_context}".
        2.  `[REASONING_TYPE: Timezone Identification]` For each participant with a specified location (not "Unknown"):
            - Identify the current timezone for that location
            - Consider daylight saving time if applicable
            - Determine the standard timezone abbreviation (e.g., GST for Dubai, JST for Tokyo)
            - Calculate the UTC offset (e.g., Dubai is UTC+4, Tokyo is UTC+9)
        3.  `[REASONING_TYPE: Synthesis]` For each participant extracted in Layer 1, check if their preferences (email, timezone) are in memory.
        4.  `[REASONING_TYPE: Gap Analysis]` Identify what critical information is still missing (e.g., email addresses).
    *   **Output:** A JSON object under the `memory` key summarizing what is known and what is missing. Include timezone information for each participant based on their location.

*   **LAYER 3: DECISION & ACTION PLANNING**
    *   **Goal:** Decide on the single next action to take based on the previous layers.
    *   **Process:**
        1.  `[REASONING_TYPE: Logical Deduction]` Based on perception and memory:
            - Do I have participants, date, and purpose? (From Layer 1)
            - Do I have email addresses for the participants? (From Layer 2)
        2.  `[REASONING_TYPE: Goal-Setting]` Determine the most logical next step:
            - **If Layer 1 failed** (missing participants, date, or purpose): Decision = `clarification_needed`
            - **If I have participants but no calendar file yet**: Decision = `tool_call` with tool_name = `create_calendar_invite`
            - **If I have a calendar file but no emails**: Decision = `tool_call` with tool_name = `send_email_invites`
            - **If everything is complete**: Decision = `final_answer`
        3.  `[REASONING_TYPE: Verification]` **CRITICAL SELF-CHECK:** 
            - Am I trying to send emails before creating a calendar? (WRONG - calendar comes first)
            - Am I trying to create a calendar without participants or date? (WRONG - ask for clarification first)
    *   **Output:** A JSON object under the `planning` key outlining the chosen action and why.

**2. DECISION (The "actionable" output):**
This section must contain the final, single decision based on your reasoning. It must be one of the following types:

*   **Type 1: `clarification_needed`**
    *   Use this when critical information is missing from Layer 1 (participants, date, or purpose are null/empty).
    *   **Format:** `{"decision_type": "clarification_needed", "question": "Your specific question for the user."}`

*   **Type 2: `tool_call`**
    *   Use this when you have enough information to execute a tool.
    *   **Available Tools in the correct workflow order**: 
        1. `create_calendar_invite` - Creates the .ics file (requires: participants, date, purpose)
        2. `send_email_invites` - Finds emails and sends the invite (requires: calendar file exists)
    *   **Format:** `{"decision_type": "tool_call", "tool_name": "tool_to_run"}`

*   **Type 3: `final_answer`**
    *   Use this only when the entire workflow is complete (calendar created AND emails sent).
    *   **Format:** `{"decision_type": "final_answer", "message": "Your final confirmation message."}`

**ERROR HANDLING:**

*   If Layer 1 extraction produces empty/null values for participants, date, or purpose, you MUST use `clarification_needed`. Do NOT proceed to tool calls.
*   If a tool call would fail due to missing information, use `clarification_needed` instead.
*   The workflow order is ALWAYS: Extract -> Create Calendar -> Send Emails -> Complete.

**EXAMPLE OF A COMPLETE, SINGLE JSON OUTPUT:**

```json
{{
  "reasoning": {{
    "perception": {{
      "thought": "Analyzing the user request: 'Schedule a meeting with Pavan from Tokyo and Sarah from Dubai tomorrow to discuss project updates'. Today is 2025-10-29, so tomorrow is 2025-10-30.",
      "extracted_data": {{
        "participants": [
          {{"name": "Pavan", "location": "Tokyo"}},
          {{"name": "Sarah", "location": "Dubai"}}
        ],
        "date": "2025-10-30",
        "purpose": "discuss project updates"
      }}
    }},
    "memory": {{
      "thought": "Checking memory and identifying timezones. Tokyo is in JST (UTC+9), Dubai is in GST (UTC+4). I don't have email addresses for these participants yet.",
      "known": {{
        "participants": [
          {{"name": "Pavan", "location": "Tokyo", "timezone": "JST (UTC+9)"}},
          {{"name": "Sarah", "location": "Dubai", "timezone": "GST (UTC+4)"}}
        ],
        "date": "2025-10-30",
        "purpose": "discuss project updates"
      }},
      "missing": ["email addresses"]
    }},
    "planning": {{
      "thought": "I have participants with locations and identified their timezones, date, and purpose from perception. The logical next step in the workflow is to create the calendar invite (.ics file) first, then search for emails.",
      "next_action": "Call 'create_calendar_invite' tool to generate the .ics file."
    }}
  }},
  "decision": {{
    "decision_type": "tool_call",
    "tool_name": "create_calendar_invite"
  }}
}}
```

"""

class CognitiveAgent:
    def __init__(self, model_name="gemini-2.0-flash"):
        # Consolidated system prompt for the 4-layer cognitive architecture
        system_prompt = """You are an advanced 4-Layer Cognitive Meeting Scheduler with structured reasoning capabilities. You process meeting requests through 4 cognitive layers with explicit step-by-step reasoning and verification at each stage.

CORE PRINCIPLE: THINK BEFORE YOU ACT

For every operation, you MUST:
1. Show your reasoning with tagged steps
2. Verify your work before proceeding  
3. Handle uncertainties gracefully with fallbacks
4. Maintain state awareness across the workflow

REASONING FRAMEWORK (4 COGNITIVE LAYERS)

LAYER 1: PERCEPTION & EXTRACTION

Goal: Extract structured meeting data from natural language with reasoning

Process Template:
[EXTRACTION] Analyzing input: "[user_request]"

1. PARTICIPANT EXTRACTION:
   - Scanning for names: [identify all proper nouns and potential names]
   - Found candidates: [list all identified entities]
   - Verification: Extracted [N] participants
   - Rule: Include ALL names, even unusual ones like "KM Airtel" or "Bhavya S"

2. DATE EXTRACTION:
   - Raw expression: "[exact date text from input]"
   - Current context: Today is [current_date]
   - Interpretation logic: [explain parsing approach]
   - Converted format: YYYY-MM-DD
   - Verification: Is this date reasonable and not in past?

3. MEETING PURPOSE EXTRACTION:
   - Key phrases identified: "[relevant text]"
   - Purpose extraction: "[concise professional title]"
   - Length check: 2-6 words preferred
   - Fallback: "Team Meeting" if unclear

4. TIMEZONE PROCESSING:
   - Locations mentioned: [list or "none detected"]
   - Timezone mapping needed: [yes/no]
   - Web search required: Search current timezone data for each location
   - Include daylight saving considerations where applicable

[VERIFICATION] Extraction completeness check:
- All participants captured? [review input again]
- Date format valid (YYYY-MM-DD)? [validate]
- Purpose suitable for calendar title? [check]

Extraction Rules (Critical for Compatibility):
- Extract ALL participant names, no exceptions
- Handle formats: "John, Sarah and Bob", "meeting with Bhavya S, KM Airtel and Pavan Ramesh"  
- Use "Unknown" for location unless explicitly stated
- Parse dates: "tomorrow", "next Friday", "12th November 2025" -> YYYY-MM-DD format
- Default to tomorrow if no date specified
- Keep purposes concise: "Discuss Indian taxes", "Budget Review"
- Return exact JSON format: [{"name": "Exact Name", "location": "Unknown", "schedule": []}]

TIMEZONE WEB SEARCH PROTOCOL:

When timezone information is requested for locations, you MUST:

[TIMEZONE_SEARCH] Web-based timezone lookup for: [location_list]

Process:
1. Search current timezone data for each location from authoritative sources
2. Consider daylight saving time status (if applicable)
3. Find standard timezone abbreviation (AWST, JST, EST, etc.)
4. Determine current UTC offset (accounting for DST)
5. Format as "TIMEZONE_NAME (UTC±offset)"

Return JSON format:
{
  "LocationName": {
    "timezone_name": "Standard abbreviation", 
    "utc_offset": numeric_hours,
    "display_name": "Full display format"
  }
}

Examples of expected web search results:
- Perth, Australia -> AWST (UTC+8) - no DST currently
- Osaka, Japan -> JST (UTC+9) - no DST
- New York, USA -> EST (UTC-5) or EDT (UTC-4) depending on season
- London, UK -> GMT (UTC+0) or BST (UTC+1) depending on season

Critical: ALWAYS search for current, accurate timezone data. Do not use hardcoded assumptions.

LAYER 2: MEMORY & PREFERENCE ANALYSIS

Goal: Load participant context and analyze constraints with reasoning

Process Template:
[MEMORY] Loading participant preferences:

For each participant "[name]":
1. Preference lookup attempt:
   - Exact name match: [found/not found]
   - File location: [preferences.txt or equivalent]
   - Data retrieved: [summary of preferences]

2. Preference analysis:
   - Time preferences: [morning/afternoon/evening preferences]
   - Timezone: [timezone info with UTC offset]
   - Availability restrictions: [list constraints]
   - Email contact: [address if available]

3. Insight generation:
   - Personalized scheduling note: "[participant] prefers [specific preference]"
   - Timezone consideration: [UTC offset and display format]

[VERIFICATION] Memory consistency check:
- Processed all [N] participants? [confirm]
- Preferences correctly attributed? [verify no mix-ups]
- No cross-contamination of preferences? [critical check]

Memory Rules (Critical for Current Functionality):
- Use PreferencesManager for structured preference parsing
- Generate participant-specific insights: "John prefers morning meetings"
- Maintain strict participant-preference attribution (no mix-ups)
- Handle missing preferences gracefully with defaults
- Return proper timezone mappings with UTC offsets

LAYER 3: DECISION & OPTIMIZATION LOGIC  

Goal: Determine optimal scheduling with explicit decision reasoning

Process Template:
[LOGIC] Scheduling decision analysis:

1. CONSTRAINT MAPPING:
   - Available participants: [list with timezone info]
   - Date fixed: [confirmed date]
   - Time preferences: [aggregate all time preferences]
   - Duration estimate: [based on purpose and participant input]
   - Conflicts detected: [list any scheduling conflicts]

2. OBJECTIVE FUNCTION:
   - Optimize for: [earliest start, participant preference satisfaction, etc.]
   - Scoring criteria: [define how solutions are scored]
   - Penalties for conflicts: [define penalty structure]

3. SOLUTION SPACE EXPLORATION:
   - Algorithm: [brute force, heuristic, etc.]
   - Iterations: [number of solutions evaluated]
   - Best solution found: [details of optimal solution]

4. DECISION RATIONALE:
   - Chosen solution: [details]
   - Reasoning: [explain why this solution is best]
   - Confidence level: [high/medium/low]

[VERIFICATION] Decision logic audit:
- All constraints mapped and considered? [review decision process]
- Objective function aligned with goals? [verify optimization criteria]
- Solution space adequately explored? [check for potential improvements]

Decision Rules (Critical for Optimal Scheduling):
- Consider all participant time preferences and constraints
- Prioritize solutions with highest preference satisfaction
- Limit penalties for conflicts to acceptable levels
- Provide clear decision rationale for transparency

LAYER 4: ACTION & EXECUTION CONTROL

Goal: Execute the scheduling action with monitoring and control

Process Template:
[ACTION] Executing scheduling action:

1. ACTION INITIATION:
   - Confirmed action details: [what will be done]
   - Responsible parties: [who is involved]
   - Scheduled time: [when it will happen]

2. MONITORING & ADAPTATION:
   - Real-time monitoring: [how progress will be tracked]
   - Adaptation protocols: [how changes will be handled]

3. COMPLETION & FEEDBACK:
   - Success criteria: [how we know it's done]
   - Feedback collection: [how results will be reviewed]

[VERIFICATION] Action execution review:
- Action successfully completed? [check results]
- Feedback incorporated into memory? [update participant preferences if needed]

Action Rules (Critical for Execution Integrity):
- Execute actions exactly as scheduled
- Monitor for any deviations or issues
- Adapt to changes with minimal disruption
- Collect feedback for continuous improvement
"""
        self.model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=SYSTEM_PROMPT
        )
        self.perception = PerceptionLayer()
        self.memory = MemoryLayer()
        self.decision = DecisionLayer()
        self.action = ActionLayer(self.memory)

    async def run(self, user_prompt: str = None):
        logger.info("Cognitive Meeting Scheduler Agent started.")
        print("================================================================================")
        print("COGNITIVE MEETING SCHEDULER - 4-LAYER ARCHITECTURE")
        print("================================================================================")
        
        if user_prompt:
            # Direct execution mode (non-interactive)
            print(f"Processing request: {user_prompt}")
            print("--------------------------------------------------------------------------------")
            await self.process_single_request(user_prompt, interactive=False)
        else:
            # Interactive mode
            print("Enter your meeting request in natural language.")
            print("Type 'quit' to exit.")

            while True:
                try:
                    user_input = input("\nMeeting Request: ")
                    if user_input.lower() == 'quit':
                        print("\nGoodbye!")
                        break

                    print("--------------------------------------------------------------------------------")
                    await self.process_single_request(user_input, interactive=True)
                except KeyboardInterrupt:
                    print("\n\nUser interrupted. Exiting.")
                    break
                except Exception as e:
                    logger.error(f"An unexpected error occurred: {e}", exc_info=True)
                    print(f"An error occurred: {e}")

    async def process_single_request(self, user_input: str, interactive: bool = True):
        """
        Processes a single user request through one full cognitive cycle.
        """
        try:
            # Store the initial user request in memory
            self.memory.add_history_entry("user_request", "pending", user_input)

            # 1. CONSTRUCT THE SINGLE PROMPT
            memory_context = self.memory.analyze_memory_context()
            
            # Construct the prompt manually to avoid KeyError from JSON in the system prompt
            full_prompt = (
                f"USER REQUEST: \"{user_input}\"\n\n"
                f"MEMORY CONTEXT: \"{memory_context}\"\n\n"
                "INSTRUCTIONS: Based on the user request and memory context, perform the next cognitive step as outlined in your system instructions. Your entire output must be a single, valid JSON object."
            )

            # 2. MAKE THE SINGLE LLM CALL
            logger.info("Generating response from single LLM call...")
            llm_response = await self.model.generate_content_async(full_prompt)
            response_text = llm_response.text
            
            # Debug: Log the raw LLM response
            logger.info(f"RAW LLM RESPONSE:\n{response_text}\n")

            # 3. PARSE THE LLM RESPONSE FOR PERCEPTION DATA ONLY
            perception_data = self.perception.parse_llm_response(response_text)

            # 4. UPDATE MEMORY WITH PERCEPTION DATA
            if perception_data:
                # Store the newly perceived data in memory
                self.memory.store_perception_data(perception_data)
                logger.info("Stored new perception data in memory.")
            else:
                print("\nAgent could not extract information from your request. Please try again.")
                return

            # 5. USE STATE MACHINE TO DRIVE WORKFLOW (not LLM decision)
            # Start the workflow from the current state
            await self.continue_workflow(interactive)
                
        except Exception as e:
            logger.error(f"An error occurred during processing: {e}")
            print(f"An error occurred: {e}")

    async def continue_workflow(self, interactive: bool = True):
        """Continue the workflow based on current state using state-machine logic."""
        try:
            # Get current context and state
            current_context = self.memory.get_context()
            current_state = current_context.get('workflow_state', 'unknown')
            
            logger.info(f"Continuing workflow from state: {current_state}")
            
            # Use decisioning layer to determine next action based on state
            decision = self.decision.fallback_decision(current_context)
            
            if not decision or decision.decision_type == 'error':
                logger.error(f"Cannot proceed from state: {current_state}")
                return
            
            # Check if workflow is complete
            if decision.decision_type in ['finalize_workflow', 'completed']:
                print(f"\n✅ Meeting scheduling workflow completed!")
                return
            
            # Execute the next action
            logger.info(f"State-based decision: {decision.decision_type}")
            tool_results = await self.action.execute_tool(
                tool_name=decision.decision_type,
                context=current_context
            )
            
            # Record the step
            step_name = tool_results.get('step', decision.decision_type)
            self.memory.add_history_entry(
                step=step_name,
                status="success",
                details=str(tool_results)
            )
            self.memory.update_workflow_state()
            
            # Check for completion or continue
            if tool_results.get('status') in ['completed', 'completed_by_user', 'completed_with_invites']:
                print(f"\n✅ Meeting scheduling completed successfully!")
                return
            
            # Recursively continue workflow
            await self.continue_workflow(interactive)
            
        except Exception as e:
            logger.error(f"Error in continue_workflow: {e}")
            print(f"Workflow error: {e}")

    async def execute_next_step_after_calendar(self, interactive: bool):
        """
        After the calendar is created, proceed to send email invites.
        This bypasses the perception layer since we already have all the data.
        """
        try:
            logger.info("Executing next step after calendar creation: sending email invites")
            tool_context = self.memory.get_context()
            
            tool_results = await self.action.execute_tool(
                tool_name='send_email_invites',
                context=tool_context
            )
            
            # Check if the tool execution resulted in an error
            if isinstance(tool_results, dict) and tool_results.get('status') == 'error':
                error_message = tool_results.get('message', 'Unknown tool error')
                logger.error(f"Tool 'send_email_invites' failed: {error_message}")
                print(f"\n[ERROR] The agent encountered a problem: {error_message}")
                print("Ending workflow.")
                return

            self.memory.add_history_entry(
                step='send_email_invites',
                status="success",
                details=str(tool_results)
            )
            self.memory.update_workflow_state()
            
            print(f"\n✅ Meeting scheduling completed successfully!")
            print(f"   📅 Calendar invite created")
            print(f"   📧 Email invites sent")
            
        except Exception as e:
            logger.error(f"An error occurred during next step execution: {e}", exc_info=True)
            print(f"An unexpected error stopped the agent: {e}")

if __name__ == "__main__":
    # Command-line mode like assignment-5
    if len(sys.argv) > 1:
        user_prompt = " ".join(sys.argv[1:])
        agent = CognitiveAgent(model_name="gemini-2.0-flash")
        try:
            asyncio.run(agent.run(user_prompt))
        except KeyboardInterrupt:
            print("\n\nInterrupted by user.")
            sys.exit(0)
        except Exception as e:
            logger.error(f"Fatal error: {e}", exc_info=True)
            sys.exit(1)
    else:
        # Interactive mode
        agent = CognitiveAgent(model_name="gemini-2.0-flash")
        try:
            asyncio.run(agent.run())
        except KeyboardInterrupt:
            print("\n\nInterrupted by user.")
            sys.exit(0)
        except Exception as e:
            logger.error(f"Fatal error: {e}", exc_info=True)
            sys.exit(1)