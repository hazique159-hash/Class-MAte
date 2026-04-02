# Video Call Feature Guide

## Overview
The video call feature allows teachers and students to initiate and join video calls within a class meeting room.

## How It Works

### For Teachers (Call Initiator)
1. Navigate to the Meeting Room for a course (e.g., `/meeting/AI501-qgjjlusp`)
2. Stay on the "Video Call" tab
3. Click the **"Call Student"** button
4. You'll see "Calling Student..." with a loading spinner
5. The system will wait for the student to accept the call
6. Once accepted, the video call will start and you'll see:
   - Your video in a smaller box (bottom right)
   - Student's video in the main area
   - Call controls: Mute/Unmute (🔊), Turn Video On/Off (📷), End Call (✕)
   - Call duration timer

### For Students (Call Receiver)
1. Navigate to the same Meeting Room
2. Stay on the "Video Call" tab
3. When the teacher initiates a call, you'll see:
   - "Incoming Call" notification
   - Teacher's name/ID displayed
   - **"Join Call"** button
   - **"Decline"** button
4. Click **"Join Call"** to accept and start the video
5. Once joined, you'll see the same video interface as the teacher:
   - Teacher's video in the main area
   - Your video in a smaller box (bottom right)
   - Call controls and timer

## Video Call Flow Diagram

```
Teacher Side              Student Side
-----------               -----------
1. Click "Call Student"   
   ↓
2. "Calling..." state     1. Polling for incoming calls
                             ↓
                          2. Receives "Incoming Call" notification
                             ↓
                          3. Sees "Join Call" button
                             ↓
                          4. Clicks "Join Call"
                             ↓
3. Accepts call           
   ↓                      
4. Peer connection        5. Peer connection established
   established
   ↓                      ↓
5. Active call state      6. Active call state
   ↓                      ↓
6. Video/Audio streams    7. Video/Audio streams
   connected              connected
   ↓                      ↓
   Both can see each other and communicate
   ↓
7. Either clicks "End Call"
   ↓
Call terminates
```

## Technical Details

### Database Tables Used
- **video_calls**: Stores call records with status, initiator/receiver info, timestamps
- **call_participants**: Tracks participants in each call

### API Endpoints
- `POST /api/video-call/initiate` - Start a new call
- `GET /api/video-call/pending/<user_id>/<user_type>` - Get pending incoming calls (polled every 2 seconds)
- `PUT /api/video-call/<call_id>/accept` - Accept an incoming call
- `PUT /api/video-call/<call_id>/decline` - Decline a call
- `PUT /api/video-call/<call_id>/end` - End an active call
- `GET /api/video-call/<call_id>` - Get call status (polled every 1 second while calling)
- `GET /api/video-call/history/<user_id>/<user_type>` - Get call history

### WebRTC Implementation
- Uses **simple-peer** library for WebRTC connections
- STUN servers for NAT traversal:
  - `stun:stun.l.google.com:19302`
  - `stun:stun1.l.google.com:19302`
- Supports both audio and video streams
- Automatic connection state monitoring

### Polling Intervals
- **Pending calls**: Checked every 2 seconds (so student detects incoming call within 2 seconds)
- **Call status**: Checked every 1 second (while "calling" state, waiting for acceptance)

## Features

### Call Controls
- **🔊 Mute/Unmute Audio** - Toggle microphone during call
- **📷 Video Toggle** - Turn camera on/off during call
- **✕ End Call** - Terminate the call
- **Call Timer** - Shows duration in MM:SS format

### Call States
1. **Idle** - Waiting to make a call or showing "Ready to Call" button
2. **Calling** - Initiator waiting for receiver to accept
3. **Incoming Call** - Receiver sees incoming call notification with Join/Decline buttons
4. **Active** - Both parties are in the call with video/audio
5. **Ended** - Call has finished, shows duration and "Make Another Call" button

## Troubleshooting

### Call Not Appearing on Student Side
- Check that student's browser is on the same meeting room page
- Verify polling is working (check browser console for "📞 Pending call received" logs)
- Ensure both users have their meeting IDs matching

### No Video/Audio
- Check browser permissions for camera and microphone
- Ensure firewall allows WebRTC connections
- Check that STUN servers are reachable
- Look for error messages in browser console

### Call Ends Immediately
- Check internet connection stability
- Verify WebRTC connection state in console logs
- May indicate NAT/firewall issues preventing P2P connection

### Logging
The following logs appear in browser console:
- `📞 Initiating call...` - When teacher clicks "Call"
- `✅ Call initiated successfully` - Call created in database
- `📞 Pending call received` - Student receives incoming call notification
- Connection state logs when establishing WebRTC connection

## Current Limitations
- Only 1-to-1 calls (teacher to one student at a time)
- WebRTC requires P2P connectivity (may fail behind certain proxies)
- No recording feature
- No screen sharing
- No call waiting/queuing for multiple students

## Future Enhancements
- Group video calls (multiple students)
- Call recording
- Screen sharing
- Call recording with transcription
- Virtual backgrounds
- Improved ICE candidate handling
- Call statistics (bitrate, latency, etc.)
