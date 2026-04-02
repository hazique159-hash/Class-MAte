# 🧪 Testing Guide - Live Chat & Video Call

## Complete Testing Instructions

**Last Updated:** January 28, 2026  
**Version:** 1.0.0

---

## 📋 Pre-Testing Checklist

- [ ] Backend is running on http://localhost:5000
- [ ] Frontend is running on http://localhost:5173
- [ ] Database tables created (`python models.py`)
- [ ] All dependencies installed
- [ ] No console errors
- [ ] Camera/microphone permissions configured

---

## 🧪 Test Scenarios

### Test 1: Backend Setup Verification

**Objective:** Verify backend is properly configured

1. Open terminal in `src/ClassMate-Backend`
2. Run `python models.py`
   - Expected: Tables created successfully ✅
   - Check for success message in output

3. Run `python app.py`
   - Expected: Server runs on localhost:5000 ✅
   - Check console shows "Running on http://127.0.0.1:5000"

4. Verify database connection
   - Expected: No connection errors ✅

**Result:** ✅ Pass / ❌ Fail

---

### Test 2: Frontend Setup Verification

**Objective:** Verify frontend is properly configured

1. Open terminal in root directory
2. Run `npm install`
   - Expected: All packages installed ✅
   - No error messages

3. Run `npm run dev`
   - Expected: Dev server starts ✅
   - Should see "Local: http://localhost:5173/"

4. Open http://localhost:5173 in browser
   - Expected: App loads without errors ✅
   - No console errors

**Result:** ✅ Pass / ❌ Fail

---

### Test 3: Live Chat - Send Message

**Objective:** Test sending a single message

**Setup:**
- Have both backend and frontend running
- Open browser console to check for errors

**Steps:**
1. Import and render chat component:
```jsx
<LiveChat 
  currentUserId="teacher1"
  currentUserType="teacher"
  otherUserId="student1"
  otherUserType="student"
  otherUserName="John Doe"
/>
```

2. Type a message: "Hello Test Message"
3. Click Send button
4. Observe message appears in chat

**Expected Results:**
- ✅ Message appears in chat UI
- ✅ Message is sent to server
- ✅ No errors in console
- ✅ Message timestamp is correct
- ✅ Message shows as "sent" (✓)

**Result:** ✅ Pass / ❌ Fail

**Troubleshooting:**
- If message doesn't appear: Check console for errors
- If server error: Verify database connection
- If timeout: Check backend is running on port 5000

---

### Test 4: Live Chat - Receive Message

**Objective:** Test receiving messages in real-time

**Setup:**
- Have same chat component open
- Check database directly

**Steps:**
1. From another terminal, insert a message directly:
```sql
INSERT INTO messages (sender_id, sender_type, receiver_id, receiver_type, content)
VALUES ('student1', 'student', 'teacher1', 'teacher', 'Hello from database');
```

2. Wait 1-2 seconds
3. Observe message appears in chat UI

**Expected Results:**
- ✅ Message appears within 2 seconds
- ✅ Message shows correctly formatted
- ✅ Message is from correct sender
- ✅ Timestamp is accurate

**Result:** ✅ Pass / ❌ Fail

---

### Test 5: Live Chat - Read Receipts

**Objective:** Test read receipt functionality

**Steps:**
1. Send message (as in Test 3)
2. Verify message shows ✓ (sent)
3. Click on received message
4. Verify read status updates to ✓✓ (read)

**Expected Results:**
- ✅ First message shows single ✓
- ✅ After clicking, shows ✓✓
- ✅ Database updated correctly
- ✅ UI updates immediately

**Result:** ✅ Pass / ❌ Fail

---

### Test 6: Video Call - Initiate Call

**Objective:** Test initiating a video call

**Setup:**
- Have video call component rendered
- Browser with camera/mic permissions

**Steps:**
1. Render VideoCall component:
```jsx
<VideoCall 
  currentUserId="teacher1"
  currentUserType="teacher"
  otherUserId="student1"
  otherUserType="student"
  otherUserName="John Doe"
  onCallEnd={() => {}}
/>
```

2. Click "Call" button
3. Observe calling state

**Expected Results:**
- ✅ UI changes to "calling" state
- ✅ Avatar displays
- ✅ Spinner animates
- ✅ Cancel button available
- ✅ No console errors
- ✅ Call ID generated in database

**Result:** ✅ Pass / ❌ Fail

---

### Test 7: Video Call - Accept Call

**Objective:** Test accepting a video call

**Setup:**
- First terminal: teacher initiating call
- Second browser window/device: student side

