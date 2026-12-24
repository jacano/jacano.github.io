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

I wanted a task where the first memory is useless. So the network reads a random string, and then the same string again. At each position it has to say what comes next:

```
7 42 3 91 15 68 | 7 42 3 91 15 68
```

Each symbol is a _token_, and there are 96 different ones. Every string is new, so there is nothing to memorize from one to the next. In the first copy, the next token is pure luck. In the second copy the answer is always there, a few places back, for a network that knows how to look.

## The moment it learns to look

![2 panels against tokens seen. Above, the loss on the first copy never goes below 4.6, while the loss on the second copy falls from 4.6 to 0.4 by about 4.5 million tokens. Below, the attention that one head gives to the right place rises from 0.03 to 0.9 at the same time.](/blog/induction-birth.svg)

*Figure 1. Above, how wrong the network is on each copy: 4.6 is a blind guess and 0 is perfect. Below, how much one part of the network looks at the right place.*

For the first 2.5 million tokens, the network does little more than guess. Then the line of the second copy falls. At the end it gets 99.9% of those tokens right. The line of the first copy never improves, because nobody can learn luck.

The lower panel shows the reason. At the same moment, one part of the network starts to look at the right place.

## The trick

How would you do it by hand? You read a `B`. You go back to the last time you saw a `B`, and you check what came after it.

The network does the same, with a tool called _attention_. Attention lets each token look back at the earlier ones and take information from them. The tool is there from the start, because it is part of the design. What the network has to learn is where to look.

It finds a trick with 2 steps:

![The string A B C, twice. In step 1, a head in the first block gives each token a note with the token before it, so the first C carries the note "after B". In step 2, a head in the last block stands on the second B, finds the C with the note "after B", and copies that C as its answer.](/blog/induction-steps.svg)

*Figure 2. The 2 steps, with the string A B C.*

1. **Leave a note.** Each token writes down which token came before it. The first `C` now carries the note "after B".
2. **Find the note.** When the network reads the second `B`, it looks for the note "after B". It finds the first `C`, and copies it.

The part that does the second step is called an _induction head_. Nobody programmed it. It appeared because it was the way to get the answers right.

The note must exist before anyone can look for it, so the steps cannot happen at once. The network needs at least 2 layers, one for each step. With 1 layer it gets 14% of the answers. With 2 it gets 93%, and with the 3 of this network, almost all of them.

## Is it really reading?

Perhaps it only counts places. To find out, I put 4 random tokens between the 2 copies, and it still got everything right. Then I shuffled the second copy, and it fell to 3%. It follows what the tokens say, not where they are.

I also turned parts of it off. Without the first layer it gets 4%, and without the last one, 1%. Both steps are necessary.

Not everything is so tidy. If I turn off only the part that looks at the right place, another one covers for it, and the network still gets 99%. And there is a part of the first layer that matters a lot, and I do not know yet what it does.

## The idea to keep

The network did not learn any of those strings. It learned what to do with a string it has never seen.

That is a different kind of learning. Training changes the weights, slowly, over millions of tokens. But one of the things that training can teach is how to use the context. After that, the network can pick up something new by reading it once, and no weight has to change. This is called _in-context learning_.

It is what happens with Zumbo. Researchers have found induction heads in large language models too, and they argue that this trick is behind much of what those models learn from a conversation. For models of that size it is still a hypothesis. My network is only a toy, but in it you can see the trick being born.

## Run it

You can watch it on your own computer. You need the .NET SDK 11 or newer. The first build downloads a few hundred megabytes, and then the training takes about 4 minutes.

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
