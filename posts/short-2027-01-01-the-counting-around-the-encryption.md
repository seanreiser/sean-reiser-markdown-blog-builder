---
layout: post
title: "The Counting Around the Encryption"
date: 2027-01-01 15:06:00 -0500
type: short
tags: [privacy, encryption, whatsapp]
---

[Symbolic Software reverse engineered WhatsApp for Mac](https://news.sulat.com/2026/12/31/whatsapp-metadata-logging/) and found one analytics record with 198 fields for a single conversation. It can count messages each way, how fast you open them, how often you view the other person's profile, and whether they were in your contacts when the chat began. Forty fields cover disappearing messages, including ones that expired unread. The encryption itself was not broken. The counting happens around it.

Picture a journalist who gets fifty tips in a month. She adds one sender to her contacts and spends two hours on calls with that person. Nobody needs to read a single message to pick out which chat mattered. The same shape works for anyone: the lawyer you suddenly message daily, the doctor whose profile you keep opening, the ex whose disappearing messages you let expire unread. The words stay private. The pattern of the relationship does not.

The honest caveat is that the record sits behind a switch that defaults to off, and nobody has shown it being uploaded. But it is not a setting you control, and Meta has not said whether it is on for anyone. A privacy product building a 198-field tally of your relationships, waiting on a switch only the company can flip, is worth knowing about even while the switch is off.
