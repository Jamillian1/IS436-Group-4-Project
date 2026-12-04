"""Frequently asked questions and matching."""
import re
from difflib import get_close_matches

FAQS = [
    ('password reset', 'password passwords passcode reset forgot', 'How do I reset my password?', 'Use your organization’s official password reset portal. Verify your identity and choose a new password. Never share it in chat.'),
    ('account locked', 'locked lockout unlock', 'Why is my account locked?', 'Wait for the account lockout period or contact IT to verify your identity and unlock the account.'),
    ('wifi', 'wifi wireless wi-fi internet network', 'Why is my Wi-Fi not working?', 'Check airplane mode, reconnect to the correct Wi-Fi network, and restart the device. Check whether another device can connect.'),
    ('vpn', 'vpn tunnel remote', 'Why is my VPN not connecting?', 'Check your internet connection, restart the approved VPN client, and verify your sign-in and MFA. Record any error message.'),
    ('printer', 'printer printing print queue', 'Why is my printer not printing?', 'Check power, paper and the connection. Confirm the correct printer is selected and inspect the print queue.'),
    ('slow computer', 'slow performance freezing lag', 'Why is my computer slow?', 'Save your work and restart. Check Task Manager for high CPU, memory or disk usage, and report persistent problems.'),
    ('email', 'email outlook mailbox mail', 'Why is my email not working?', 'Check internet access and try the official webmail page. Restart your email client and record any error.'),
    ('mfa', 'mfa authenticator authentication verification 2fa', 'How do I troubleshoot MFA?', 'Check your registered device, notifications and time settings. Contact IT through an official channel if you lost access.'),
    ('updates', 'update updates patch windows', 'How do I install updates?', 'Open Windows Update in Settings, check for approved updates, and restart when prompted.'),
    ('monitor', 'monitor display screen black', 'Why is my monitor blank?', 'Check monitor power, input selection and video cable. Try reconnecting the cable.'),
    ('audio', 'audio sound microphone speaker headset', 'Why is my audio not working?', 'Check volume and the selected input/output device. Test the microphone or speakers in system settings.'),
    ('teams', 'teams meeting camera webcam', 'Why is my Teams meeting not working?', 'Check your network and camera/microphone permissions. Restart Teams and test the devices.'),
    ('software', 'software install application app', 'How do I request software?', 'Check your approved software center or submit a support ticket for the application you need.'),
    ('disk space', 'disk storage space full', 'How do I free up disk space?', 'Use Storage settings to review temporary files. Do not delete company data without approval.'),
    ('phishing', 'phishing suspicious scam malware virus', 'What should I do about a suspicious email?', 'Do not click links or open attachments. Report the message through your organization’s security reporting process.'),
    ('shared drive', 'drive share folder files permissions', 'Why can I not access a shared drive?', 'Check your network or VPN connection and verify the path. Request access from the appropriate owner if needed.'),
    ('keyboard', 'keyboard mouse usb', 'Why is my keyboard or mouse not working?', 'Check the cable or batteries, reconnect the device and try another USB port.'),
    ('browser', 'browser chrome edge cache website', 'Why is a website not loading?', 'Try refreshing, checking connectivity and using an approved alternate browser. Clear site cache if appropriate.'),
    ('blue screen', 'bsod crash bluescreen', 'What should I do after a blue screen?', 'Record the stop code, restart the computer, and contact IT if the error repeats.'),
    ('outage', 'outage offline everyone unavailable', 'What if a service is down for everyone?', 'Check the official service status page and report the affected service, start time and number of users impacted.'),
]


def words(text):
    return set(re.findall(r'[a-z0-9]+', text.casefold()))


def find_answer(text, rows):
    tokens = words(text)
    if not tokens:
        return None
    candidates = []
    for row in rows:
        keys = words(row['keywords'])
        exact = len(tokens & keys)
        fuzzy = sum(bool(get_close_matches(token, list(keys), n=1, cutoff=0.83))
                    for token in tokens - keys if len(token) >= 5)
        score = exact * 3 + fuzzy
        if row['topic'] in text.casefold():
            score += 4
        if score:
            candidates.append((score, row))
    return max(candidates, key=lambda item: item[0])[1] if candidates else None
