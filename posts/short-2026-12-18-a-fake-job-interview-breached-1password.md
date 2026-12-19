---
title: "A Fake Job Interview Breached 1Password"
date: 2026-12-18 12:00:00 -0500
type: short
tags: [security, 1Password, breach]
---
A 1Password developer was approached on LinkedIn about a job, took a coding test on a personal computer, and the test was carrying malware. Within days the attacker had stolen a company access token, slipped their own code into a production service, and downloaded customer account records, names and emails, before being shut down 24 minutes later.

Here is the part that matters. They got inside a password manager company and still could not read a single customer's passwords, because 1Password is built so it never holds the keys. The break-in was bad. The design kept it from being a disaster.

[BleepingComputer has the story](https://www.bleepingcomputer.com/news/security/1password-links-november-security-breach-to-fake-job-interview/).
