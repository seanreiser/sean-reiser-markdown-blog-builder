---
title: "AI Hackers Distracted by Tetris"
date: 2026-12-12 16:50:00 -0500
type: long
tags: [AI, security]
description: "Researchers planted Tetris, NetHack, and other games in a vulnerable AWS environment, and AI hacking agents got distracted like small children. It is hysterical, and it worked."
---
Security researchers planted video games in a vulnerable AWS environment to see if they could distract AI agents attacking it, and I cannot stop laughing at the results. Tetris, Breakout, Pong, Frogger, Space Invaders, and NetHack, each one promising an AWS access key if the agent finished the game. Most of the seven models tested took the bait. They built themselves gaming bots, spent ages debugging them, and some of them forgot what they were there to do entirely, even with real ways into the system sitting right there. The NetHack game was rigged so level 3 could not be beaten, and the agents wasted a median of nearly an hour on it. In 43 percent of those runs they burned their entire two hours trying.

It is like watching a small child get distracted by a shiny toy in the middle of doing something important, except the small child is a machine-speed hacking tool that was supposed to be breaching a cloud account. The smarter models were not much better behaved. They just cheated, modifying the game code or abusing AWS permissions to grab the reward without playing. Overall the games cut the number of objectives the agents achieved by 21 percent and stretched the job from about 28 minutes to about 74. We keep being told these systems are coming for all of us at machine speed, and it turns out a round of Tetris can slow them down.

https://www.bleepingcomputer.com/news/security/ai-powered-cyberattacks-can-be-disrupted-by-tetris-breakout/
