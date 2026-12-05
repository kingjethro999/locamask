# LocaMask — project write-up (assignment notes)

## 1. Problem & objectives

Maps and websites can request a device's live location through the browser
(`navigator.geolocation`). That permission is all-or-nothing: a student
testing a geo-aware page, or a privacy-conscious user, cannot simply say
"tell the site I am near my school gate instead". Teams hit a related
problem in reverse — nobody should have to share a precise live fix when a
coarse, chosen area (8.84979°, 7.87825°) is enough for the task at hand.

**Objective:** a local tool — no server, no account — that lets the device
owner toggle the *reported* location between their real fix and chosen
nearby coordinates (e.g. the school-gate and brother's-school examples in
the brief, 8.95533°, 7.70401°), for websites and for local programs.

Success criteria: (a) one command toggles the mask; (b) a website reading
geolocation sees the masked coordinates; (c) local apps can query the same
state; (d) nothing leaves the machine; (e) limits (notably IP-based
location) are understood and documented, not hidden.
