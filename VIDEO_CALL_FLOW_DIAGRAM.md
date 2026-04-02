# Video Call Flow - Visual Guide

## Complete Call Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        COMPLETE VIDEO CALL FLOW                             │
└─────────────────────────────────────────────────────────────────────────────┘

STAGE 1: INITIALIZATION
═══════════════════════════════════════════════════════════════════════════════

Teacher Window                        Student Window
─────────────────                     ──────────────
│                                     │
├─ Open: /meeting/AI501               ├─ Open: /meeting/AI501
│                                     │
├─ localStorage: role='teacher'       ├─ localStorage: role='student'
│  ↓                                  │  ↓
├─ MeetingRoom loads                  ├─ MeetingRoom loads
│  ├─ currentUser = teacher1          │  ├─ currentUser = student1
│  ├─ otherUser = student1            │  ├─ otherUser = teacher1
│  └─ activeTab = 'video'             │  └─ activeTab = 'video'
│     ↓                               │     ↓
├─ VideoCall component                ├─ VideoCall component
│  └─ State: idle                     │  └─ State: idle
│     Button: "Call Student"          │     Button: "Call Student"
│                                     │
│  ┌─────────────────────────┐        │  ┌──────────────────────────┐
│  │  Ready to Call          │        │  │  Ready to Call           │
│  │  [Call Student]         │        │  │  [Call Student]          │
│  └─────────────────────────┘        │  └──────────────────────────┘
│                                     │


STAGE 2: CALL INITIATION
═══════════════════════════════════════════════════════════════════════════════

Teacher clicks "Call Student"
  │
  ├─ UI State: idle → calling
  │
  ├─ Request: POST /api/video-call/initiate
  │  {
  │    initiator_id: "teacher1",
  │    initiator_type: "teacher",
  │    receiver_id: "student1",
  │    receiver_type: "student"
  │  }
  │
  ├─ Backend: INSERT INTO video_calls (status='pending')
  │  Returns: { call_id: 42, room_id: "uuid" }
  │
  ├─ Frontend: setCallState('calling')
  │
  ├─ Start Polling: GET /api/video-call/42 (every 1 second)
  │
  └─ UI: Show "Calling Student..." with spinner

  ┌─────────────────────────┐
  │  Calling Student...     │
  │  🔄 [spinner]           │
  │  [Cancel Call]          │
  └─────────────────────────┘


STAGE 3: CALL RECEPTION (Student Side)
═══════════════════════════════════════════════════════════════════════════════

Student Window (Background Polling)
  │
  ├─ Polling: GET /api/video-call/pending/student1/student (every 2 sec)
  │
  ├─ Backend returns: [{ call_id: 42, initiator_id: "teacher1", ... }]
  │
  ├─ Frontend: setIncomingCall(callData)
  │
  ├─ UI State: idle → showing incoming call
  │
  └─ Show "Incoming Call" Screen:

  ┌────────────────────────────┐
  │   Incoming Call            │
  │                            │
  │    👤 T                    │
  │                            │
  │  from Prof. Butter Cup     │
  │                            │
  │  [Join Call] [Decline]     │
  └────────────────────────────┘


STAGE 4: CALL ACCEPTANCE
═══════════════════════════════════════════════════════════════════════════════

Student clicks "Join Call"
  │
  ├─ Request: PUT /api/video-call/42/accept
  │
  ├─ Backend: UPDATE video_calls SET status='active' WHERE call_id=42
  │  Returns: { status: 'active', room_id: "uuid" }
  │
  ├─ Frontend: setCallState('active')
  │
  ├─ Init WebRTC: initiatePeerConnection()
  │  ├─ Request camera/microphone
  │  ├─ Create RTCPeerConnection
  │  ├─ Add local stream
  │  └─ Connect to STUN servers
  │
  └─ Meanwhile, Teacher polling detects status='active'
     └─ Teacher also calls initiatePeerConnection()


