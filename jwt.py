# eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJkZWZvbiIsInJvbGUiOiJhZG1pbiJ9.SflKxwRJSMeKKF2QT4fwpMeJf36P
# │                   │ │                                           │ │                             │
# └───── Header ──────┘ └──────────────── Payload ─────────────────┘ └───────── Signature ─────────┘

# pip install python-jose[cryptography] passlib[bcrypt]

# Endpoint                          Student   Officer   Admin
# ────────────────────────────────────────────────────────────
# GET  /applications                  ✅*       ✅        ✅
# GET  /applications/{id}             ✅*       ✅        ✅
# POST /applications                  ✅        ✅        ✅
# PUT  /applications/{id}             ❌        ✅        ✅
# PATCH /applications/{id}/status     ❌        ✅        ✅
# DELETE /applications/{id}           ❌        ❌        ✅

# * Students only see their own applications

# POST /auth/register
# {
#   "username": "defon",
#   "email": "defon@helb.co.ke",
#   "password": "SecurePass1"
# }


# # Run all tests
# pytest tests/ -v

# # Run one file
# pytest tests/test_auth.py -v

# # Run one specific test
# pytest tests/test_auth.py::TestLogin::test_login_success -v

# # Run and show print statements
# pytest tests/ -v -s

# # Run and stop at first failure
# pytest tests/ -x

