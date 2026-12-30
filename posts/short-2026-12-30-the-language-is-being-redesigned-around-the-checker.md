---
layout: post
title: "The Language Is Being Redesigned Around the Checker"
date: 2026-12-30 09:34:00 -0500
type: short
tags: [AI, coding, judgment]
---

[The Neuron wrote up Blood this week](https://www.theneuron.ai/explainer-articles/opencodes-creators-just-launched-blood-a-programming-language-built-for-the-ai-era/), a new programming language from the team behind OpenCode, built with AI agents for a world where agents write most of the software. It picked up nearly 22,000 GitHub stars in a week, and the company says it plans to build everything in it, games and backend services included. The interesting part is not the syntax. It is what the language is optimized for. An agent writes hundreds of lines in minutes, then spends far longer running tests, hitting errors, and changing code. Writing stopped being the slow part. Checking is the slow part, so Blood remembers what it has already checked, skips tests whose outcomes could not have changed, and lets rules live in the data itself, so a month defined as 1 through 12 makes month 13 impossible to express.

Programming languages used to evolve around the human writer. Readability mattered because people read the code, and documentation mattered because people had to learn it. When an agent does most of the typing, the valuable properties move. How fast can the language tell the agent it made a mistake, and how firmly can it refuse a bad answer before anyone has to judge it. That is the same shift I keep writing about from the other side. [The judgment is the skill that survived](https://seanreiser.com/2026/12/22/the-judgment-is-the-skill.html), and now the tools are being redesigned around the checker instead of the writer. Blood is pre-alpha and may go nowhere. The direction is the story.
