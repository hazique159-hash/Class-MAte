# Fixed: Video Call Spinning Issue - CORRECT SOLUTION

## Problem
Both teacher and student were stuck at "Calling..." because the polling mechanism wasn't finding the incoming calls.

## Root Cause Analysis
The issue was that:
1. **Teacher** called with `receiver_id = "student_placeholder"` 
2. **Student** polled for calls using `receiver_id = "STU123456"` (their actual ID)
3. These IDs didn't match → No pending call found → Stuck spinning

Additionally, the courseCode parsing was broken (`split('-')` on a string with no dashes).

## Solution - Three Key Changes

### 1. Fixed Course Code Extraction in MeetingRoom.jsx
**Before:**
```javascript
const courseCode = meetingId ? meetingId.split('-')[0] : 'AI501';
// This broke if meetingId = "CS101" (no dash!)
```

**After:**
```javascript
const courseCode = meetingId || 'AI501';
// meetingId IS the courseCode
```

### 2. Use CourseCode as Call Receiver ID (The Key Fix!)
**MeetingRoom.jsx - Line ~48:**
```javascript
setOtherUser({
  id: courseCode,  // "CS101"
  type: 'student',
  name: 'Class Students'
});
```

Both teacher and student now set `otherUser.id = courseCode`:
- **Teacher**: `otherUser = { id: "CS101", type: "student" }`
- **Student**: `otherUser = { id: "CS101", type: "teacher" }`

When they initiate calls:
- **Teacher**: `receiver_id = "CS101"`, `receiver_type = "student"` ✅
- **Student**: `receiver_id = "CS101"`, `receiver_type = "teacher"` ✅

### 3. Poll Using CourseCode Instead of Student ID
**videoCall.jsx - Line ~268:**
```javascript
const pollUserId = courseCode || currentUserId;

const response = await axios.get(
  `http://localhost:5000/api/video-call/pending/${pollUserId}/${currentUserType}`
);
```

Now:
- **Teacher polls**: `GET /api/video-call/pending/CS101/teacher`
  - Finds calls where `receiver_id = "CS101"` and `receiver_type = "teacher"`
- **Student polls**: `GET /api/video-call/pending/CS101/student`
  - Finds calls where `receiver_id = "CS101"` and `receiver_type = "student"` ✅

## Files Changed
1. **src/ClassMate-Backend/teacherRoutes.py**
   - Added `/api/teacher/by-course/<course_code>` endpoint (for teacher name display)
   - Added `/api/course/<course_code>/students` endpoint (for future use)

2. **src/MeetingRoom.jsx**
   - Fixed courseCode extraction (removed incorrect `.split('-')[0]`)
   - Set `otherUser.id = courseCode` for both teacher and student
   - Pass `courseCode` prop to VideoCall component
   - Fetch teacher details for name display only

3. **src/videoCall.jsx**
   - Accept `courseCode` prop
   - Use `courseCode` for polling instead of `currentUserId`
   - Ensures both users poll with the course as their identity

## How It Works Now

### Scenario: Teacher (TCH123) calls Student in CS101

**Setup Phase:**
```
Teacher joins /meeting/CS101
├─ currentUser = { id: "TCH123", type: "teacher" }
└─ otherUser = { id: "CS101", type: "student" }

Student joins /meeting/CS101
├─ currentUser = { id: "STU456", type: "student" }
└─ otherUser = { id: "CS101", type: "teacher" } (fetched from API)
```

**Call Initiation (Teacher clicks "Call"):**
```
POST /api/video-call/initiate
{
  "initiator_id": "TCH123",
  "initiator_type": "teacher",
  "receiver_id": "CS101",        ← KEY: Uses courseCode
  "receiver_type": "student"
}

Database: video_calls
├─ call_id: 101
├─ initiator_id: "TCH123"
├─ receiver_id: "CS101"          ← Stored as courseCode
├─ status: "pending"
└─ room_id: "uuid-123"
```

**Polling (Student every 2 seconds):**
```
GET /api/video-call/pending/CS101/student
├─ pollUserId = "CS101"          ← Uses courseCode!
└─ Queries: WHERE receiver_id = "CS101" AND receiver_type = "student"

Result: Finds the call! ✅
{
  "success": true,
  "calls": [{
    "call_id": 101,
    "initiator_id": "TCH123",
    "initiator_type": "teacher",
    "receiver_id": "CS101",
    "status": "pending"
  }]
}
```

**Student Accepts Call:**
```
PUT /api/video-call/101/accept
└─ status: "pending" → "active"

Teacher polls: GET /api/video-call/101
└─ status = "active" → Both transition to video
```

## Technical Details

| Component | Before | After |
|-----------|--------|-------|
| **otherUser.id** | teacherID / "placeholder" | courseCode |
| **Polling User ID** | student actual ID | courseCode |
| **Call Receiver ID** | random placeholder | courseCode |
| **Lookup Match** | ❌ Mismatch | ✅ courseCode = courseCode |

## Testing Checklist
- [ ] Open Browser 1: Teacher logs in → Dashboard → "Start Class" CS101
- [ ] Open Browser 2: Student logs in → Dashboard → "Join Class" CS101
- [ ] Both should see meeting room with courseCode in URL
- [ ] Teacher clicks "Call" button
- [ ] **CRITICAL**: Student should see "Incoming Call from Butter Cup" within 2 seconds
- [ ] Student clicks "Join Call"
- [ ] Both see each other's video stream (with actual webcam/mic permissions)
- [ ] Both can mute/unmute, toggle video
- [ ] Either can "End Call"

## Verification Steps
1. Check browser console for `console.log('📞 Pending call received:')`
2. Check backend for SQL query: `SELECT ... FROM video_calls WHERE receiver_id = 'CS101'`
3. Verify `otherUser.id` is courseCode ("CS101"), not teacher ID

## Key Insight
The fundamental fix is **using courseCode as the shared identifier** instead of individual user IDs. This makes both users look for calls in the same place in the database:
- Teacher creates: `receiver_id = courseCode, receiver_type = student`
- Student finds: `receiver_id = courseCode, receiver_type = student`
- **Match! ✅**
