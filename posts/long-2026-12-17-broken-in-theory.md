---
title: "Broken, in Theory"
date: 2026-12-17 12:00:00 -0500
type: long
tags: [AI, encryption, security]
description: "A mathematician says GPT-6.3 Astra found a new attack on elliptic curve encryption in about 10 hours. The locks did not fall off the internet, but the direction matters."
---
A Tsinghua mathematician says he used GPT-6.3 Astra to find a [new attack on elliptic curve encryption](https://www.privacyaffairs.com/ai-elliptic-curve-attack-paper/) in about 10 hours. That is the math under Bitcoin, much of the web, and some messaging apps, so the headline version sounds like the locks just fell off the internet. They did not.

At the 256-bit key size people actually use, his method needs about 8.4 million times more work than the best existing attack, and neither one is practical. The paper is mostly AI-written, has had no peer review yet, and by his own account no part of it has been both checked and understood by a human. Cryptographers are still taking it seriously because his method gets relatively cheaper as keys get longer. Improve it enough, and someday the lines cross.

This is why I keep saying encryption should be pluggable. The post-quantum replacements are well known and tested. Swapping one algorithm for another should be a configuration change, not a rebuild of the whole system. The math is going to keep moving, now at AI speed. Systems built to change algorithms get to shrug. Systems built around one algorithm forever get an emergency project. I will write more soon on what broken actually means here, because it is not what most people think.
