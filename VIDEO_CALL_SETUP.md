# Video Call Feature - Quick Setup & Testing Guide

## ✅ What's Been Implemented

### Backend (Flask)
- ✅ Video call API endpoints (initiate, accept, decline, end)
- ✅ Database tables for video calls and participants
- ✅ Call status tracking (pending → active → ended)
- ✅ Automatic polling endpoints for call updates

### Frontend (React)
- ✅ VideoCall component with full WebRTC support
- ✅ MeetingRoom component with video/chat tabs
- ✅ Incoming call notifications for receiver
- ✅ Call controls (mute/unmute, video on/off, end call)
- ✅ Call timer showing duration
- ✅ Proper user state management from localStorage

## 🚀 How to Test

### Prerequisites
1. **Backend Running** (on port 5000)
   ```
   cd src/ClassMate-Backend
   python app.py
   ```

2. **Frontend Running** (on port 5175)
   ```
   npm run dev
   ```

3. **Database** (PostgreSQL)
   - Ensure `video_calls` and `call_participants` tables exist
   - Backend creates them automatically on first run

### Testing Scenario

#### Setup Two Browser Windows/Tabs

**Window 1 (Teacher):**
1. Login as a teacher (or have `teacher` role in localStorage)
2. Navigate to: `http://localhost:5175/meeting/AI501-qgjjlusp`
3. Ensure "Video Call" tab is active
4. You should see "Ready to Call" with a blue button

**Window 2 (Student):**
1. Open another browser window/tab
2. Login as a student (or have `student` role in localStorage)
3. Navigate to: `http://localhost:5175/meeting/AI501-qgjjlusp`
4. Ensure "Video Call" tab is active
5. You should see "Ready to Call" state initially

#### Execute Call Flow

1. **Teacher clicks "Call Student"**
   - Should see "Calling..." spinner
   - Console shows: `📞 Initiating call...`
   - Console shows: `✅ Call initiated successfully`

2. **Within 2 seconds, Student should see "Incoming Call"**
   - Avatar with teacher's initial
   - "from [Teacher Name]"
   - Two buttons: "Join Call" and "Decline"
   - Console shows: `📞 Pending call received`

3. **Student clicks "Join Call"**
   - Both should transition to "Active Call" state
   - Camera/Microphone permissions may be requested
   - Grant permissions to enable video/audio

4. **Once Connected:**
   - Both see two video boxes (own video small, other large)
   - Call timer starts (MM:SS format)
   - Can use controls: 🔊 (mute) and 📷 (video toggle)

5. **Either party clicks ✕ (End Call)**
   - Shows "Call Ended" with total duration
   - "Make Another Call" button appears
   - Can start new call or return to idle state

## 📋 Testing Checklist

- [ ] Backend starts without errors
- [ ] Frontend loads without errors
- [ ] MeetingRoom component displays correctly
- [ ] Teacher can click "Call" button
- [ ] Student receives "Incoming Call" within 2 seconds
- [ ] Student sees "Join Call" button
- [ ] Student can click "Join Call"
- [ ] Both transition to active call state
- [ ] Video elements are present (even if no camera)
- [ ] Call timer increments correctly
- [ ] Call controls work (mute/unmute, video toggle)
- [ ] End call button terminates call properly
- [ ] Can make another call after first one ends

## 🔍 Debugging Tips

### Check Browser Console
1. Open Developer Tools (F12)
2. Go to Console tab
3. Look for logs with 📞 emoji
4. Check for error messages in red

### Check Network Activity
1. Open Developer Tools → Network tab
2. Look for API calls to `http://localhost:5000/api/video-call/*`
3. Verify status codes (201 for success, 200 for updates)
4. Check response bodies for errors

### Check Browser Permissions
1. Click camera icon in address bar
2. Ensure camera and microphone are allowed for localhost
3. If blocked, click "Always allow" or check site settings

### Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Student doesn't see incoming call | Check polling: should request `/api/video-call/pending` every 2 sec |
| Can't initiate call | Verify `currentUserId` and `currentUserType` are set in localStorage |
| No video/audio | Check browser permissions, STUN servers reachable, firewall settings |
| Call ends immediately | Check internet stability, WebRTC connection may be failing |
| "Cannot send message to yourself" | Ensure `currentUserId` ≠ `otherUserId` |

## 📝 Key Files

### Backend
- `src/ClassMate-Backend/videoCall.py` - All API endpoints
- `src/ClassMate-Backend/models.py` - VideoCall model, database operations
- `src/ClassMate-Backend/app.py` - Flask app setup with videoCall blueprint

### Frontend  
- `src/videoCall.jsx` - Main video call component with WebRTC
- `src/MeetingRoom.jsx` - Meeting room container, user state management
- `src/videoCall.css` - Video call styling
- `src/MeetingRoom.css` - Meeting room layout

## 🎯 Next Steps

1. **Test with actual camera/microphone** - Allow permissions when prompted
2. **Test on different networks** - Verify P2P connection works
3. **Test with multiple courses** - Verify `meetingId` routing works correctly
4. **Monitor call quality** - Check console for WebRTC stats
5. **Test call history** - Verify calls are properly logged in database

## 📞 API Response Examples

### Initiate Call Response
```json
{
  "success": true,
  "call_id": 42,
  "room_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Call initiated successfully"
}
```

### Pending Calls Response
```json
{
  "success": true,
  "calls": [
    {
      "call_id": 42,
      "initiator_id": "teacher1",
      "initiator_type": "teacher",
      "receiver_id": "student1",
      "receiver_type": "student",
      "status": "pending",
      "created_at": "2026-02-01T14:30:00"
    }
  ]
}
```

## ⚡ Performance Notes

- Polling interval for pending calls: **2 seconds** (student detects call within ~2 sec)
- Polling interval for call status: **1 second** (teacher notified of acceptance within ~1 sec)
- WebRTC ICE candidate gathering: ~2-3 seconds
- Total call setup time: ~4-6 seconds from initiate to active call

---

**Date**: February 1, 2026
**Status**: ✅ Ready for Testing
