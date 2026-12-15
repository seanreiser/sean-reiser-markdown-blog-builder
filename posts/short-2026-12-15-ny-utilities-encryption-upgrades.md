---
title: "Short post — December 15, 2026: New York orders utilities to speed up encryption upgrades"
topic: "New York orders utilities to speed up encryption upgrades"
date: 2026-12-15 06:29:00 -0500
type: short
tags: [security, encryption, post-quantum, New York, critical infrastructure]
---
New York is ordering its major electric, gas and steam utilities to speed up their encryption upgrades under an emergency order from the state Public Service Commission. Governor Hochul announced it Monday, citing AI-driven cyberattacks and warnings that advances in AI and quantum computing are shortening the time left to replace legacy encryption. The state also set aside 10 million dollars in cybersecurity grants for water and wastewater utilities, and Hochul called on Washington to restore federal cybersecurity support.

This is the part I keep coming back to. The threat is not just that attackers have better tools. It is that the math protecting the grid, the water supply and everything else has an expiration date, and that date keeps moving closer. New York is treating that as an emergency now, before something breaks, instead of after.

And here is the lesson for anyone building systems. The encryption algorithm you use should be pluggable. The post-quantum algorithms, the next generation, are well known and tested. Swapping them in should be a matter of plugging in the new algorithm, not a major rebuild of the whole system. If replacing your encryption means rebuilding everything around it, that is a design failure you will pay for later, probably under emergency conditions like these.