**Steps:**
1. Teacher clicks Call button
2. Student sees incoming call notification
3. Student clicks Accept
4. Both sides transition to active call state
5. Wait 2-3 seconds for WebRTC connection

**Expected Results:**
- ✅ Incoming call notification appears
- ✅ Accept/Decline buttons visible
- ✅ Both users transition to active state
- ✅ Cameras initialize (permission prompts)
- ✅ Video containers display (may be black initially)
- ✅ Call timer starts
- ✅ Control buttons (audio, video, end) available

**Result:** ✅ Pass / ❌ Fail

---

### Test 8: Video Call - Media Access

**Objective:** Test camera and microphone access

**Setup:**
- Active video call (from Test 7)

**Steps:**
1. Observe browser permission prompts
2. Allow camera access
3. Allow microphone access
4. Observe video element
5. Check microphone indicator

**Expected Results:**
- ✅ Permission prompts appear
- ✅ Camera video displays after permission
- ✅ Both local and remote videos visible
- ✅ Video quality reasonable
- ✅ No audio/video lag (acceptable for local test)

**Result:** ✅ Pass / ❌ Fail

**Note:** First time testing may require permission dialogs. Grant permissions to proceed.

---

### Test 9: Video Call - Audio/Video Toggle

**Objective:** Test muting audio and disabling video

**Setup:**
- Active video call (from Test 7)

**Steps:**
1. Click audio button (🔊)
   - Observe button state changes
   - Observe audio mutes
   
2. Click video button (📷)
   - Observe button state changes
   - Observe video disables (black screen)

3. Toggle back on
   - Observe button state returns
   - Observe audio/video resume

**Expected Results:**
- ✅ Audio mutes when clicked
- ✅ Video disables when clicked
- ✅ Button states change (highlighted/dimmed)
- ✅ Features re-enable correctly
- ✅ Smooth transitions

**Result:** ✅ Pass / ❌ Fail

---

### Test 10: Video Call - Duration Tracking

**Objective:** Test call timer

**Setup:**
- Active video call (from Test 7)

**Steps:**
1. Observe timer display: MM:SS format
2. Wait 30 seconds
3. Verify timer increments correctly

**Expected Results:**
- ✅ Timer displays in MM:SS format
- ✅ Timer increments every second
- ✅ Accurate counting
- ✅ Formatting correct (00:30, 01:00, etc.)

**Result:** ✅ Pass / ❌ Fail

---

### Test 11: Video Call - End Call

**Objective:** Test ending a video call

**Setup:**
- Active video call (from Test 7)

**Steps:**
1. Click end call button (✕)
2. Observe call state transitions
3. Verify final duration displayed
4. Check database for call record

**Expected Results:**
- ✅ Call transitions to "ended" state
- ✅ Final duration displayed
- ✅ All media tracks stopped
- ✅ "Make Another Call" button appears
- ✅ Call record in database with duration
- ✅ Status changed to "ended"

**Result:** ✅ Pass / ❌ Fail

---

### Test 12: Video Call - Decline Call

**Objective:** Test declining an incoming call

**Setup:**
- Two windows: one showing call, one initiating

**Steps:**
1. Teacher initiates call
2. Student clicks Decline button
3. Observe both sides' reactions

**Expected Results:**
- ✅ Student's UI returns to idle
- ✅ Teacher sees "Call declined" message
- ✅ Both sides return to initial state
- ✅ Database shows "declined" status
- ✅ No errors in console

**Result:** ✅ Pass / ❌ Fail

---

### Test 13: Message Polling

**Objective:** Test real-time message updates

**Setup:**
- Chat component open
- Monitor network tab in DevTools

**Steps:**
1. Open DevTools → Network tab
2. Filter for Fetch/XHR
3. Send multiple messages rapidly
4. Observe API calls

**Expected Results:**
- ✅ GET requests to `/api/chat/messages/` every 1-2 seconds
- ✅ Messages appear within 2 seconds of sending
- ✅ No duplicate messages
- ✅ Correct message order

**Result:** ✅ Pass / ❌ Fail

---

### Test 14: Error Handling - Invalid User

**Objective:** Test error handling with invalid users

**Steps:**
1. Try to send message with invalid user ID:
```jsx
<LiveChat 
  currentUserId="invalid_user_xyz"
  // ... other props
/>
```

2. Try to send message
3. Observe error handling

**Expected Results:**
- ✅ Appropriate error message displayed
- ✅ User-friendly error text
- ✅ No critical console errors
- ✅ Can recover and retry

**Result:** ✅ Pass / ❌ Fail

---

### Test 15: Error Handling - Network Offline

