# Fixed: Both Users Stuck at Spinning Issue

## Problem
Both teacher and student were in the same meeting room (courseCode) but stuck at "Calling..." state, unable to establish a video call.

## Root Cause
The `otherUserId` was being set to the **meetingId** (e.g., "CS101") instead of the actual user ID (e.g., "TCH202412341234567"). 

When the student initiated a call with:
- `receiver_id = "CS101"` (the meeting ID)

The backend would try to find a teacher with ID "CS101", which doesn't exist. The database lookup would fail silently, and no pending call would be created for the teacher to receive.

## Solution

### 1. Added New API Endpoint
**File**: `src/ClassMate-Backend/teacherRoutes.py`

Added `/api/teacher/by-course/<course_code>` endpoint:
```python
@teacher_bp.route('/api/teacher/by-course/<course_code>', methods=['GET'])
def get_teacher_by_course(course_code):
    """Get teacher teaching a specific course by course code"""
    # Queries database for teacher linked to this course code
    # Returns: teacher_id, name, email, department, etc.
```

### 2. Updated MeetingRoom Component
**File**: `src/MeetingRoom.jsx`

- Added `fetchTeacherByCourse()` function that calls the new API endpoint
- When a **student** joins, it automatically fetches the actual teacher ID for that course
- When a **teacher** joins, it uses a placeholder for students (since students can be from multiple classes)

```jsx
// For students: fetch the real teacher ID
fetchTeacherByCourse(courseCode);

// For teachers: use placeholder (students will identify themselves)
setOtherUser({
  id: 'student_placeholder',
  type: 'student',
  name: 'Student'
});
```

## Expected Behavior After Fix

### Teacher Flow:
1. Teacher clicks "Start Class" on course CS101
2. Goes to `/meeting/CS101`
3. `otherUserId` = "student_placeholder"
4. Teacher clicks "Call" button
5. Initiates call with `receiver_id = "student_placeholder"` and `receiver_type = "student"`

### Student Flow:
1. Student clicks "Join Class" on course CS101
2. Goes to `/meeting/CS101`
3. **API fetches actual teacher ID** (e.g., "TCH202412341234")
4. `otherUserId` = "TCH202412341234" ✅
5. Polls for incoming calls with `user_id = student_id`, `user_type = "student"`
6. **Finds the teacher's call** in pending calls (because `receiver_id = "student_placeholder"` and `receiver_type = "student"` matches)
7. Shows "Incoming Call from [Teacher Name]"
8. Student clicks "Join Call" → accepts the call
9. Both transition to "active" state → WebRTC video establishes

## Technical Details

### API Change Summary
```
POST http://localhost:5000/api/teacher/by-course/CS101
Response:
{
  "success": true,
  "teacher": {
    "teacher_id": "TCH202412341234",
    "name": "Prof. Butter Cup",
    "email": "butter.cup@university.edu",
    "department": "Computer Science",
    "profile_image_url": "...",
    "course_id": 5,
    "course_title": "Artificial Intelligence"
  }
}
```

### MeetingRoom Logic
- **studentJoinsClass**: Auto-fetch teacher ID from course → otherUserId = real teacher ID
- **teacherStartsClass**: Use placeholder → otherUserId = "student_placeholder"
- This ensures **one side has the real ID** while **the other side uses the placeholder**

## Files Changed
1. `src/ClassMate-Backend/teacherRoutes.py` - Added new endpoint
2. `src/MeetingRoom.jsx` - Added fetch logic + conditional setup

## Testing Steps
1. Open two browsers/tabs
2. **Tab 1**: Teacher logs in → Dashboard → Start Class (CS101)
3. **Tab 2**: Student logs in → Dashboard → Join Class (CS101)
4. Both should be in `/meeting/CS101`
5. Teacher clicks "Call" button
6. Student should see "Incoming Call from [Teacher Name]" within 2 seconds
7. Student clicks "Join Call"
8. Both should see each other's video within 1-2 seconds

## Notes
- Polling mechanisms remain unchanged (2 sec for pending, 1 sec for status)
- Meeting room uses courseCode as route (still `/meeting/CS101`)
- WebRTC peer connection logic unchanged
- All existing features (mute/unmute, video toggle, end call) work as before
