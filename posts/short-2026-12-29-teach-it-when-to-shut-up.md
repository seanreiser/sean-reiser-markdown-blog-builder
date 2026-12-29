---
layout: post
title: "Teach It When to Shut Up"
date: 2026-12-29 13:42:00 -0500
type: short
tags: [AI, agents, judgment]
---

[Machine Learning Mastery published a walkthrough today](https://machinelearningmastery.com/teaching-ai-agents-to-say-i-dont-know-abstention-and-escalation-in-python/) on teaching AI agents to say I don't know, and the code is not the interesting part. The interesting part is the decision underneath it. Instead of answering or failing, their agent routes every question four ways. Answer when confidence is high and nothing conflicts. Ask for clarification when the question is ambiguous. Escalate to a human when the documents it retrieved contradict what the model already believes. Refuse when the information is missing or confidence is too low. In their test, two documents were deliberately poisoned, one claiming the Meiji Restoration happened in 1920, and the agent caught both and escalated instead of repeating them. Asked the exact price of a bowl of ramen in Osaka in 1894, it dropped its confidence to zero and asked for clarification rather than inventing a price.

That is a small toy system, five Wikipedia summaries and six test questions, and the authors say so. But the shape of it is the whole game. Knowing when to shut up is the unsolved problem of proactive AI, and the answer is not better prompting. It is deciding in advance what the machine may answer on its own, what it must ask about, what goes to a human, and what it refuses outright. [I wrote yesterday](https://seanreiser.com/2026/12/28/the-year-ai-started-prompting-us.html) about building those rules first, because everything here goes out under my name. This is the same rule, written as code instead of as an agreement between me and my agent. The agreement came first. The code is catching up.
