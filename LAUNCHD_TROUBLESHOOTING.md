# LaunchD Email Sender - Troubleshooting Guide

## Current Status ✅

Your launchd job is **properly configured** and loaded, but **no emails were sent** because:

### Issue 1: No Tasks to Send ⚠️
**Problem**: The Google Sheet has no rows with `status = 'to send'`

**Evidence from logs**:
```
⚠️ 没有待发送的任务（Status != 'to send'）
⚠️ 跳过第 2 行: 没有邮箱地址 (Name: sabir)
```

**Solution**:
1. Open your Google Sheet: https://docs.google.com/spreadsheets/d/1Xicrjo-75Mfe3n0zxdPOAYSmstWB2RM4Ym2-daQNqFg/
2. Find rows you want to send emails to
3. Make sure they have:
   - Email address filled
   - Status column = `to send` (lowercase)

### Issue 2: Job Schedule ⏰
**Problem**: The job only runs at 9:30 AM daily

**Current Schedule**: Every day at 09:30

**The job DID run today** at 9:30 AM, but found no tasks to send.

---

## How to Verify It's Working

### 1. Check Logs (Most Important)
```bash
# View stdout log
cat /Users/sensor/cursor_project/email-auto-sender/log/out.log

# View stderr log
cat /Users/sensor/cursor_project/email-auto-sender/log/err.log

# Watch logs in real-time (for next run)
tail -f /Users/sensor/cursor_project/email-auto-sender/log/out.log
```

### 2. Check LaunchD Status
```bash
# Check if job is loaded
launchctl list | grep emailsender

# View job details
launchctl print gui/$(id -u)/com.user.emailsender
```

### 3. Manual Test Run
```bash
cd /Users/sensor/cursor_project/email-auto-sender
/Users/sensor/cursor_project/email-auto-sender/venv/bin/python3 main.py
```

### 4. Force Run Now (Don't Wait for 9:30 AM)
```bash
# Trigger the job immediately
launchctl start com.user.emailsender
```

---

## Next Steps

### Prepare Test Data in Google Sheet

1. **Add a test row** with:
   - Company Name: `Test Company`
   - Customer Name: `Test User`
   - Email: `your-test-email@example.com` (use a real email you control)
   - Status: `to send`

2. **Run manually first** to verify:
```bash
cd /Users/sensor/cursor_project/email-auto-sender
python main.py
```

3. **Check the logs** to confirm it worked

4. **Wait for next scheduled run** (tomorrow at 9:30 AM), or force run:
```bash
launchctl start com.user.emailsender
```

---

## Understanding the Workflow

```
┌─────────────────────────────────────────┐
│  LaunchD (runs at 9:30 AM daily)       │
└──────────────┬──────────────────────────┘
               ↓
┌─────────────────────────────────────────┐
│  main.py starts                         │
│  - Connects to Google Sheets            │
│  - Finds rows with status='to send'     │
└──────────────┬──────────────────────────┘
               ↓
┌─────────────────────────────────────────┐
│  For each task:                         │
│  1. Generate random email from template │
│  2. Send via Gmail API                  │
│  3. Update status='sent' in Sheet       │
│  4. Wait 2-5 minutes before next email  │
└─────────────────────────────────────────┘
```

---

## Important Notes

### OAuth Tokens ✅
- `token.json` - Gmail API token (exists)
- `sheets_token.json` - Google Sheets API token (exists)
- These tokens allow the script to run **without browser interaction**
- They were created when you ran tests manually

### Logging ✅
All output now goes to log files:
- `/Users/sensor/cursor_project/email-auto-sender/log/out.log` - Normal output
- `/Users/sensor/cursor_project/email-auto-sender/log/err.log` - Errors

### Email Signature ✅
All emails include:
```
Best regards,
Joey Chen
Fujian Lohas Technology
www.fjlohas.com
WA +86 18959339019
```

---

## Common Issues & Solutions

### No emails sent, no errors
**Cause**: No rows with status='to send'
**Fix**: Add 'to send' to Status column in Google Sheet

### "OAuth error" in logs
**Cause**: Token expired
**Fix**: Run manually once to re-authenticate:
```bash
cd /Users/sensor/cursor_project/email-auto-sender
python main.py
```

### "Permission denied" errors
**Cause**: Google Sheet not shared with service account
**Fix**: Not applicable (you're using OAuth, not service account)

### Job not running at scheduled time
**Check**:
```bash
# Verify job is loaded
launchctl list | grep emailsender

# If not loaded, load it:
launchctl load ~/Library/LaunchAgents/com.yourname.emailsender.plist
```

---

## Testing Checklist

- [ ] OAuth tokens exist (token.json, sheets_token.json)
- [ ] Log directory exists (/Users/sensor/cursor_project/email-auto-sender/log/)
- [ ] Google Sheet has row with status='to send' and valid email
- [ ] Manual run works: `python main.py`
- [ ] LaunchD job is loaded: `launchctl list | grep emailsender`
- [ ] Logs are being written to out.log
- [ ] Email successfully sent and status updated to 'sent'

---

## Quick Reference

### Reload LaunchD Configuration
```bash
launchctl unload ~/Library/LaunchAgents/com.yourname.emailsender.plist
launchctl load ~/Library/LaunchAgents/com.yourname.emailsender.plist
```

### View Recent Logs
```bash
tail -20 /Users/sensor/cursor_project/email-auto-sender/log/out.log
```

### Check Last Run Time
```bash
stat -f "%Sm" /Users/sensor/cursor_project/email-auto-sender/log/out.log
```

---

## Support

If issues persist, check the logs first:
```bash
cat /Users/sensor/cursor_project/email-auto-sender/log/out.log
cat /Users/sensor/cursor_project/email-auto-sender/log/err.log
```

The logs will show exactly what happened and why.
