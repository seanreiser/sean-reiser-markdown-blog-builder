---
title: "AI Tip: Say It Once, as a Standing Rule"
date: 2026-12-28 09:00:00 -0500
type: long
tags: [AI, AI tips]
description: "A standing rule is an instruction you give your agent once and expect it to keep, so you stop repeating yourself and start building on what it already knows."
---
If you find yourself giving your agent the same instruction for the third time, that instruction does not belong in the conversation anymore. It belongs in the agent's memory, where it can do its work without you standing over it. That is a standing rule. It is not a special feature with a settings page, at least not in my setup. It is a prompt that stays in place after the conversation that produced it has scrolled away. You say it once, in plain words, and from then on the agent is supposed to act as if you had said it again every time the situation comes up. The difference sounds small. In practice it is the difference between using a clever tool and having an assistant who knows how you like things done.

Mine has a fair number of them by now, and the earliest one readers of these tips will recognize is the [list-labeling rule](https://seanreiser.com/2026/12/16/ai-tip-make-your-ai-label-its-lists.html). Every list comes back with Item 1, Item 2, and so on down the line, because I told it once that I need a handle I can point at, and I have not had to ask again. A more serious one governs anything that leaves my hands. My agent never sends a message in my name until it has shown me the exact text and I have said go. That rule has saved me from more than one draft I would not have sent, and it cost me one sentence to set up. Notice what the two rules have in common. Neither one is about the task in front of us. Both are about how every task of that kind should go, today and next month.

Setting one up takes about as long as reading this paragraph. Say the rule the way you would say it to a person you were training, and say plainly that it is meant to last. It helps to name the situation where the rule applies, because a rule with no edges will eventually be applied somewhere you never meant it to go. It also helps to say what the agent should do when the rule and your immediate request pull in opposite directions. I tell mine to stop and ask, which has the virtue of surfacing the conflict instead of burying it.

> Remember this as a standing rule. Whenever you give me a list, label the items Item 1, Item 2, and so on, so I can refer to them by number. If a later request of mine seems to conflict with this rule, ask me before you set the rule aside.

Every so often, ask the agent to read its rules back to you. This is not vanity. Rules accumulate the way clutter does, one reasonable decision at a time, and a rule that made sense in October may be quietly steering work in December long after the reason for it has passed. Hearing the whole set out loud also catches the rule the agent wrote down slightly wrong, which is a different problem from the rule it never learned at all. You cannot correct a misunderstanding you have never heard stated.

> Tell me the standing rules you have for me, one at a time, in the words you have them stored. Do not summarize them. I want to hear exactly what you think I asked for.

The last habit is the one that makes the others compound. When your agent gets something wrong, resist the urge to fix only the instance in front of you. If the same mistake could plausibly happen again, the correction belongs in the rule, not just in the repair. Say what went wrong and what should happen next time, and have the agent update the standing rule to match. That is how an agent gets better at working for you specifically, as opposed to getting better in general, which is the model company's job and not yours. Your job is the local knowledge. A standing rule is where the local knowledge lives, said once and kept, so the next conversation starts from everything the last one taught it.
