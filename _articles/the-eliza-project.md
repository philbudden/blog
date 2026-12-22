---
title: "The Eliza Project: An Experiment in AI Delegation"
date: 2026-11-30
summary: "An experiment in building a personal AI assistant that learns from experience, and revisiting delegation as its capabilities change."
tags:
  - ai
  - delegation
  - responsible-ai
  - judgment
draft: false
layout: article
social_image: /assets/social/the-eliza-project.png
social_image_alt: "The Eliza Project: An Experiment in AI Delegation — building a personal AI assistant that learns from experience"
---

# The Eliza Project: An Experiment in AI Delegation

I was rewatching the first _Iron Man_ film recently and found myself wondering how close I could get to building something like JARVIS. What appealed to me was the idea of an assistant that could already be working on something when I spoke to it, and knew enough about me to understand why it mattered. I think there’s a surprising amount of that idea I can try to build.

When I ask an AI to help me today, I’m usually there to start the work and decide what happens next. With a local-first personal assistant, I’d like to hand over an objective and come back later to find the work has moved on. I hope she’ll learn enough about my priorities and how I work to put today’s correction to use on a similar task next week. I’m naming my assistant Eliza, after Eliza Cassan in the _Deus Ex_ games.

A lot of my work on responsible AI adoption starts from a conviction that AI should extend what we can do while we keep responsibility for what we think and decide. That’s why I developed the [Practical Delegation Test (PDT)](https://philipbudden.co.uk/practical-delegation-test/), to help decide what work to hand over to AI and under what conditions. Eliza gives me a way to put my own framework to work on a question I haven’t had to answer in quite this form before. Once an assistant starts learning from the work I give her, how do I tell whether the terms I set still make sense?

## A responsibility that survives the conversation

I can imagine starting the day with a briefing that reminds me about a commitment I'd made because it's now due. Eliza would need to carry the commitment forward after the conversation and learn enough about my priorities to judge when it's worth bringing to my attention.

If I'd asked Eliza to keep an eye on my backup process, I might hear about a failed job after she'd already checked the records she was allowed to read. I'd want her to explain what went wrong and suggest a fix. Before deciding whether to act, I'd also need to know which checks were still outstanding.

I don't have a fixed specification for a finished Eliza. I'd start with a few useful responsibilities and let the work itself show what to develop next. Part of the appeal is that Eliza might help make those decisions by showing me where she keeps running into the same limitation.

## When is it worth changing a delegation decision?

The PDT asks whether I can describe the outcome clearly and verify it at a cost that makes delegation worthwhile. It also asks what judgement must stay with me and where the uncertainty goes. If doubt remains, I need to know where it will surface and who is in a position to deal with it. I set out the reasoning in [Delegating Work to AI](https://philipbudden.co.uk/practical-delegation-test/delegating-work-to-ai/) and the working questions in the [practitioner guide](https://philipbudden.co.uk/practical-delegation-test/applying-the-practical-delegation-test/).

A new procedure could make a backup diagnosis quicker to check. A wrong diagnosis can be just as clearly explained as a correct one. I'd consider lighter review if Eliza's diagnoses held up across different failures and she escalated cases she couldn't resolve. I'd still need a way to check them without repeating the work. If a revision introduced errors that the existing checks would miss, I might retain the current scope with stronger checks, narrow it or take the work back. Even strong diagnostic performance would leave a separate decision about retries. If an unnecessary retry could disrupt a running backup, I'd need checks proportionate to that consequence, including a way to tell when it's safe to retry and whether the backup then succeeded.

I'll use the PDT to set the scope and checkpoints for the first trial, which is a research task. How much of the framework I can put into practice within Eliza remains an open question. In the backup example, I could decide that she may investigate a failure and needs my approval to retry the job. Software can enforce those conditions through read-only access and an approval step. Recognising when missing records make a recommendation too uncertain calls for contextual judgement from Eliza. I've written about what the person at a checkpoint needs to be able to decide in [A Human in the Loop Needs a Job](https://philipbudden.co.uk/posts/a-human-in-the-loop-needs-a-job/).

## A framework and a privacy boundary

Local-first means running models locally where they can do the work. Cloud models are an option when the task permits it and the information is cleared for cloud use. If Eliza retrieves a private email and passes the text to a cloud model, keeping the mailbox on my own machine has done little to protect it. Sensitive information must stay local, including material retrieved through memory or a tool. I'll enforce that with technical controls where possible and withhold access to a service until I can keep its sensitive data local. I've written about how access shapes delegated authority in [AI Autonomy Needs Boring Operations](https://philipbudden.co.uk/posts/ai-autonomy-needs-boring-operations/).

I'm starting with an existing agent framework so I can spend more time on how Eliza learns and how to evaluate her work. Hermes Agent is my preferred foundation because it has a documented way for an agent to create and reuse skills. That gives me a mechanism to test in practice. The [Hermes skills documentation](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills) explains how it works.

## The first test is a small research job

Assessing public articles for relevance to my work on AI delegation, human judgement and autonomy is a useful place to start. I can give Eliza a fixed set and judge the same articles myself, then check whether her recommendations are sound and her reasons hold up. Once I've verified the workspace boundaries, I can use a cloud model for the trial with my correspondence and infrastructure outside its reach.

Eliza will do the first assessments herself, with the outcome specified and the method left to her. After reviewing her work, I'll give her feedback and ask her to derive a reusable skill from the experience. Once I've inspected it, I'll approve a specific revision and keep it fixed during evaluation. The proposed PDT mode is *executional use* because Eliza does the assessments. The proposed level is *checkpointed delegation* because I review her work and approve the skill.

Eliza will then assess unseen articles in a new session, without a reminder of the skill or my feedback. I'll give the same task to a separate Hermes setup with the same model and equivalent tools and settings. It will start without the skill, feedback or earlier session history. I'll compare both sets of results against criteria and judgements I've recorded in advance.

The skill has to carry over into the new session before it can make any difference. If the setup exposes evidence of skill selection, I'll look for whether Eliza found it on her own and check her assessments for signs that she applied it appropriately. Even if she follows it faithfully, the recommendations could get worse. An improvement would suggest the experience and feedback helped on this task, with other retained context potentially contributing. A small trial gives limited evidence about how reliably she'd perform and leaves open how a skill I'd written would compare. A recurring research brief would be a separate delegation decision. Before relying on one, I'd need a way to find and assess material she'd screened out.

A later trial will ask whether a procedure acquired with a capable cloud model helps a smaller model running locally. If the smaller model struggles to apply it, I'd like to understand what the original model was contributing that the skill couldn't supply.

## Keeping a public record

I'm writing this before the first trial so there's a record of what I set out to learn. I'll share where I had to step in and which delegations I would make differently with the benefit of experience. Eliza is for my own use, so I'll keep the personal setup private while sharing the lessons and components that can stand on their own.

The first trial is a step towards an assistant that gets more useful through working with me and can help develop the capabilities she needs. As her procedures and capabilities change, I want to see whether the checks and oversight I set up for an earlier assignment still catch the errors that matter. If they don't, the experience may expose something the PDT needs to address. Whatever the outcome, I want to be able to explain why the evidence supports keeping, narrowing, withdrawing or expanding the responsibility.

---

_Generative AI is a powerful tool. I openly use it to conduct research, challenge my thinking, generate drafts, and review my work. AI never owns what I think, or my personal judgement. Everything I publish is a reflection of my own thoughts and opinions._