STAGE 5: ACTIVE CALL (BOTH SIDES)
═══════════════════════════════════════════════════════════════════════════════

Both in "Active Call" State:

┌────────────────────────────┐     ┌────────────────────────────┐
│  Teacher Screen            │     │  Student Screen            │
├────────────────────────────┤     ├────────────────────────────┤
│                            │     │                            │
│  ┌──────────────────────┐  │     │  ┌──────────────────────┐  │
│  │                      │  │     │  │                      │  │
│  │   Student's Video    │  │     │  │   Teacher's Video    │  │
│  │   (Full Size)        │  │     │  │   (Full Size)        │  │
│  │                      │  │     │  │                      │  │
│  └──────────────────────┘  │     │  └──────────────────────┘  │
│                            │     │                            │
│  ┌──────────┐ Timer: 00:15 │     │  ┌──────────┐ Timer: 00:15 │
│  │ 🔊 📷  ✕ │              │     │  │ 🔊 📷  ✕ │              │
│  └──────────┘ (Controls)   │     │  └──────────┘ (Controls)   │
│                            │     │                            │
└────────────────────────────┘     └────────────────────────────┘

WebRTC Connection:
├─ ICE candidates exchanged ✓
├─ Local stream video playing ✓
├─ Remote stream video playing ✓
├─ Audio enabled ✓
└─ Video enabled ✓

Call Timer: 00:00 → 00:01 → 00:02 ... increments every second


STAGE 6: CALL TERMINATION
═══════════════════════════════════════════════════════════════════════════════

Either party clicks "✕" (End Call)
  │
  ├─ Request: PUT /api/video-call/42/end
  │
  ├─ Backend: UPDATE video_calls SET status='ended', ended_at=NOW()
  │  Calculate: duration_seconds = (ended_at - started_at)
  │
  ├─ Both clients:
  │  ├─ Stop media streams
  │  ├─ Close RTCPeerConnection
  │  ├─ Clear timers
  │  └─ setCallState('ended')
  │
  └─ Show "Call Ended" Screen:

  ┌────────────────────────────┐
  │   Call Ended               │
  │                            │
  │  Duration: 05:32           │
  │                            │
  │ [Make Another Call]        │
  └────────────────────────────┘

After ~2 seconds → Return to idle state


═══════════════════════════════════════════════════════════════════════════════
```

## State Machine Diagram

```
                                    ┌─────────────────────────┐
                                    │    CALL_ENDED (5)       │
                                    │  Show duration, timer   │
                                    │  [Make Another Call]    │
                                    └────────────┬────────────┘
                                                 │
                                            End Call (any party)
                                                 │
                    ┌────────────────────────────┴───────────────────────────┐
                    │                                                        │
                    ▼                                                        ▼
    ┌─────────────────────────┐                         ┌──────────────────────────┐
    │    CALLING (2)          │                         │  INCOMING_CALL (3)       │
    │ Teacher waiting for     │                         │ Student received pending │
    │ student acceptance      │                         │ Shows: Join/Decline      │
    │ [Cancel Call]           │                         │ Buttons                  │
    │ Show: spinner           │                         │                          │
    │ Poll status: 1sec       │                         │ Poll pending: 2sec       │
    └────────┬────────────────┘                         └────────┬─────────────────┘
             │                                                   │
             │ Status becomes 'active'   Click "Join Call"       │
             │ (from Backend)                │                   │
             │                              │ Accept call        │
             │◄─────────────────────────────┤ Status → 'active'  │
             │                              │                    │
             └──────────┬───────────────────┘                    │
                        │                                        │
                        ▼                                        ▼
                    ┌─────────────────────────────────────────────────────┐
                    │     ACTIVE_CALL (4)                                 │
                    │  Both parties connected via WebRTC                  │
                    │  ┌───────────────────────────────────────────┐      │
                    │  │  Remote Video          Timer: MM:SS       │      │
                    │  │  ┌──────────────┐                         │      │
                    │  │  │              │      🔊  📷  ✕          │      │
                    │  │  │   (Full)     │      (Controls)         │      │
                    │  │  │              │                         │      │
                    │  │  └──────────────┘                         │      │
                    │  │  Local Video                              │      │
                    │  │  ┌────────┐                               │      │
                    │  │  │(Small) │                               │      │
                    │  │  └────────┘                               │      │
                    │  └───────────────────────────────────────────┘      │
                    └────────────────────────┬───────────────────────────┘
                                             │
                                             │ Either clicks ✕ End Call
                                             │
                                             ▼ (goes to CALL_ENDED)


                    ┌─────────────────────────┐
                    │     IDLE (1)            │
                    │ Initial state           │
                    │ [Call Student]          │
                    │ Ready to Call           │
                    └────────┬────────────────┘
                             │
                    Click "Call Student"
                             │
                             ▼ (goes to CALLING)
