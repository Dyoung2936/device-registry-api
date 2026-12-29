# Device Registry API — Full CRUD Evidence

Course: BE106 — Unit 3
Challenge: Full CRUD Walkthrough
Environment: Kali Linux, Flask, SQLite, curl
Branch: feature/unit-3-device-model

## 1. Project overview

Core resource: Devices.

Authentication: JWT Bearer tokens using HS256.
Authenticated identity: g.user_id.

Database relationship:
Device.user_id references users.id.

Blueprints:
- main: health and hello
- auth: registration, login, profile, admin
- devices: CRUD, pagination, validation, ownership

## 2. Registration and login

Test account:
crud-walkthrough-1798562794@example.test

User ID: 10

Registration:
POST /auth/register
HTTP 201 Created

Login:
POST /auth/login
HTTP 200 OK

JWT captured locally. Token intentionally excluded.

## 3. CREATE — POST /devices

Device created:
- ID: 20
- Owner: 10
- Name: CRUD Walkthrough Laptop
- Type: laptop
- Manufacturer: HP
- Model: Laptop 15
- Operating system: Kali Linux

Response body confirmed:
"message": "Device created successfully."

Note: The original POST command did not include -i,
so its HTTP status line was not captured.

## 4. READ — GET /devices/20

HTTP 200 OK

Returned device matched the submitted information.
Owner ID: 10.

## 5. UPDATE and DELETE

Owner PATCH and DELETE operations were performed
during the CRUD walkthrough.

Reported results:
- PATCH: HTTP 200
- Follow-up GET: updated device returned
- DELETE: HTTP 200
- Final GET: HTTP 404 DEVICE_NOT_FOUND

The complete raw PATCH and DELETE response bodies
were not retained in the available transcript.

## 6. Authentication and ownership security

Unauthenticated GET:
GET /devices/<device_id>

HTTP 401 UNAUTHORIZED.

Authenticated non-owner:
User B attempted GET, PATCH, and DELETE against
User A's device.

Expected and reported result for all three:
HTTP 404 DEVICE_NOT_FOUND.

The owner subsequently retrieved the device.
It remained unchanged and available.

This demonstrates non-enumerating 404 behavior.

## 7. Nonexistent device

Request:
GET /devices/999999

Captured result:
HTTP 404 NOT FOUND

{
  "code": "DEVICE_NOT_FOUND",
  "errors": {},
  "message": "Device not found."
}

This is a missing-resource response, not an
authentication failure.

## 8. Administrator authorization

Endpoint:
GET /auth/admin/ping

Normal user:
HTTP 403 FORBIDDEN

{
  "code": "FORBIDDEN",
  "errors": {},
  "message": "Administrator access is required."
}

Administrator:
User ID: 4
Email: admin-test@example.test

HTTP 200 OK

{
  "message": "Admin access granted.",
  "user": {
    "email": "admin-test@example.test",
    "id": 4,
    "role": "admin"
  }
}

## 9. Pagination

Endpoint:
GET /devices?page=1&per_page=2

Captured result:
HTTP 200 OK

{
  "items": [
    {
      "id": 20,
      "user_id": 10,
      "name": "Security Walkthrough Device",
      "device_type": "laptop",
      "manufacturer": "HP"
    }
  ],
  "page": 1,
  "pages": 1,
  "per_page": 2,
  "total": 1
}

The response returned one item, within the requested
limit of two, and included all pagination metadata.

An earlier multi-page test using User A's account
reported 15 devices and three pages at five devices
per page.

Outstanding evidence:
- Page 99 returning HTTP 200 and empty items.
- per_page=100 returning HTTP 400.

These two live responses were not captured.

## 10. Error handling

Standard error envelope:

{
  "code": "ERROR_CODE",
  "message": "Human-readable explanation.",
  "errors": {}
}

Implemented error handling:

- 400: VALIDATION_ERROR
- 401: UNAUTHORIZED / INVALID_CREDENTIALS
- 403: FORBIDDEN
- 404: ROUTE_NOT_FOUND / DEVICE_NOT_FOUND / USER_NOT_FOUND
- 405: METHOD_NOT_ALLOWED
- 409: EMAIL_ALREADY_REGISTERED
- 500: INTERNAL_SERVER_ERROR

Global Flask handlers:
404, 405, 500.

405 and 500 handlers were implemented but their
live responses were not captured.

## 11. Registered routes

Main:
- GET /hello
- GET /health

Auth:
- POST /auth/register
- POST /auth/login
- GET /auth/me
- PATCH /auth/me
- GET /auth/admin/ping

Devices:
- POST /devices
- GET /devices
- GET /devices/<int:device_id>
- PATCH /devices/<int:device_id>
- DELETE /devices/<int:device_id>

All expected application routes appeared in
the Flask route listing.

## 12. Git history

Branch:
feature/unit-3-device-model

Recent commits:

ccff4e8 Add pagination to GET /devices with validation and metadata
25d816e Harden device ownership and standardize JSON error responses
b75d02e Add device update and delete endpoints
fa521ac Implement device create, list, and read endpoints
604acfe Add User-Device SQLAlchemy relationships

Last verified working tree:
Clean.

No application changes were required for
the CRUD walkthrough.

## 13. Final assessment

The Device Registry API demonstrates:

- Device creation, retrieval, updating and deletion.
- JWT authentication.
- Resource ownership enforcement.
- Non-enumerating 404 responses.
- Role-based administrator protection.
- Consistent JSON error responses.
- Paginated device listings.
- Organized Flask blueprints.

This document distinguishes directly captured
responses from summarized or outstanding tests.
