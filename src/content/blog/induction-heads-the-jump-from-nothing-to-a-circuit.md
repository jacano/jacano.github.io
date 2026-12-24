---
title: 'Induction heads: how a network learns to use its context'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'How a small network learns to use what it has just read, without changing a single weight.'
---

Tell a chatbot that your dog is called Zumbo. Ten messages later, ask for the name of your dog, and it answers "Zumbo". It did not learn that in its training, and nothing inside it has changed since then. So where did it learn it?

It learned it from the conversation itself. To see where that ability comes from, I trained a small network from zero and waited for the moment when it appears. You do not need to know machine learning to follow it.

## Two kinds of memory

A network like this has 2 places to find an answer.

The first is its _weights_, the numbers that training adjusts. They hold what it learned in the past, and after the training they do not change.

The second is its _context_, the text it has in front of it now. It is new every time, and it is gone when the text ends.

I wanted a task where the first memory is useless, so I used a walk.

You go for a walk in a town you do not know, and you name the things you pass. The next day you take the same walk again:

```
day 1:  tree bench bakery fountain church statue bridge school
day 2:  tree bench bakery fountain church statue bridge school
```

On day 1 you cannot know what comes next. On day 2 you can, because you have already passed it.

The network reads the 2 days one after the other, as a single list. At each word it has to say the next one. Each word is a _token_, and there are 96 different ones. Every walk is a new random list, so there is nothing to memorize from one to the next. On day 1 the next word is pure luck. On day 2 the answer is always there, a few places back, for a network that knows how to look.

## The moment it learns to look

![2 panels against tokens seen. Above, the loss on day 1 never goes below 4.6, while the loss on day 2 falls from 4.6 to 0.4 by about 4.5 million tokens. Below, the attention that one head gives to the right place rises from 0.03 to 0.9 at the same time.](/blog/induction-birth.svg)

*Figure 1. Above, how wrong the network is on each day: 4.6 is a blind guess and 0 is perfect. Below, how much one part of the network looks at the right place.*

For the first 2.5 million tokens, the network does little more than guess. Then the line of day 2 falls. At the end it gets 99.9% of those words right. The line of day 1 never improves, because nobody can learn luck.

The lower panel shows the reason. At the same moment, one part of the network starts to look at the right place.

## The trick

How would you do it by hand? You are at the `bench`. You go back to the last time you passed the `bench`, and you check what came after it.

The network does the same, with a tool called _attention_. Attention lets each word look back at the earlier ones and take information from them. The tool is there from the start, because it is part of the design. What the network has to learn is where to look.

It finds a trick with 2 steps:

![The walk tree, bench, bakery, on 2 days. In step 1, a head in the first block gives each word a note with the word before it, so the bakery of day 1 carries the note "after bench". In step 2, a head in the last block stands on the bench of day 2, finds the bakery with the note "after bench", and copies bakery as its answer.](/blog/induction-steps.svg)

*Figure 2. The 2 steps, with the start of the walk.*

1. **Leave a note.** Each word writes down which word came before it. The `bakery` of day 1 now carries the note "after bench".
2. **Find the note.** When the network reads the `bench` of day 2, it looks for the note "after bench". It finds the `bakery` of day 1, and copies it.

The part that does the second step is called an _induction head_. Nobody programmed it. It appeared because it was the way to get the answers right.

The note must exist before anyone can look for it, so the steps cannot happen at once. The network needs at least 2 layers, one for each step. With 1 layer it gets 14% of the answers. With 2 it gets 93%, and with the 3 of this network, almost all of them.

## Is it really reading?

Perhaps it only counts places. To find out, I put 4 random words between the 2 days, and it still got everything right. Then I shuffled day 2, and it fell to 3%. It follows what the words say, not where they are.

I also turned parts of it off, one at a time. Without the part that leaves the notes, it falls from almost 100% to 9%. Without the part that looks for them, it falls to 0%. The other 4 parts matter much less: without any one of them, it still gets 82% or more.

## The idea to keep

The network did not learn any of those walks. It learned what to do with a walk it has never seen.

That is a different kind of learning. Training changes the weights, slowly, over millions of tokens. But one of the things that training can teach is how to use the context. After that, the network can pick up something new by reading it once, and no weight has to change. This is called _in-context learning_.

It is what happens with Zumbo. Researchers have found induction heads in large language models too, and they argue that this trick is behind much of what those models learn from a conversation. For models of that size it is still a hypothesis. My network is only a toy, but in it you can see the trick being born.

## Run it

You can watch it on your own computer. You need the .NET SDK 11 or newer. The first build downloads a few hundred megabytes, and then the training takes about 4 minutes. At the end it prints a new walk and the answers of the network.

```
git clone https://github.com/jacano/induction-heads
cd induction-heads
make run        # the network of this article
make control    # the same network with 1 layer
```

The full tables and the technical details are in the [README](https://github.com/jacano/induction-heads).

## Further reading

- [In-context Learning and Induction Heads](https://arxiv.org/abs/2209.11895) (Olsson et al., 2022) is the paper that studies them in large models.
- [A Mathematical Framework for Transformer Circuits](https://transformer-circuits.pub/2021/framework/index.html) (Elhage et al., 2021) explains the 2 steps in detail.
- [Grokking](/blog/grokking-from-memory-to-rule/) is the companion article: another small network, and another sudden jump.