```

## Component Lifecycle

```
┌──────────────────────────────────────────────────────────────┐
│                   VideoCall Component                        │
├──────────────────────────────────────────────────────────────┤

Mount (Component Created)
│
├─ Initialize state:
│  ├─ callState = 'idle'
│  ├─ incomingCall = null
│  ├─ pendingCalls = []
│  └─ error = ''
│
├─ useEffect #1: Poll for pending calls
│  ├─ Runs every 2 seconds
│  ├─ GET /api/video-call/pending/{userId}/{userType}
│  └─ Updates incomingCall state if new call detected
│
├─ User Action: Click "Call Student"
│  │
│  └─ handleInitiateCall()
│     ├─ POST /api/video-call/initiate
│     ├─ setCallState('calling')
│     ├─ initiatePeerConnection()
│     └─ startCallStatusPolling()
│        ├─ useEffect #2: Poll call status
│        ├─ Runs every 1 second
│        ├─ GET /api/video-call/{callId}
│        └─ Updates to 'active' when accepted
│
├─ User Action: Click "Accept/Join Call"
│  │
│  └─ handleAcceptCall()
│     ├─ PUT /api/video-call/{callId}/accept
│     ├─ setCallState('active')
│     ├─ initiatePeerConnection()
│     └─ startCallTimer()
│        └─ useEffect #3: Call timer
│           ├─ Increments every 1 second
│           └─ Updates callDuration state
│
├─ User Action: Click "End Call"
│  │
│  └─ handleEndCall()
│     ├─ PUT /api/video-call/{callId}/end
│     ├─ Stop media tracks
│     ├─ Close WebRTC peer connection
│     ├─ Clear all intervals
│     ├─ setCallState('ended')
│     └─ setTimeout → setCallState('idle')
│
└─ Unmount (Component Destroyed)
   ├─ Clear all intervals (pending calls, status polling, timer)
   ├─ Stop media streams
   ├─ Close peer connection
   └─ Cleanup complete
```

## Data Flow

```
User Action
    │
    ▼
Component State Change
    │
    ├─ callState (idle, calling, active, ended)
    ├─ incomingCall (pending call data)
    ├─ currentCall (active call data)
    ├─ error (error message)
    └─ isAudioEnabled, isVideoEnabled (control states)
    │
    ▼
Conditional Rendering
    │
    ├─ if idle: "Ready to Call" button
    ├─ if calling: Spinner "Calling..."
    ├─ if incomingCall: "Incoming Call" + Join/Decline
    ├─ if active: Video elements + controls + timer
    └─ if ended: Duration display + "Make Another Call"
    │
    ▼
UI Update + API Calls
    │
    ├─ Frontend Updates (setState)
    └─ Backend Updates (POST/PUT/GET)
        ├─ video_calls table
        └─ call_participants table
```

---

This visual guide should help understand how the video call feature works from initialization through termination!
