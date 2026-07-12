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
      if file.endswith(".json"):
        with open(os.path.join(_captures_dir, file), 'r') as f:
          capture = json.load(f)
          if isinstance(capture, list) and len(capture) == 3:
            _captures.append(capture)
            print("Loaded capture: ", capture)
  except:
    print("Failed to load captures from ", _captures_dir)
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

_captures = load_captures()
_submissions = load_submissions()



def next_capture():
  for capture in _captures:
    if "v" not in capture: continue
    if Version(capture.get("v")) < "1.0.0": continue
    if "sn" not in capture: continue
    if "nonce" not in capture: continue
    if "mac" not in capture: continue

    if capture.get("mac") not in _submissions:
      return capture
  return None

def pop_capture(capture:dict):
  global _captures
  load_captures()
  if len(_captures) >= 1 and _captures[0] == capture:
    _submissions.append(capture.get("mac"))
    save_submissions(_submissions)

  url = "/api/badge/capture/"

class CaptureResult:
    SUCCESS = 1
    AUTHENTICATION_FAILURE = -3
    UNKNOWN_FAILURE = -2
    ERROR = -1

async def try_submit_capture(capture):
  url = "/api/badge/capture/"
  data = {"capture":{"sn": capture["sn"], "rand": capture["nonce"], "hmac": capture["mac"]}, "app_rev": app_version, "fw_rev": os.uname()[2]}
  try:
    response = await post(url, json=data)
    if response.status_code == 200 or response.status_code == 201:
      pop_capture(capture)
      return CaptureResult.SUCCESS
    if response.status_code == 403:
      return CaptureResult.AUTHENTICATION_FAILURE
    else:
      return CaptureResult.UNKNOWN_FAILURE
  except Exception as e:
    return CaptureResult.ERROR

