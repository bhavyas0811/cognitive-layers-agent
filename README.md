# 🧠 Cognitive Layers Meeting Scheduler Agent

An advanced AI agent that uses a 4-layer cognitive architecture with enhanced web-based intelligence to intelligently schedule meetings. The agent processes natural language meeting requests through distinct cognitive layers, providing transparent reasoning, real-time web search capabilities, and reliable execution.

## 🎯 Purpose

This agent automates the complex process of meeting scheduling by:
- **Understanding** natural language meeting requests with multiple participants and locations
- **Web-Searching** current timezone information for accurate global scheduling
- **Analyzing** participant preferences and real-time timezone constraints  
- **Reasoning** through optimal scheduling decisions with explicit step-by-step logic
- **Executing** calendar creation and professional email invitations with Gmail integration

The agent is designed for modern global teams requiring intelligent, reliable meeting coordination across multiple participants, timezones, and business contexts with transparent AI reasoning.

## ✨ Functional Features

### Core Meeting Scheduling Capabilities
- **Advanced Participant Extraction**: Identifies all participants from natural language, including unusual names and global locations
- **Intelligent Date Parsing**: Handles various date formats ("tomorrow", "Dec 8th 2025", "next Friday") with precise YYYY-MM-DD conversion
- **Meeting Purpose Detection**: Extracts meaningful meeting titles from context (e.g., "Discuss Indian Taxes")
- **Web-Based Timezone Intelligence**: Real-time timezone lookup with daylight saving considerations for any global location
- **Smart Location Processing**: Handles locations like "Netherlands", "Osaka", "Perth" with automatic timezone resolution
- **Preference Integration**: Loads and respects individual participant scheduling preferences with smart attribution
- **Professional Calendar Generation**: Creates RFC-compliant .ics calendar files with proper timezone handling
- **Gmail API Integration**: Sends polished meeting invitations with participant-specific timezone displays
- **Intelligent Conflict Resolution**: Multi-factor decision making with confidence scoring and fallback strategies

### User Experience Features
- **Interactive Processing**: Real-time feedback during 4-layer cognitive processing cycles
- **Transparent Reasoning**: Shows detailed step-by-step thinking with [EXTRACTION], [MEMORY], [LOGIC], [ACTION] tags
- **Web Search Transparency**: Displays timezone web search process and results for user confidence
- **Robust Error Handling**: Graceful fallbacks for API quotas, network issues, and edge cases
- **Global Multi-Timezone Display**: Shows meeting times in all participant timezones with proper abbreviations (AWST, JST, CET, etc.)
- **Professional Output**: Generates business-appropriate emails and calendar entries with timezone awareness
- **Confidence Scoring**: Provides confidence levels (high/medium/low) for extraction accuracy
- **Workflow State Tracking**: Clear visibility into processing stages with completion percentages

## 🔧 Technical Features

### 4-Layer Cognitive Architecture
```
Layer 1: PERCEPTION    - Data extraction from natural language
Layer 2: MEMORY        - Context management and preference storage  
Layer 3: DECISION      - Logic and optimization reasoning
Layer 4: ACTION        - Execution of scheduling operations
```

### Core Technologies
- **Python 3.8+**: Modern Python with asyncio support for concurrent processing
- **Google Gemini 2.0 Flash**: Advanced LLM with web search capabilities for real-time data
- **Enhanced System Prompt Architecture**: Single comprehensive system instruction for consistent reasoning
- **Pydantic Models**: Type-safe data validation and serialization with structured outputs
- **Gmail API**: Professional email integration with OAuth2 security
- **Web-Based Intelligence**: Real-time timezone and location data fetching
- **Asyncio**: Asynchronous processing for responsive multi-layer execution

### Data Management
- **Pydantic Models**: 
  - `PerceptionOutput`: Structured extraction results
  - `DecisionOutput`: Decision logic and rationale  
  - `Participant`: Participant data with preferences
- **PreferencesManager**: Structured preference parsing and attribution
- **Memory Context**: Persistent workflow state and history tracking

### Logging & Monitoring  
- **Color-Coded Logging**: Visual distinction between cognitive layers
- **Professional Logging Levels**: INFO, WARNING, ERROR with context
- **Workflow State Tracking**: Clear visibility into processing stages
- **Error Attribution**: Layer-specific error reporting and handling

### Integration Capabilities
- **Gmail API Integration**: OAuth2 authentication for secure email access
- **Calendar Standards**: RFC-compliant .ics file generation
- **Environment Configuration**: Secure API key management via .env files
- **Cross-Platform Support**: Windows, macOS, and Linux compatibility