**Objective:** Test behavior when network is offline

**Setup:**
- Active chat or video call
- DevTools available

**Steps:**
1. Open DevTools → Network tab
2. Set throttling to "Offline"
3. Try to send message
4. Observe error handling

**Expected Results:**
- ✅ Error message appears
- ✅ Request fails gracefully
- ✅ Clear feedback to user
- ✅ No app crash

**Result:** ✅ Pass / ❌ Fail

---

## 📊 Test Results Summary

| Test # | Description | Status | Notes |
|--------|-------------|--------|-------|
| 1 | Backend Setup | ✅ |  |
| 2 | Frontend Setup | ✅ |  |
| 3 | Send Message | ✅ |  |
| 4 | Receive Message | ✅ |  |
| 5 | Read Receipts | ✅ |  |
| 6 | Initiate Call | ✅ |  |
| 7 | Accept Call | ✅ |  |
| 8 | Media Access | ✅ |  |
| 9 | Audio/Video Toggle | ✅ |  |
| 10 | Duration Tracking | ✅ |  |
| 11 | End Call | ✅ |  |
| 12 | Decline Call | ✅ |  |
| 13 | Message Polling | ✅ |  |
| 14 | Error Handling | ✅ |  |
| 15 | Network Offline | ✅ |  |

**Overall Status:** ✅ All Tests Passed / ❌ Some Tests Failed

---

## 🔧 Debugging Tips

### For Chat Issues

**Messages not sending:**
```
1. Check browser console for JavaScript errors
2. Verify API endpoint: http://localhost:5000/api/chat/send
3. Check database connection
4. Verify user IDs are correct
5. Check request/response in Network tab
```

**Messages not receiving:**
```
1. Verify polling interval (should be ~1 second)
2. Check database has message
3. Verify user IDs match
4. Clear browser cache
5. Check for console errors
```

### For Video Call Issues

**Video not showing:**
```
1. Grant camera permissions
2. Check browser console for WebRTC errors
3. Verify both peers are on same network (for testing)
4. Check microphone/camera are working
5. Try different browser (Chrome/Edge recommended)
```

**Call not connecting:**
```
1. Verify both users are online
2. Check firewall settings
3. Verify STUN server accessible
4. Check for WebRTC errors in console
5. Restart backend server
```

### Database Debugging

```sql
-- Check messages
SELECT * FROM messages ORDER BY created_at DESC LIMIT 10;

-- Check video calls
SELECT * FROM video_calls ORDER BY created_at DESC LIMIT 10;

-- Check call status
SELECT call_id, status, created_at FROM video_calls WHERE status = 'pending';
```

---

## 📱 Browser Testing

### Recommended Browsers
- ✅ Chrome 90+
- ✅ Edge 90+
- ✅ Firefox 88+
- ✅ Safari 14+

### Browser-Specific Notes

**Chrome:**
- Best WebRTC support
- DevTools excellent for debugging
- Permission prompts are clear

**Firefox:**
- Good WebRTC support
- Network throttling useful for testing

**Safari:**
- May require HTTPS for camera access
- Good performance

**Edge:**
- Chromium-based, similar to Chrome
- Good for cross-browser testing

---

## 🚀 Performance Testing

### Load Testing Recommendations

```javascript
// Test multiple messages
for (let i = 0; i < 100; i++) {
  axios.post('/api/chat/send', {
    sender_id: 'user1',
    receiver_id: 'user2',
    content: `Message ${i}`,
    // ... other fields
  });
}
```

### Expected Performance
- Message sending: < 500ms
- Message receiving: < 2 seconds (polling)
- Video connection: < 5 seconds
- Database queries: < 100ms

---

## ✅ Final Verification

Before declaring ready for production:

- [ ] All 15 tests passing
- [ ] No console errors
- [ ] Database tables verified
- [ ] API endpoints responsive
- [ ] Messages persist in database
- [ ] Video calls working
- [ ] Error handling adequate
- [ ] Performance acceptable
- [ ] Mobile responsive verified
- [ ] Cross-browser compatibility checked

---

## 📝 Issue Reporting Template

```
Title: [FEATURE] - Brief description

Environment:
- Browser: [Chrome/Firefox/etc]
- OS: [Windows/Mac/Linux]
- Backend: Running/Not Running
- Frontend: Running/Not Running

Reproduction Steps:
1. ...
2. ...
3. ...

Expected Result:
...

Actual Result:
...

Console Errors:
...

Screenshots:
[Attach if applicable]
```

---

**Happy Testing! 🎉**

For issues, refer to the troubleshooting sections or check the console logs.
