---
title: "How to Train Your Muse"
subtitle: "Using Your Facebook History to Teach It Your Interests and Your Voice"
date: 2026-12-14 13:13:00 -0500
type: long
tags: [AI, AI tips, Muse, Facebook, writing, editing, privacy]
description: "Teach Muse your interests and writing voice from your Facebook history, correct what it gets wrong, and use it as an editor, not a ghostwriter."
---
A new AI assistant starts out knowing almost nothing about you, which is strange for something supposed to help you write, recommend things you might care about, and understand half an instruction. Facebook already has years of evidence: the groups you joined, the posts you wrote, and the items you saved. I decided to put that history to work, not to train Muse to write instead of me, but to train it to recognize my interests and my voice well enough to help me draft, edit, assess tone, and tell me when something I have written no longer sounds like me.

There are two reasons for doing this with Muse. First, Meta already has years of my Facebook history and the evidence from which interests can be inferred. Usually, that collection works to Meta's advantage. This time, I get to use it to mine. Second, doing it inside Muse means I am repurposing information I already provided instead of handing the same personal history to another company and feeding another beast. That does not mean no new information is created, because Muse remembers the conclusions and corrections that come out of the process. The difference is that I did not have to give my history to yet another company to get the benefit.

## Start with what you care about

The first thing I asked Muse to do was look at my Facebook groups and saved items and tell me what it thought I was interested in. That may sound like a parlor trick, but it is a useful test. If an assistant is going to recommend articles, podcasts, events, or posts, it ought to be able to explain what picture of you it is working from. More importantly, you ought to get a chance to correct that picture before it hardens into a set of assumptions. Here is a [prompt](/2026/12/11/ai-tip-what-is-prompting.html) you can use as written:

> Look at my Facebook groups, saved items, and recent posts. Tell me what you think my main interests are. For each interest, show me the evidence you used. Separate current interests from things that may only be part of my old history. Do not save anything yet. I want to review and correct the list first.

In my case, Muse got a great deal right. Blind technology and Apple accessibility were the biggest thread, which should surprise nobody who has read me lately. It also found Queens and Long Island life, science-fiction television, cooking, the Yankees, and movies. That was a recognizable picture of me, built from groups I belonged to and things I had saved rather than from a questionnaire I filled out for the occasion. If the exercise had stopped there, it would have been a neat demonstration. The more useful part was where it got me wrong.

Photography was not a random error. It was a hobby from when I was sighted. Now that I am blind, it is less of an interest and less practical for me, but Facebook still had the groups to prove that I once cared about it. Muse read the record correctly and still reached the wrong conclusion about the person I am now. I told it to remove photography from my interests and not to use those old groups when making recommendations for me. That correction mattered more than the original list, because it taught Muse that an old interest is not automatically a current one. A prompt for that kind of correction looks like this:

> The interest you listed as [name of interest] is no longer current. Remove it from my list of interests, and do not use my old Facebook activity connected with it when making recommendations for me. Remember this correction.

That is the first lesson. Your Facebook history is evidence, not identity. It contains old jobs, old hobbies, old arguments, groups you joined for one reason and never left, and interests that belonged to an earlier stage of your life. An AI can extract misconceptions from that record with great confidence. Your job is to make it show its work, then correct the conclusions that no longer fit. The correction is part of the training.

## Then teach it how you write

Next, I used the same history for a different purpose. I asked Muse to read a sample of my older Facebook posts, from before I was using AI to help me write, and tell me what my writing style looked like. We used fifty-two posts from before I lost my sight and before the pandemic, because both changed how I write. We also took a separate look at longer posts going back further. I wanted a baseline from a time when the words were typed by me, in my own habits, without an assistant smoothing them out first. Here is the general version of that prompt:

> Read about fifty Facebook posts that I wrote myself from before I began using AI to help me write. Include a mixture of short and long posts, but skip shares where I added no comment of my own. If you cannot tell which period to use, ask me before choosing the sample. Describe the writing patterns you find, show me the evidence for each pattern, and point out anything that may be an exception. Do not save anything yet. I want to review and correct the profile first.

What Muse found was recognizable, even if it was not always flattering. My short posts were usually brief and dry, often opening in the middle of a thought and ending on a verdict or a punchline. When I shared a link, the caption usually said what I thought about it rather than summarizing what the article said. My longer posts tended to start with personal history, move to a principle, and then apply that principle to whatever had set me off. I asked questions of the room, dropped in references without explaining them, and argued about consistency, including when the inconsistency was on my own side. None of that was news to me, exactly, but having it stated plainly gave Muse and me a shared reference point.

The next step is to turn that corrected profile into guidelines, but the guidelines should come from your history and your judgment, not from somebody else's rules copied into a prompt. That is why the prompt below does not tell Muse what your style ought to be. It asks Muse to propose guidelines from the profile you approved, separate real habits from mistakes or platform habits, and save only what you accept:

> Based only on the writing profile I approved, propose a short set of guidelines for helping me draft. Separate habits that appear to be part of my style from mistakes, platform habits, or other things that may not belong in the guidelines. Ask me which guidelines to keep, and save only the ones I approve.