## 🧩 System Architecture

### Enhanced System Prompt Architecture
The agent uses a comprehensive single system instruction that provides structured reasoning across all layers:

```
You are an advanced 4-Layer Cognitive Meeting Scheduler. Your goal is to process user requests by thinking and reasoning in a structured, step-by-step manner.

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
```

### Workflow State Machine
1. **perception_active**: Extracting participants, dates, and purpose
2. **memory_loading**: Loading preferences and generating insights  
3. **decision_making**: Analyzing constraints and optimization
4. **action_ready**: Prepared for calendar/email generation
5. **executing**: Performing file creation and email operations
6. **completed**: Workflow finished successfully

## 📋 Prerequisites

### Required Software
- **Python 3.8+** with pip package manager
- **Google Cloud Project** with Gemini API access
- **Gmail Account** with API access enabled (for email features)

### Required API Keys & Credentials
- **GEMINI_API_KEY**: Google Gemini API access token
- **credentials.json**: Gmail API OAuth2 credentials file
- **token.json**: Gmail API refresh token (generated on first run)

### Python Dependencies  
```bash
# Core dependencies (install via pip)
google-generativeai>=0.3.0    # Gemini 2.0 Flash API with web search
google-auth>=2.0.0            # Google authentication 
google-auth-oauthlib>=1.0.0   # OAuth2 flow for Gmail
google-auth-httplib2>=0.2.0   # HTTP library for Google APIs
google-api-python-client>=2.0.0  # Gmail API client
pydantic>=2.0.0               # Type-safe data models
python-dotenv>=1.0.0          # Environment variable management
```

## 🚀 Setup Instructions

### 1. Environment Setup
```bash
# Clone or download the project
cd cognitive-layers-agent

# Install Python dependencies
pip install google-generativeai google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client pydantic python-dotenv

# Create environment file
echo "GEMINI_API_KEY=your_gemini_api_key_here" > .env
```

### 2. Google API Configuration
```bash
# 1. Go to Google Cloud Console (https://console.cloud.google.com)
# 2. Create a new project or select existing project
# 3. Enable Gmail API for email integration
# 4. Enable Gemini API for AI reasoning and web search
# 5. Create OAuth2 credentials for Gmail API (Desktop Application)
# 6. Download credentials.json file to project directory
# 7. Get Gemini API key from Google AI Studio (https://ai.google.dev)  
# 8. Add GEMINI_API_KEY=your_key_here to .env file
```

### 3. Participant Preferences (Optional)
Create `preferences.txt` file with participant scheduling preferences:
```
Bhavya S - bhavya@example.com, IST timezone, prefers afternoon meetings
Pavan Ramesh - pavan@example.com, IST timezone, available 9 AM to 6 PM
```

## 🧪 Testing the Agent

### Basic Test Command
```bash
# Interactive mode
python agent.py

# Pipeline mode with sample input
echo "Schedule a meeting with Bhavya S and Pavan Ramesh to discuss Indian taxes on 12th November 2025" | python agent.py
```

### Sample User Inputs

#### Test Case 1: Global Multi-Timezone Meeting
```
Input: "Schedule a meeting with Pavan Ramesh from Netherlands and Bhavya S from Osaka to discuss Indian taxes on Dec 8th 2025"

Expected Output:
- Participants: Pavan Ramesh (Netherlands), Bhavya S (Osaka)
- Date: 2025-12-08 (correctly parsed from "Dec 8th 2025")
- Purpose: Discuss Indian Taxes  
- Web-based timezone lookup: CET (UTC+1) for Netherlands, JST (UTC+9) for Osaka
- Multi-timezone display with proper abbreviations
```

#### Test Case 2: Date Format Parsing
```  
Input: "Set up a call with the development team on December 15th to review project status"

Expected Output:
- Participants: Development team (context-based extraction)
- Date: 2025-12-15 (parsed from "December 15th")
- Purpose: Review Project Status
- Professional calendar generation with timezone accuracy
```

#### Test Case 3: Complex Reasoning with Preferences
```
Input: "Schedule a meeting with Bhavya S and Pavan Ramesh to discuss quarterly results tomorrow"

Expected Output:
- Participants: Bhavya S, Pavan Ramesh (with preference lookup)
- Date: 2025-10-29 (tomorrow with context awareness)
- Purpose: Discuss Quarterly Results
- Preference-based time optimization with confidence scoring
- Professional Gmail invitations with timezone considerations
```

