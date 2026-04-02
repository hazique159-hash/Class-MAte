# Call Flow Logic Explained

## The Core Principle
**Use courseCode as the shared identifier in all video calls within a meeting room.**

Instead of trying to match individual user IDs (which are different), both teacher and student use the course code (CS101, AI501, etc.) as their identity in the meeting context.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    MEETING ROOM: /meeting/CS101               │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  TEACHER (TCH123)              STUDENT (STU456)              │
│  ├─ currentUser.id = TCH123    ├─ currentUser.id = STU456    │
│  └─ otherUser.id = CS101       └─ otherUser.id = CS101       │
│                                                               │
│  WHEN TEACHER CLICKS "CALL":                                 │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ POST /api/video-call/initiate                         │  │
│  │ {                                                     │  │
│  │   initiator_id: "TCH123"                             │  │
│  │   initiator_type: "teacher"                          │  │
│  │   receiver_id: "CS101"          ← KEY: courseCode   │  │
│  │   receiver_type: "student"                           │  │
│  │ }                                                     │  │
│  └────────────────────────────────────────────────────────┘  │
│                              ↓                                 │
│           Database: video_calls table                          │
│           ┌─────────────────────────────────────┐              │
│           │ call_id: 19                         │              │
│           │ initiator_id: TCH123                │              │
│           │ receiver_id: CS101  ← Stored!      │              │
│           │ receiver_type: student              │              │
│           │ status: pending                     │              │
│           │ room_id: uuid-123                   │              │
│           └─────────────────────────────────────┘              │
│                              ↓                                 │
│  STUDENT POLLS EVERY 2 SECONDS:                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ GET /api/video-call/pending/CS101/student             │  │
│  │                                 ↑      ↑              │  │
│  │                         courseCode   type             │  │
│  │                                                       │  │
│  │ Query: WHERE receiver_id='CS101'                      │  │
│  │         AND receiver_type='student'                   │  │
│  │         AND status='pending'                          │  │
│  │                                                       │  │
│  │ Result: FOUND! call_id=19                            │  │
│  └────────────────────────────────────────────────────────┘  │
│                              ↓                                 │
│  STUDENT SEES: "Incoming Call from Butter Cup"                │
│                                                               │
│  STUDENT CLICKS "JOIN CALL":                                  │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ PUT /api/video-call/19/accept                         │  │
│  └────────────────────────────────────────────────────────┘  │
│                              ↓                                 │
│           Update: video_calls.status = 'active'               │
│                                                               │
│  BOTH USERS POLL CALL STATUS:                                 │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ GET /api/video-call/19                                │  │
│  │ Result: status='active'  ← Both transition!           │  │
│  └────────────────────────────────────────────────────────┘  │
│                              ↓                                 │
│  WEBRTC PEER CONNECTION ESTABLISHED                           │
│  ├─ Teacher: initiatePeerConnection(room_id)                 │
│  └─ Student: initiatePeerConnection(room_id)                 │
│                              ↓                                 │
│  VIDEO STREAMS FLOWING                                        │
│  ├─ Both see video/audio controls                            │
│  ├─ Can mute/unmute audio                                    │
│  ├─ Can toggle video on/off                                  │
│  └─ Can end call                                             │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Why courseCode Instead of User ID?

### ❌ Problem with Individual IDs
```
Teacher ID: TCH20260126155703319
Student ID: STU20260126155704567

Teacher creates call with receiver_id = "STU20260126155704567"
Student polls with receiver_id = "STU20260126155704567"
  └─ ✅ This works IF there's only one student

But what if 30 students are in the class?
  └─ Each student has different ID
  └─ Teacher can't call all of them individually in one click
  └─ Need separate call for each student = inefficient
```

### ✅ Solution with courseCode
```
Course Code: CS101

Teacher creates call with receiver_id = "CS101"
All 30 students poll with receiver_id = "CS101"
  └─ ✅ All find the same call!
  └─ All see "Incoming Call from Teacher"
  └─ First to accept gets the call, others see it's in progress
```

## Data Flow - Detailed

### 1. Setup Phase
```javascript
// MeetingRoom.jsx - courseCode is extracted from URL
// URL: /meeting/CS101
const courseCode = meetingId || 'AI501';  // courseCode = "CS101"

// Both users set otherUser.id to courseCode
setOtherUser({
  id: courseCode,  // "CS101" ← Same for both!
  type: 'student',  // or 'teacher'
  name: otherUserName
});

// VideoCall receives courseCode prop
<VideoCall
  courseCode={courseCode}  // "CS101"
  currentUserId={currentUser.id}  // TCH123 or STU456
  otherUserId={otherUser.id}  // CS101
  ...
/>
```