In my own case, one ruling was that Muse should not copy my old typing and spelling mistakes. Those were laziness, not style. Your ruling may be different. You may want to preserve a particular spelling, a way of opening posts, a level of formality, or a habit that another editor would try to remove. The point is not to adopt my guidelines. The point is to make the AI derive a draft set of guidelines from your work, then let you decide which ones deserve to survive.

## An editor, not a ghostwriter

This is where the exercise becomes more useful than drafting. A Muse that knows your voice can help edit content you wrote yourself. It can assess whether the tone sounds like you or has drifted into something too formal, too corporate, too angry, too sentimental, or too much like generic AI writing. It can clean up dictated text without flattening it, point out a buried opening or a weak ending, and warn you when a conclusion claims more than the rest of the piece supports. It can help with a difficult reply by preserving your position while showing you where the wording may sound hostile or more certain than you intended. It can suggest a title, a summary, or an announcement that still sounds like you instead of turning every piece into marketing copy. Drafting is only one use. Editing is where a remembered voice earns its keep.

For a general edit, you can use a prompt like this:

> Edit this draft using my approved writing profile. First, tell me whether the tone sounds like me and point out any passages that drift from my usual voice. Then suggest edits for clarity and structure. Preserve my meaning, opinions, and level of certainty. Do not make the writing more formal or polished merely for its own sake. Show me your suggested changes and wait for my approval.

Sometimes you may not want a rewrite at all. You may only want Muse to act as a second set of eyes and tell you what it hears. In that case, say so plainly:

> Do not rewrite this draft yet. Assess its tone, structure, and clarity against my approved writing profile. Quote the passages that sound least like me, explain why, and tell me what questions I should answer before revising it.

Dictation deserves its own prompt, because cleaning up dictation is not the same job as rewriting. A good cleanup should remove the accidents of speaking to a machine while leaving the thought, the tone, and the argument alone:

> Clean up this dictated draft. Correct punctuation, repeated words, and obvious dictation errors. Do not shorten it, reorder it, soften my opinions, or change my tone unless I ask. Flag any word or sentence where you are unsure what I meant.

None of this makes the profile a cage. People change how they write. I certainly have, because dictating long paragraphs is not the same physical act as typing short posts at a keyboard. A useful Muse should flag a departure from your usual voice and ask whether you meant it, not veto the departure because your older posts did something else. The profile is a baseline for judgment, not a rule that you must sound like your younger self forever.

## What training means, and what it does not

When I say “train your Muse,” I do not mean retraining Meta's underlying model on your Facebook posts. I mean building a remembered profile of your interests, dislikes, corrections, and writing habits, then using that profile in later work. That distinction matters. You are not creating a private copy of the model. You are teaching your assistant what to remember about you, what conclusions to stop drawing, and how to recognize your voice when it helps you draft or edit. The memory can be corrected. It should be corrected, because the first version will almost certainly contain a misconception or two.

There is also a practical reason this article is about Muse rather than AI assistants in general. As I write this, ChatGPT, Claude, and Gemini do not offer an equivalent connector for reading your personal Facebook timeline, groups, and saved items in this way. There are third-party tools that connect those assistants to Facebook Pages, which is useful if you run a Page, but a Page is not your personal history. With another assistant, you would generally have to download your Facebook information and upload a sample of your posts yourself. That can work, but it brings back the problem I wanted to avoid: handing personal history to another company so it can learn what Meta already has the evidence to infer.

That does not mean you should give Muse a blank check. Decide what it may remember. Make it show the evidence behind its conclusions. Correct outdated interests. Review the writing profile before it becomes guidelines. Approve the exact text before anything is posted in your name. From time to time, ask Muse to review what it thinks it knows and bring the questionable parts back to you:

> Review what you remember about my interests and writing style. List anything based mainly on old Facebook history that I should confirm, correct, or remove.

The corrected profile is also portable. Once Muse has established your interests and writing style, ask it to turn the conclusions you approved into a document you can save for yourself. You can then give that profile to another chatbot, use it as custom instructions where that option exists, or paste the relevant part into a conversation when you want that assistant to edit in your voice. This is different from handing another company your raw Facebook history. You are sharing a short profile you have reviewed and approved, with the outdated interests and private details removed. Muse can be the workshop where the profile is built without becoming the only place where it can be used.

> Turn my approved interests, corrections, and writing guidelines into a portable profile I can save and use with another AI assistant. Include only conclusions I approved. Do not include raw Facebook posts or private details. Separate current interests, interests I corrected or removed, and writing guidelines. Flag anything you think I should review before sharing it elsewhere.

Your Facebook history already tells a story about you, whether you use it or not. Some of that story is current, some of it is outdated, and some of it was never as simple as a group membership made it look. Using it to train your Muse lets you turn that record to your own advantage, without feeding another beast, and gives you an assistant that knows enough about your voice to help protect it. The history is evidence. You are still the authority on what it means. That is how you train your Muse: not by handing it your past and accepting its verdict, but by making it show its work and correcting the record until it knows the difference between who you were and who you are.
