---
title: 'Induction heads: the jump from nothing to a circuit'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'A network of 59,648 weights learns to repeat a string, and a circuit appears inside it.'
---

A small neural network reads a random string, and then the same string again. Inside it there are 59,648 weights, and training only changes those.

At first the second reading costs as much as the first: 4.6, the price of a guess among 96 _tokens_. Nothing in a random string can be guessed, so there is nothing to learn.

Then, inside a few hundred thousand tokens, the second reading becomes almost free: 0.01, and every token is right. The first reading stays at 4.6 for the whole run.

That jump is the birth of an **induction head**. The name comes from [In-context Learning and Induction Heads](https://arxiv.org/abs/2209.11895) (Olsson et al., 2022), which found these circuits in small _transformers_ and argued that they are the machine behind in-context learning. The network here is three _attention_ blocks, the kind a large language model stacks dozens of times. The experiment is four C# files, and the run takes four minutes on a laptop.

## The task

One example is a string of tokens, then the same string again:

```
7 42 3 91 15 68 ... | 7 42 3 91 15 68 ...
```

The network reads it left to right, and at each position it gives a score to each of the 96 tokens. The loss is the price of the right token.

The length changes from batch to batch, between 8 and 32 tokens. That is a choice, and it matters. A fixed length would let one head learn to look a fixed distance back. That is not induction: it would break on a longer or a shorter repeat. With the length moving, the only way to find the answer is to read the tokens.

## The model

Each token becomes a vector of 64 numbers. One table does that, with a row for each token, and a second table says where in the string the token sits.

The rest is _attention_, three times. There is no MLP.

- A _block_ rescales every vector, and then lets the positions look at each other. One position asks a question, every earlier position offers a key, and the two are compared: multiply the matching entries and add them up. A softmax turns the scores into shares that add to one, so the best match takes the biggest share. Each position then takes a weighted mix of the values, and one projection turns the mix back into 64 numbers.
- The result is added back to the vector it came from. That is one block.
- Three blocks run in order. A last rescale and one readout turn the vector into 96 scores. The readout weights are the same table as the input, read from the other side.

The whole network is 59,648 weights. One block is 26,752, two are 43,200, and three are 59,648.

## The jump

![Induction score against tokens seen, for one, two and three blocks. One block falls to −1.1 and stays there. Two blocks follow it and then fall to −4.5 between 3.8 and 5.1 million tokens. Three blocks fall to −4.6 at about 3 million tokens and reach 100% of the tokens right.](/blog/induction-jump.svg)

The horizontal line is zero, which is as good as guessing.

The grey line is one block. It slides down from zero to −1.1 and stops. It learns something cheap, and it never finds the rule.

The orange line is two blocks. It falls to −4.5, and the network gets about 93% of the tokens right.

The blue line is three blocks. It falls to −4.6 at about three million tokens, and the network gets every token right.

| blocks | first copy | second copy | right |
| ---: | ---: | ---: | ---: |
| 1 | 4.74 | 3.76 | 14.0% |
| 2 | 4.80 | 0.29 | 92.7% |
| **3** | 4.62 | **0.01** | **100.0%** |

The first column is the mean loss on the first reading, which does not move. The second is the mean loss on the second reading. The third is the share of tokens the network gets right, and chance is 1%.

The score is a difference of two prices, and each 2.3 of difference is a factor of ten in the chance. A score of −4.6 therefore says something concrete: the network is about a hundred times more likely to give the right token on the second reading than on the first.

## What the loss shows

![Two panels against tokens seen. Above, the loss on the first copy stays at 4.6 while the loss on the second copy falls from 4.5 to nearly nothing at about 3 million tokens. Below, the attention of one head on the token that followed the earlier copy rises from 0.04 to 0.9 in the same window.](/blog/induction-birth.svg)

The score is a difference between two losses, so the two losses are worth their own chart.

**The loss is a price**, and the price of an answer is set by the chance the network gives it: a chance of 90% costs 0.1, one in a thousand costs 7. Each time the chance falls by a factor of ten, the price rises by about 2.3. A guess among 96 tokens costs 4.56, and the first reading sits near that number for the whole run, because a random string cannot be guessed.

The second reading is the one that moves: it slides down to 3.5, and then falls to almost nothing.

The second panel is the same run and the same moment, seen inside the network. It is the share of attention that one head gives to the token after the earlier copy. It sits near zero, which is what a head with no idea does, and then it climbs to 0.95 in the window where the loss falls.

The two panels are one event. Above is the behaviour, below is the part that produces it.

## The circuit

I asked each head one question, at every position of the second copy: how much of your attention goes to the token that followed the earlier copy of the token I am reading? That position holds the answer.

| block | head | previous token | after the earlier copy |
| ---: | ---: | ---: | ---: |
| 0 | 0 | **0.812** | 0.000 |
| 1 | 1 | 0.368 | 0.013 |
| 2 | 0 | 0.028 | 0.507 |
| 2 | 1 | 0.000 | **0.955** |

The first block sends the previous token forward. Head 0 moves the token at `p - 1` into position `p`, and it does almost nothing else: eight tenths of its attention goes there.

The second block does not answer yet. It carries the previous token along, which is what head 1 does, and after that the answer is close.

The third block reads it. A head looks for the position whose previous token is the token it is reading now. That position is `p - L + 1`, and the token sitting there is the answer. Head 1 gives it 0.955 of its attention, and head 0 gives it another half.

That is why one block is not enough, and why the circuit needs two steps in two different places. The block that finds the previous token has nowhere to put it if it is the same block that must read it. **A circuit is a path between blocks.**

## Removing a head

A head that looks right is not the same as a head that does the work. The test is to turn it off and see what is left. The output of a head leaves its block through 32 of the 64 rows of its projection, so writing zeros there removes that head and nothing else.

| what is removed | second copy | right |
| --- | ---: | ---: |
| nothing | 0.01 | 100.0% |
| the search head | 1.73 | 70.0% |
| the second head of block 0 | 3.05 | 47.1% |
| head 0 of block 1 | 0.76 | 90.3% |
| head 1 of block 1 | 0.69 | 92.0% |
| the first copy head | 0.77 | 80.8% |
| the second copy head | 0.17 | 99.2% |
| **all of block 0** | 7.81 | **3.8%** |
| all of block 1 | 1.57 | 70.6% |
| **all of block 2** | 5.91 | **1.1%** |

The two ends are the circuit: remove block 0 or block 2, and the network is back to guessing. The middle block is a relay, and the network survives it at 70%.

Inside a block, one head can cover for another. The copy of the answer is in block 2, and removing its strongest head still leaves 99%, because the other one holds half of it. The search is weaker: remove the main head of block 0, and the network drops to 70%.

## What depth buys

The score is not proof on its own. A one-block network reaches −1.1, which looks like a good part of the way, and it is not.

| blocks | right, three seeds | second copy |
| ---: | --- | ---: |
| 1 | 14.0%, 12.6%, 9.9% | 3.76, 3.72, 3.87 |
| 2 | 92.7%, 92.8%, 92.1% | 0.29, 0.27, 0.30 |
| 3 | 100.0%, 99.6%, 99.9% | 0.01, 0.04, 0.01 |

One block is right one time in eight. Two blocks are right nine times in ten. Three blocks are always right. The one-block network has a cheap habit, not the algorithm: its head looks at a band of positions near the earlier copy, and sometimes it lands close enough.

This is the lesson of the first article, in another place. **The aggregate metric flatters a network that has not understood the task.** Only the share of right answers separates a habit from a circuit.

## The controls

A network that has learned the repeat must not score below zero on anything else.

| what the network is shown | second copy | right |
| --- | ---: | ---: |
| the same string twice | 0.01 | 100.0% |
| a different string | 9.92 | 1.0% |
| the same tokens, shuffled | 10.19 | 2.9% |
| the same string, four tokens in between | 0.01 | 100.0% |

Shuffle the second copy and the answer is gone, so the network is not counting tokens. Put four random tokens between the two copies and the answer is still there, at exactly the same cost, so it is not counting positions either. It finds the earlier copy by what the tokens are.

## Three seeds

One run proves nothing, so I ran the same configuration three times and asked one question: does the score pass −3, and when?

![When each seed arrives. No one-block run passes −3. All three two-block runs pass it, at 3.8, 4.1 and 5.1 million tokens. All three three-block runs pass it, at 3.2, 3.4 and 7.9 million tokens.](/blog/induction-arrival.svg)

| blocks | seeds that arrive | tokens at arrival (millions) |
| ---: | ---: | --- |
| 1 | 0 of 3 | never |
| 2 | 3 of 3 | 3.8, 4.1, 5.1 |
| 3 | 3 of 3 | 3.2, 3.4, 7.9 |

Every deeper run arrives, and no one-block run does. But the moment is not on a schedule: the same configuration, with a different seed, arrives at 3.2 or at 7.9 million tokens.

## The same shape, another cause

I wrote about [grokking](/blog/grokking-from-memory-to-rule/) before this: a network memorizes 562 sums, and then, thousands of steps later, it learns to add. Both are jumps, and they look alike in a chart. They are not the same thing.

In grokking, the network already answers every training sum, and it does so with a table. The rule answers the same sums equally well. **Nothing in the data prefers the rule: weight decay does.** The jump is a change of preference between two solutions that tie.

Here, the network cannot answer at all at the start, and the table would not help if it could, because the strings are random. The circuit is not preferred over a tie: it is simply better. **The jump is a discovery, made by the loss.**

So the two articles are a pair, and the pair is the point:

- grokking is a jump in **generalisation**, from memory to rule, and it needs a hand from the outside;
- an induction head is a jump in **capability**, from nothing to a circuit, and the loss alone is enough.

In both, the number that looks like progress lies. In grokking it is the training accuracy, at 100% while the network cannot generalise. Here it is the score, at −1.1 while the network is right one time in eight.

## What I take from this

A capability is a circuit, and a circuit is a small number of parts that fit: a head that remembers the previous token, another that looks it up, and a path between them. The whole thing is 59,648 weights.

The loss curve does not show the circuit. It shows a smooth line that falls, and then the line falls faster. What happened inside is a change of kind: before, the network was guessing with a habit; after, it was doing the task.

## Reproduce it

```
git clone https://github.com/jacano/induction-heads
cd induction-heads
make run
```

You need the .NET SDK 11 or newer. The first build downloads libtorch, a few hundred megabytes. The run writes one row every 25 steps, prints the table of heads and the ablations, and draws the three figures of this article.

I am not a machine learning researcher. This was a small experiment, which I could reproduce from start to end, understand and enjoy watching. The code and the logs of the runs are in [github.com/jacano/induction-heads](https://github.com/jacano/induction-heads), so anyone who wants to see the jump can run it and watch.