### Expected Workflow Output
```
🧠 COGNITIVE LAYERS MEETING SCHEDULER
======================================================================
Architecture: 4-Layer Cognitive System
• Layer 1: Perception (Data Extraction)  
• Layer 2: Memory (Context Management)
• Layer 3: Decision (Action Selection)
• Layer 4: Action (Execution)

📝 Enter your meeting request: [INFO] MAIN: 🎯 Processing: Schedule a meeting with Pavan Ramesh from Netherlands and Bhavya S from Osaka to discuss Indian taxes on Dec 8th 2025

[INFO] MAIN: 🔄 Cognitive cycle 1
[INFO] COGNITIVE.PERCEPTION: Extracting participants and date from request

[EXTRACTION] Analyzing input: "Schedule a meeting with Pavan Ramesh from Netherlands and Bhavya S from Osaka to discuss Indian taxes on Dec 8th 2025"

1. PARTICIPANT EXTRACTION:
   - Scanning for names: "Pavan Ramesh", "Bhavya S"
   - Found candidates: ["Pavan Ramesh", "Bhavya S"]
   - Verification: Extracted 2 participants
   - Rule: Include ALL names, even unusual ones

2. DATE EXTRACTION:
   - Raw expression: "Dec 8th 2025"
   - Current context: Today is 2025-10-28
   - Interpretation logic: Parsing "Dec 8th 2025" to YYYY-MM-DD format
   - Converted format: 2025-12-08
   - Verification: Date is in future and valid

4. TIMEZONE PROCESSING:
   - Locations mentioned: Netherlands, Osaka
   - Timezone mapping needed: yes  
   - Web search required: Search current timezone data for Netherlands and Osaka
   - Include daylight saving considerations where applicable

[VERIFICATION] Extraction completeness check:
- All participants captured? Yes
- Date format valid (YYYY-MM-DD)? Yes  
- Purpose suitable for calendar title? Yes

[INFO] COGNITIVE.PERCEPTION: Fetching timezone info from web for locations: ['Netherlands', 'Osaka']
[INFO] COGNITIVE.PERCEPTION: Successfully parsed timezone map: {'Netherlands': {...}, 'Osaka': {...}}

======================================================================
MEETING SCHEDULING RESULTS - COGNITIVE ANALYSIS COMPLETE
======================================================================
📅 Date: Monday, December 08, 2025
👥 Participants (2):
   1. Pavan Ramesh (Netherlands) - CET (UTC+1)
   2. Bhavya S (Osaka) - JST (UTC+9)

🎯 Top 5 Recommended Time Slots (Multi-Timezone):
   1. Meeting Time Slot ✅:
      • 2025-12-08 09:00 UTC - 2025-12-08 10:00 UTC
      • 2025-12-08 10:00 AM CET - 2025-12-08 11:00 AM CET (Pavan Ramesh) ✅
      • 2025-12-08 06:00 PM JST - 2025-12-08 07:00 PM JST (Bhavya S) ✅

🎯 FINAL RESULT:
   • Processing completed in 4 cognitive cycles
   • All 4 layers executed successfully
   • Web-based timezone data successfully retrieved
   • Professional calendar file generated: meeting_20251208_0900.ics
```

## 📁 File Structure

```
cognitive-layers-agent/
├── .env                  # Environment variables (GEMINI_API_KEY)
├── .gitignore           # Git ignore rules for security and cleanliness
├── agent.py              # Main orchestrator with comprehensive system prompt
├── perception.py         # Layer 1: Data extraction with web-based timezone search
├── memory.py             # Layer 2: Context management and preference attribution  
├── decisioning.py        # Layer 3: Decision logic with confidence scoring
├── action.py             # Layer 4: Calendar generation and Gmail integration
├── models.py             # Pydantic data models for type-safe operations
├── logger_config.py      # Professional color-coded logging system
├── gmail_service.py      # Gmail API service with OAuth2 authentication
├── preferences.txt       # Participant preferences and contact information
├── credentials.json      # Gmail API credentials (user-provided, git-ignored)
├── token.json            # Gmail OAuth tokens (auto-generated, git-ignored)
├── pyproject.toml        # Python project configuration
└── README.md             # Complete documentation (this file)
```

## 🔍 Troubleshooting

### Common Issues & Solutions

