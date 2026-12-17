---
title: "Why Is the Emergency Alert System on the Internet?"
date: 2026-12-17 12:15:00 -0500
type: long
tags: [security, Justice Department, NemesIIS, critical infrastructure]
description: "Hackers copied phone numbers and text communications from the Justice Department's emergency alert system through an unpatched web flaw. Why was the database side of that system routable from the open internet at all?"
---
Hackers broke into the Justice Department's emergency alert system this month, the tool used to push crisis messages to federal personnel, and copied databases believed to hold employees' phone numbers and text communications, including data on federal law enforcement staff. They got in through NemesIIS, the critical Microsoft web server flaw patched on December 8, and the department only found out because an outside security firm spotted the attackers' own logs left exposed online. The department says the system was a legacy one already being retired. It is offline now.

I keep coming back to the same question I asked about the supermarket fridges in France. Why was this thing routable from the open internet at all? I understand an alert system has to reach people anywhere, but that is only half the system. Sending alerts is outbound. The other half, the database of phone numbers, message history, and user accounts, never needs to be reachable from the public internet. There should be an air gap, or at minimum a one-way wall, between the part that sends and the part that stores. Break into the sending side and you get an empty room. Instead, one unpatched web server flaw handed the attackers exactly the data you would want if you planned to send convincing scam texts to federal employees.

The attackers were not even aiming at it. They scanned thousands of the department's public endpoints and this was the door nobody was watching, because it was already marked for retirement. A system on its way out still holds live data, and "we were about to turn it off" is not a security plan.

[The Hacker News on the Justice Department breach](http://thehackernews.com/2026/12/hackers-breach-us-justice-department.html)
