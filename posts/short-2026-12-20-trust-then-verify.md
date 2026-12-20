---
title: "Trust, Then Verify"
date: 2026-12-20 08:38:00 -0500
type: short
tags: [AI, security, Anthropic]
---
Anthropic tested [four ways of using AI to find logic bugs](https://www.anthropic.com/research/finding-logic-bugs), the kind where nothing crashes and the program just quietly does the wrong thing. The fancy setups, AI-assisted fuzzing and symbolic execution, found none of the 21 test bugs. Plain code review, an agent reading the source and testing its own guesses, found 11. Then they pointed it at real code and it found previously unknown flaws in macOS, the Linux kernel, the Rust compiler, and a chip security module.

The lesson is not that AI replaces the security researcher. It is that the simplest setup won, and the agent had to prove each bug with a test a human could check. Trust, then verify. The uncomfortable part is that an attacker can run the exact same simple setup.