**Issue**: `GEMINI_API_KEY environment variable is required`
- **Solution**: Create `.env` file with `GEMINI_API_KEY=your_actual_key_here`
- **Verification**: Check Google AI Studio (https://ai.google.dev) for valid API key

**Issue**: `429 You exceeded your current quota` (Gemini API)
- **Solution**: Gemini has 200 requests/day limit on free tier - wait for quota reset or upgrade
- **Workaround**: System has fallback logic for timezone mapping when quota exceeded

**Issue**: Gmail authentication errors or missing `credentials.json`
- **Solution**: Download OAuth2 credentials from Google Cloud Console → APIs & Services → Credentials
- **Verification**: Ensure Gmail API is enabled in your Google Cloud Project

**Issue**: `Error extracting participants: Expecting value: line 1 column 2`
- **Solution**: This indicates JSON parsing issues - the enhanced system prompt may provide verbose reasoning instead of clean JSON
- **Workaround**: System has regex-based JSON extraction as fallback

**Issue**: Date parsing showing today's date instead of specified date
- **Solution**: Enhanced system prompt now correctly handles "Dec 8th 2025" → "2025-12-08" conversion
- **Formats Supported**: "tomorrow", "December 15th", "12th November 2025", "2025-11-12"

**Issue**: Timezone showing as IST for all participants
- **Solution**: Ensure web-based timezone fetching is working - check logs for "Fetching timezone info from web"
- **Fallback**: System uses hardcoded mappings when web search fails (Perth→AWST, Osaka→JST, etc.)

### Debug Mode & Monitoring
The agent provides comprehensive logging with color-coded output:

- 🔵 **MAIN**: Agent initialization and workflow orchestration
- 🟢 **COGNITIVE.PERCEPTION**: Data extraction, web search, and timezone fetching
- 🔵 **COGNITIVE.MEMORY**: Context management and preference attribution
- 🟡 **COGNITIVE.DECISION**: Logic analysis and workflow state transitions
- 🟢 **COGNITIVE.ACTION**: Calendar generation and Gmail integration
- 🔴 **ERROR**: Issues requiring attention with specific layer attribution

**Key Debug Indicators:**
- `[INFO] COGNITIVE.PERCEPTION: Fetching timezone info from web for locations: [...]` - Web search active
- `[INFO] COGNITIVE.PERCEPTION: Successfully parsed timezone map: {...}` - Web data retrieved
- `[WARNING] COGNITIVE.PERCEPTION: LLM timezone fetch failed: ..., using fallback mappings` - Using hardcoded fallbacks
- `[ERROR] COGNITIVE.PERCEPTION: Error extracting participants: Expecting value: line 1 column 2` - JSON parsing issue

## 🚀 Recent Updates & Improvements

### Version 2.0 - Enhanced Web Intelligence (Latest)
- ✅ **Web-Based Timezone Fetching**: Real-time timezone lookup with DST considerations
- ✅ **Enhanced System Prompt Architecture**: Single comprehensive system instruction
- ✅ **Improved Date Parsing**: Accurate "Dec 8th 2025" → "2025-12-08" conversion
- ✅ **Robust JSON Extraction**: Handles verbose LLM responses with regex fallbacks
- ✅ **Global Location Support**: Handles Netherlands, Osaka, Perth with automatic timezone resolution
- ✅ **Professional Logging**: Color-coded, layer-specific logging with detailed debugging
- ✅ **Clean Project Structure**: Removed test files, added .gitignore, production-ready codebase

### Version 1.0 - Core Architecture
- ✅ **4-Layer Cognitive Architecture**: Perception → Memory → Decision → Action
- ✅ **Gmail API Integration**: Professional email invitations with OAuth2
- ✅ **Participant Preference System**: Structured preference parsing and attribution
- ✅ **Calendar Generation**: RFC-compliant .ics files with timezone accuracy

## 🤝 Contributing

This agent demonstrates advanced cognitive architecture patterns for modern AI systems. Key areas for future enhancement:

**Core Architecture:**
- Additional LLM providers (Claude, GPT-4) with system prompt compatibility
- Enhanced preference learning with ML-based optimization
- Multi-language support for global business contexts
- Advanced conflict resolution with game theory approaches

**Integration Capabilities:**
- Microsoft Outlook/Teams calendar integration
- Slack/Discord scheduling bot interfaces  
- Zoom/Google Meet automatic meeting room creation
- Enterprise calendar system APIs (Exchange, CalDAV)

**Intelligence Enhancements:**
- Meeting content summarization and follow-up tracking
- Predictive scheduling based on historical patterns
- Smart rescheduling for conflict resolution
- Cultural timezone and business hour awareness

## 📄 License

This project is part of the TSAI (The School of AI) cognitive agent development curriculum, showcasing production-ready AI architecture patterns for real-world business applications.

**Educational Purpose**: Demonstrates advanced cognitive reasoning, web-based intelligence, and professional software engineering practices in AI system development.

**Commercial Use**: Suitable for adaptation in business environments with proper API key management and security considerations.