### 2. Initiate Call
```javascript
// videoCall.jsx
handleInitiateCall = async () => {
  const response = await axios.post(
    'http://localhost:5000/api/video-call/initiate',
    {
      initiator_id: currentUserId,  // TCH123
      initiator_type: currentUserType,  // "teacher"
      receiver_id: otherUserId,  // CS101 ← courseCode!
      receiver_type: otherUserType  // "student"
    }
  );
};
```

### 3. Database Storage
```sql
INSERT INTO video_calls (
  call_id, 
  initiator_id, 
  initiator_type, 
  receiver_id,  -- CS101 (courseCode)
  receiver_type,  -- student
  status,  -- pending
  room_id,
  created_at
) VALUES (19, 'TCH123', 'teacher', 'CS101', 'student', 'pending', 'uuid-123', NOW());
```

### 4. Polling
```javascript
// videoCall.jsx
useEffect(() => {
  const pollUserId = courseCode || currentUserId;  // Use "CS101"
  
  axios.get(
    `http://localhost:5000/api/video-call/pending/${pollUserId}/${currentUserType}`
    // GET /api/video-call/pending/CS101/student
  );
}, [courseCode]);
```

### 5. Backend Query
```sql
SELECT * FROM video_calls
WHERE receiver_id = 'CS101'  -- courseCode
  AND receiver_type = 'student'
  AND status = 'pending'
ORDER BY created_at DESC;

-- Result: Found call_id=19! ✅
```

## Multiple Students Scenario

```
CS101 Class has:
- Teacher: Butter Cup (TCH123)
- Student 1: Alice (STU456)
- Student 2: Bob (STU789)

Teacher starts class → /meeting/CS101
├─ currentUser = {id: TCH123, type: teacher}
└─ otherUser = {id: CS101, type: student}

Alice joins class → /meeting/CS101
├─ currentUser = {id: STU456, type: student}
└─ otherUser = {id: CS101, type: teacher}

Bob joins class → /meeting/CS101
├─ currentUser = {id: STU789, type: student}
└─ otherUser = {id: CS101, type: teacher}

Teacher clicks "Call":
POST /api/video-call/initiate
{
  initiator_id: TCH123,
  initiator_type: teacher,
  receiver_id: CS101,  ← Both Alice AND Bob see this!
  receiver_type: student
}

Polling:
- Alice: GET /api/video-call/pending/CS101/student → FINDS CALL ✅
- Bob: GET /api/video-call/pending/CS101/student → FINDS CALL ✅

Both see: "Incoming Call from Butter Cup"
First to click "Join" gets connected
```

## WebRTC Connection

Once call is accepted and status='active':

```
room_id = "743d3883-eca5-422f-a816-3c0849e6fb3c"

Both users call:
initiatePeerConnection("743d3883-eca5-422f-a816-3c0849e6fb3c")

This creates:
- RTCPeerConnection with STUN servers
- getUserMedia() for audio/video
- addTrack() to send streams
- ontrack handler to receive streams
- ICE candidates exchange
- SDP offer/answer

Result: Video streams flowing both directions ✅
```

## Call States

```
┌─────────────────────────────────────────────────────────────┐
│                    CALL STATE MACHINE                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  idle                                                         │
│   ├─ [Teacher clicks "Call"]                                 │
│   ↓                                                           │
│  calling  ← Teacher sees "Calling..."                         │
│   ├─ [Student sees "Incoming Call", polls finds it]          │
│   ├─ [Student clicks "Join Call" = accept]                   │
│   ↓                                                           │
│  active  ← Both see video/audio                              │
│   ├─ [Either clicks "End Call"]                              │
│   ↓                                                           │
│  ended                                                        │
│   ├─ [Wait 2 seconds]                                        │
│   ↓                                                           │
│  idle  ← Ready for next call                                 │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Performance Considerations

**Polling Intervals:**
- Pending calls: Every 2 seconds
- Call status: Every 1 second (while in "calling" state)

**Why not socket.io?**
- Polling is simpler, requires no persistent connection
- For 1-to-1 calls, polling is sufficient
- Easy to debug (can see HTTP requests)
- Works behind NAT/firewalls

**Optimization Note:**
For large classes with many students, consider:
- Broadcast messages via Socket.io
- Group calls (not 1-to-1)
- Call queuing system
- Notifications for missed calls

---
**Understanding this architecture is key to debugging video call issues.**
