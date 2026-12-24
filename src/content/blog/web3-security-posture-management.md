---
title: 'From audits to continuous posture: why Web3 needs W3SPM'
date: '2026-07-15'
tag: 'Web3 Security'
excerpt: 'An audit tells you that a system was safe on the day somebody checked it. The system keeps changing after that day.'
---

A company publishes a Web3 product, a program that holds money on a public blockchain. Before the launch, experts review the code and find it safe. Months later, somebody steals the money, and the code that they reviewed has not changed.

How can both things be true? Because the review, called an audit, looks at the system on one day, and the system keeps changing after that day.

## What the audit sees

The rules of a Web3 product live in _smart contracts_, programs that move money on their own when their conditions are met. An audit is a careful review of that code by experts, and it is worth having.

But a contract does not work alone. Around it there are parts that people can change on any day:

- the **signers**, the people whose keys approve an operation;
- the **permissions**, which say who can do what;
- the **timelocks**, which force a wait before a change takes effect;
- the **oracles**, which bring in data from outside, such as a price.

Imagine that a transfer needs 3 signatures out of 5. After the audit, one of the 5 people leaves the company, and nobody removes that key. Not one line of the contract has changed. The audit is still correct, and it no longer describes the system.

## The infrastructure matters too

A Web3 product also needs ordinary infrastructure: the website where people connect their wallet, the servers behind it, the cloud accounts, the place where the keys are stored, and the automatic steps that publish each new version.

The mistakes there are often simple ones. A server is open to the internet by accident. A password ends up in the code. An old account still has access. None of them is in the contract, but they can be just as serious. If somebody takes control of the website, they can show a user one operation and ask them to sign a different one, and the contract will do what the signature says.

An audit of the contract does not usually look at any of this.

![A line of time. The audit is a single point at the start. After it, a signer changes, a permission is added and a server is left open, and the audit covers none of them. Below, continuous checks cover the whole line, with the 3 changes in it.](/blog/w3spm-audit-vs-live.svg)

*Figure 1. The audit covers one moment. The changes come later.*

## Where the losses come from

The report State of Digital Asset Security for H1 2026 looks at where the money was lost. It attributes more than 75% of the losses to gaps in operations and configuration, and not to the contract itself. I read that as a sign that the infrastructure, and the mistakes around it, play an important part.

It also says how fast it happens. On average, 12 minutes pass between the attack and the moment when the loss cannot be undone.

That is very little time. Somebody has to see the alert, understand it, find the right people and act. An alert that arrives when the attack has started is usually too late. It is better to find the gap before anyone uses it.

## Check the live system

That is the idea of **Web3 Security Posture Management**, or W3SPM. The _posture_ of a system is how well protected it is right now, with the signers, permissions, servers and settings that it has today. To manage it means 3 things:

1. **Know what you have.** Keep a list of every part: the code, the infrastructure and what is running on the blockchain.
2. **Watch it as it is now.** Compare the live system with the rules that you set, all the time and not once a quarter.
3. **Check before, not after.** Test a change against those rules before it is published, and before anybody signs it.

I think the third one matters most, because of those 12 minutes. Before the signature, a mistake is a message on a screen. After it, it can be a loss.

This does not replace the audit. The audit finds mistakes in the code of the contract. Posture management finds dangerous changes in everything around it. I see them as two parts of the same work.

For a bank that moves into Web3, this is a new problem. The state that matters lives on a blockchain that the bank does not control, and it can change without a request that anybody in the bank has approved.

## My conclusion

An audit answers the question "was it safe when we looked?". I think we also need to ask "is it safe now?".

After any change, the first answer may no longer be true. The second one needs a check that runs all the time.

*I work on this at Dedge Security, which sells a platform for this kind of security, so read the argument with that in mind.*
