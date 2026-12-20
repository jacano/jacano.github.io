---
title: 'Induction heads: the jump from nothing to a circuit'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'A network of 43,200 weights learns to repeat a string, and a circuit appears inside it.'
---

A small neural network reads a random string, and then the same string again. Inside it there are 43,200 weights, and training only changes those.

At first the second reading costs as much as the first: 4.6 nats, the price of a guess among 96 _tokens_. Nothing in a random string can be guessed, so there is nothing to learn.

Then, inside 300,000 tokens, the second reading becomes almost free: 0.05 nats, and 99% of the tokens are right. The first reading stays at 4.7 for the whole run.

That jump is the birth of an **induction head**. The name comes from [In-context Learning and Induction Heads](https://arxiv.org/abs/2209.11895) (Olsson et al., 2022), which found these circuits in small _transformers_ and argued that they are the machine behind in-context learning. The network here is two _attention_ blocks, the kind a large language model stacks dozens of times. The experiment is four Python files, and the run takes four minutes on a laptop.

## The task

One example is a string of tokens, then the same string again:

```
7 42 3 91 15 68 ... | 7 42 3 91 15 68 ...
```

The network reads it left to right, and at each position it gives a score to each of the 96 tokens. The loss is the price of the right token.

The length changes from batch to batch, between 8 and 32 tokens. That is a choice, and it matters. A fixed length would let one head learn to look a fixed distance back. That is not induction: it would break on a longer or a shorter repeat. With the length moving, the only way to find the answer is to read the tokens.

## The model

Each token becomes a vector of 64 numbers. One table does that, with a row for each token, and a second table says where in the string the token sits.

The rest is _attention_, twice. There is no MLP.

- A _block_ rescales every vector, and then lets the positions look at each other. One position asks a question, every earlier position offers a key, and the two are compared: multiply the matching entries and add them up. A softmax turns the scores into shares that add to one, so the best match takes the biggest share. Each position then takes a weighted mix of the values, and one projection turns the mix back into 64 numbers.
- The result is added back to the vector it came from. That is one block.
- Two blocks run in order. A last rescale and one readout turn the vector into 96 scores. The readout weights are the same table as the input, read from the other side.

The whole network is 43,200 weights. One block is 26,752, and three blocks are 59,648.

## The jump

![Induction score against tokens seen, for one, two and three blocks. One block falls to −1.8 and stays there. Two blocks follow it for two million tokens, then fall from −1 to −4.6 between 2.2 and 2.5 million tokens. Three blocks fall at the same moment and reach the same level.](/blog/induction-jump.svg)

The horizontal line is zero, which is as good as guessing.

The grey line is one block. It slides down from zero to −1.8 and stops. It learns something cheap, and it never finds the rule.

The orange line is two blocks. For two million tokens it follows the grey one, down to −1. Then, between 2.2 and 2.5 million tokens, it falls to −3.5 and stays there, near −4.6. The second reading goes from 3.9 nats to 1.2 inside that window, and to 0.05 by the end of the run.

The blue line is three blocks. It falls at the same moment and reaches the same place. The third block buys nothing.

| blocks | first copy | second copy | right |
| ---: | ---: | ---: | ---: |
| 1 | 4.80 | 3.50 | 12.8% |
| **2** | 4.73 | **0.05** | **99.0%** |
| 3 | 4.62 | 0.05 | 99.5% |

The first column is the mean loss on the first reading, which does not move. The second is the mean loss on the second reading. The third is the share of tokens the network gets right, and chance is 1%.

## What the loss shows

![Two panels against tokens seen. Above, the loss on the first copy stays at 4.7 nats while the loss on the second copy falls from 3.6 to 0.3 between 2.2 and 2.6 million tokens. Below, the attention of one head on the token that followed the earlier copy rises from 0.05 to 0.82 in the same window.](/blog/induction-birth.svg)

The score is a difference between two losses, so the two losses are worth their own chart. The blue line is the first reading, flat at 4.7 nats, which is the price of a guess. The orange line is the second reading: it slides down to 3.6, and then falls to 0.3 inside a quarter of a million tokens.

The second panel is the same run and the same moment, seen inside the network. It is the share of attention that one head gives to the token after the earlier copy. It sits at 0.05, which is what a head with no idea does, and then it climbs to 0.82 in the window where the loss falls.

The two panels are one event. Above is the behaviour, below is the part that produces it.

## The circuit

I asked each head one question, at every position of the second copy: how much of your attention goes to the token that followed the earlier copy of the token I am reading? That position holds the answer.

| block | head | previous token | after the earlier copy |
| ---: | ---: | ---: | ---: |
| 0 | 0 | **0.260** | 0.002 |
| 0 | 1 | **0.284** | 0.000 |
| 1 | 0 | 0.001 | **0.401** |
| 1 | 1 | 0.000 | **0.886** |

Two heads in the first block look at the token before. Two heads in the second block look at the token after the earlier copy. That is the whole circuit, and it is two steps.

The first block sends the previous token forward. At a position `p`, its heads move the token at `p - 1` into the vector. That is all they do. On its own it is worth nothing here, because a bigram cannot predict a random string.

The second block reads it. A head looks for the position whose previous token is the token it is reading now. That position is `p - L + 1`, and the token sitting there is the answer.

That is why two blocks are needed and one is not. The second block reads something the first block wrote, and with one block there is nowhere to write it.

Here is one position, from the end of the run above:

```
L = 24. query position 34: token 10, next token 75
the earlier copy of token 10 sits at 10, and the token after it is 75

L1H1: pos 11(tok 75) 0.93   pos 1(tok 56) 0.02   pos 34(tok 10) 0.02
prediction: 75 (score 9.7)
```

The head puts 93% of its attention on the one position that holds the answer, and the network answers 75.

## Removing a head

A head that looks right is not the same as a head that does the work. The test is to turn it off and see what is left. The output of a head leaves its block through 32 of the 64 rows of its projection, so writing zeros there removes that head and nothing else.

| what is removed | second copy | right |
| --- | ---: | ---: |
| nothing | 0.05 | 99.0% |
| the first search head | 1.67 | 65.7% |
| the second search head | 1.31 | 73.0% |
| the first copy head | 0.40 | 98.0% |
| the second copy head | 0.41 | 97.7% |
| **all of block 0** | 5.15 | **7.5%** |
| **all of block 1** | 6.22 | **1.1%** |

The two heads of block 0 are the search, and each one is needed: remove one, and the network drops below three quarters. The two heads of block 1 are the copy, and either one is enough: remove one, and it still gets 98% right. Remove a whole block and it is back to guessing.

The capability lives in the blocks, not in one head. "The induction head" is shorthand.

## One block is not enough

The score is not proof on its own. A one-block network reaches −1.8, which looks like a good part of the way, and it is not.

| | one block | two blocks |
| --- | ---: | ---: |
| loss on the second copy | 3.50 | 0.05 |
| **says the right token** | **12.8%** | **99.0%** |
| chance | 1.0% | 1.0% |

One block is right one time in eight. Two blocks are right almost always. The one-block network has a cheap habit, not the algorithm: its head looks at a band of positions near the earlier copy, and sometimes it lands close enough.

This is the lesson of the first article, in another place. **The aggregate metric flatters a network that has not understood the task.** Only the share of right answers separates a habit from a circuit.

## The controls

A network that has learned the repeat must not score below zero on anything else.

| what the network is shown | second copy | right |
| --- | ---: | ---: |
| the same string twice | 0.05 | 99.0% |
| a different string | 6.72 | 1.0% |
| the same tokens, shuffled | 7.89 | 5.8% |
| the same string, four tokens in between | 0.05 | 99.1% |

Shuffle the second copy and the answer is gone, so the network is not counting tokens. Put four random tokens between the two copies and the answer is still there, at exactly the same cost, so it is not counting positions either. It finds the earlier copy by what the tokens are.

## Three seeds

One run proves nothing, so I ran the same configuration three times and asked one question: does the score pass −3, and when?

![When each seed arrives. No one-block run passes −3. All three two-block runs pass it, at 2.5, 3.9 and 5.6 million tokens. All three three-block runs pass it, at 2.2, 2.3 and 2.5 million tokens.](/blog/induction-arrival.svg)

| blocks | seeds that arrive | tokens at arrival (millions) |
| ---: | ---: | --- |
| 1 | 0 of 3 | never |
| 2 | 3 of 3 | 2.5, 3.9, 5.6 |
| 3 | 3 of 3 | 2.2, 2.3, 2.5 |

Every two-block run arrives, and no one-block run does. But the moment is not on a schedule: the same configuration, with a different seed, arrives at 2.5 or at 5.6 million tokens.

## The same shape, another cause

I wrote about [grokking](/blog/grokking-from-memory-to-rule/) before this: a network memorizes 562 sums, and then, thousands of steps later, it learns to add. Both are jumps, and they look alike in a chart. They are not the same thing.

In grokking, the network already answers every training sum, and it does so with a table. The rule answers the same sums equally well. **Nothing in the data prefers the rule: weight decay does.** The jump is a change of preference between two solutions that tie.

Here, the network cannot answer at all at the start, and the table would not help if it could, because the strings are random. The circuit is not preferred over a tie: it is simply better. **The jump is a discovery, made by the loss.**

So the two articles are a pair, and the pair is the point:

- grokking is a jump in **generalisation**, from memory to rule, and it needs a hand from the outside;
- an induction head is a jump in **capability**, from nothing to a circuit, and the loss alone is enough.

In both, the number that looks like progress lies. In grokking it is the training accuracy, at 100% while the network cannot generalise. Here it is the score, at −1.8 while the network is right one time in eight.

## What I take from this

A capability is a circuit, and a circuit is a small number of parts that fit. Two heads to find the earlier copy, two heads to copy what followed, and the whole thing is 43,200 weights.

The loss curve does not show the circuit. It shows a smooth line that falls, and then the line falls faster. What happened inside is a change of kind: before, the network was guessing with a habit; after, it was doing the task.

## Reproduce it

```
git clone https://github.com/jacano/induction-heads
cd induction-heads
pip install -r requirements.txt
python train.py --blocks 2 --out results/two-blocks.csv
```

The run writes one row every 25 steps and the model at the end. `python heads.py results/two-blocks.csv` prints the table of heads, the controls and the ablations of this article.

I am not a machine learning researcher. This was a small experiment, which I could reproduce from start to end, understand and enjoy watching. The code and the logs of the runs are in [github.com/jacano/induction-heads](https://github.com/jacano/induction-heads), so anyone who wants to see the jump can run it and watch.
