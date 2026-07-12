import os, requests, json
from .auth import *
from .api_requests import *
from .version import Version
from .metadata import app_version

_captures_dir    = "/gchq.net/EMF2026/captures"
_submission_file = "/gchq.net/EMF2026/submissions.json"

def load_captures():
	_captures = []
	try:
		files = os.listdir(_captures_dir)
		files.sort()
		for file in files:
			filepath = _captures_dir + "/" + file
			if file.endswith(".json"):
				try:
					with open(filepath, 'r') as f:
						capture = json.load(f)
						_captures.append(capture)
						print("Loaded capture from " + filepath)
				except Exception as e:
					print("Failed to load capture from ", filepath, ":", e)
	except:
		print("Failed to load captures from ", _captures_dir)
	print(_captures)
	return _captures

def load_submissions():
	try:
		with open(_submission_file, 'r') as f:
			submissions = json.load(f)
			if isinstance(submissions, list):
				return submissions
	except:
		pass
	return []

def save_submissions(submissions):
	try:
		with open(_submission_file, 'w') as f:
			json.dump(submissions, f)
	except:
		pass

_submissions = load_submissions()

"""
Extra data keys for capture dictionary.
"""
WIFI_SCAN_KEY = "ws"
SSID_KEY = "ss"
BSSID_KEY = "bs"
CHANNEL_KEY = "ch"
RSSI_KEY = "rs"
SECURITY_KEY = "sc"
HIDDEN_KEY = "hd"
"""
End Extra data keys for capture dictionary.
"""

"""
Capture dictionary keys.
"""
VERSION_KEY = "v"
CAPTURE_DATA_KEY = "cd"
SERIAL_NO_KEY = "sn"
NONCE_KEY = "n"
MAC_KEY = "m"
EXTRA_DATA_KEY = "e"

def capture_validate(capture):
	try:
		if VERSION_KEY not in capture: return False
		if Version(capture.get("v")) < "1.0.0": return False
		if CAPTURE_DATA_KEY not in capture: return False
		capture_data = capture[CAPTURE_DATA_KEY]
		if SERIAL_NO_KEY not in capture_data: return False
		if NONCE_KEY not in capture_data: return False
		if MAC_KEY not in capture_data: return False
		return True
	except Exception as e:
		print("failed to check capture: ", e)
		return False

def captures_get_unsubmitted():
	_captures = load_captures()
	unsubmitted = []
	for capture in _captures:
		if not submission_check_capture(capture):
			unsubmitted.append(capture)
	return unsubmitted

def next_capture():
	unsubmitted_captures = captures_get_unsubmitted()
	if len(unsubmitted_captures) == 0:
		print("No un-submitted captures found")
		return None
	return unsubmitted_captures[0]

def submission_check_capture(capture: dict):
	global _submissions
	capture_data = capture.get(CAPTURE_DATA_KEY, {})
	capture_mac = capture_data.get(MAC_KEY)
	for submission in _submissions:
		if submission.get(MAC_KEY) == capture_mac:
			print("capture already submitted: ", capture_mac)
			return True
	return False

def submission_append_capture(capture: dict, response = None):
	global _submissions
	capture_data = capture.get(CAPTURE_DATA_KEY, {})
	submission = {
		MAC_KEY: capture_data.get(MAC_KEY),
		"response": response
	}
	_submissions.append(submission)
	save_submissions(_submissions)

class CaptureResult:
		SUCCESS = 1
		AUTHENTICATION_FAILURE = -3
		UNKNOWN_FAILURE = -2
		ERROR = -1

async def try_submit_captures(captures: list):
	url = "/api/badge/capture-v2/"
	data = {"captures" : [], "app_rev": app_version.as_string(), "fw_rev": os.uname()[2]}
	for capture in captures:
		capture_data = capture.get(CAPTURE_DATA_KEY, {})
		data["captures"].append({"sn": capture_data[SERIAL_NO_KEY], "rand": capture_data[NONCE_KEY], "hmac": capture_data[MAC_KEY]})
	try:
		response = await post(url, json=data)
		if response.status_code == 403:
			return CaptureResult.AUTHENTICATION_FAILURE
		if response.status_code != 200 and response.status_code != 201:
			return CaptureResult.UNKNOWN_FAILURE

		results = response.json().get("results", [])
		all_ok = True
		for i in range(len(captures)):
			if i >= len(results) or results[i].get("result") != "success":
				all_ok = False
				continue
			submission_append_capture(captures[i], results[i])
		if all_ok:
			return CaptureResult.SUCCESS
		return CaptureResult.UNKNOWN_FAILURE
	except Exception as e:
		return CaptureResult.ERROR

