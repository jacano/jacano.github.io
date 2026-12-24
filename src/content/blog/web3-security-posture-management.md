---
title: 'From audits to continuous posture: why Web3 needs W3SPM'
date: '2026-07-15'
tag: 'Web3 Security'
excerpt: 'An audit tells you that the door was locked on the day somebody checked it. Who checks it today?'
---

Before a long trip, you check every door and window of your house, and you take a photo to prove it. A week later the photo still shows a locked house. But since then, somebody has opened a window to let in some air, and there is one more copy of the key.

The photo is not false. It is old.

In Web3, where programs hold money on a public blockchain, that photo is called an audit.

## What the audit sees

The rules of a Web3 product live in _smart contracts_, programs that move money on their own when their conditions are met. An audit is a careful review of that code by experts, and it is worth having.

But a contract does not work alone. Around it there are parts that people can change on any day:

- the **signers**, the people whose keys approve an operation;
- the **permissions**, which say who can do what;
- the **timelocks**, which force a wait before a change takes effect;
- the **oracles**, which bring in data from outside, such as a price.

Imagine that a transfer needs 3 signatures out of 5. After the audit, one of the 5 people leaves the company, and nobody removes that key. Not one line of the contract has changed. The audit is still correct, and it no longer describes the system.

![A line of time. The audit is a single photo at the start. After it, a signer changes, a permission is added and an oracle is replaced, and the photo shows none of them. Below, a continuous watch covers the whole line, with the 3 changes in it.](/blog/w3spm-audit-vs-camera.svg)

*Figure 1. The audit sees one moment. The changes come later.*

## Most losses come through the window

The report State of Digital Asset Security for H1 2026 looks at where the money was lost. It attributes more than 75% of the losses to gaps in operations and configuration: the doors and windows around the contract, not the contract itself.

It also says how fast it happens. On average, 12 minutes pass between the attack and the moment when the loss cannot be undone.

Think about what fits in 12 minutes. Somebody has to see the alert, understand it, find the right people and act. An alarm that rings when the thief is inside comes too late. You need to find the open window before anyone climbs through it.

## From a photo to a camera

That is the idea of **Web3 Security Posture Management**, or W3SPM. The _posture_ of a system is how well protected it is right now, with the signers, permissions and settings that it has today. To manage it means 3 things:

1. **Know what you have.** Keep a list of every part, from the code to what is running on the blockchain.
2. **Watch it as it is now.** Compare the live system with the rules that you set, all the time and not once a quarter.
3. **Check before, not after.** Test a change against those rules before it is published, and before anybody signs it.

The third one matters most, because of those 12 minutes. Before the signature, a mistake is a message on a screen. After it, it can be a loss.

This does not replace the audit. A camera at the door does not tell you if the lock is well made. You need somebody to study the lock, and something to notice that the door is open.

For a bank that moves into Web3, this is new ground. The state that matters lives on a blockchain that the bank does not control, and it can change without a request that anybody in the bank has approved.

## The idea to keep

An audit answers the question "was it safe when we looked?". The question that protects the money is "is it safe now?".

A system that changes every week needs somebody who looks every day.

*I work on this at Dedge Security, which sells a platform for this kind of security, so read the argument with that in mind.*
