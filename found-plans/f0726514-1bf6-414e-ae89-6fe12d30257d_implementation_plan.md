# Implement Microsoft Teams Call Transfer

This plan outlines the steps to add functionality for transferring calls to a Microsoft Teams user when specific keywords are detected in the user's speech.

## User Review Required

> [!IMPORTANT]
> Ensure the `azure-communication-callautomation` package is installed and compatible with the code changes.
> The hardcoded Teams User ID `fc4ccb5f-8046-4812-803f-6c344a5d1560` should eventually be replaced with a configuration or dynamic lookup.

## Proposed Changes

### Server

#### [MODIFY] [server.py](file:///c:/Users/jerem/call-center-voice-agent-accelerator/server/server.py)

- In `acs_ws` route:
  - Extract `correlationId` from `websocket.args`.
  - Retrieve `call_connection_id` from `acs_handler.active_calls` using `correlationId`.
  - Initialize `ACSMediaHandler` with `call_connection_id`.

### ACS Event Handler

#### [MODIFY] [acs_event_handler.py](file:///c:/Users/jerem/call-center-voice-agent-accelerator/server/app/handler/acs_event_handler.py)

- Update `__init__` to initialize `self.active_calls = {}`.
- In `process_incoming_call`:
  - Extract `correlationId` from `event.data`.
  - Append `?correlationId=<correlationId>` to `websocket_url`.
  - After `answer_call`, store `correlationId` -> `call_connection_id` mapping in `self.active_calls`.

### ACS Media Handler

#### [MODIFY] [acs_media_handler.py](file:///c:/Users/jerem/call-center-voice-agent-accelerator/server/app/handler/acs_media_handler.py)

- Add imports: `from azure.communication.callautomation import MicrosoftTeamsUserIdentifier`, `CallAutomationClient`.
- Update `__init__` to accept `call_connection_id`.
- Initialize `self.acs_client` and `self.call_connection_id`.
- Implement `transfer_to_teams(self, teams_user_id)` method using `self.acs_client.get_call_connection(id).transfer_call_to_participant(...)`.
- Update `handle_conversation_item_input_audio_transcription_completed` (or equivalent location from user snippet) to call `transfer_to_teams` when keywords are detected.

## Verification Plan

### Manual Verification

- Review code to ensure `call_connection` is properly initialized and accessible.
- Check logic for keyword detection.
