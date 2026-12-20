---
title: 'Induction heads: the jump from nothing to a circuit'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'A network of 59,648 weights learns to repeat a string, and a circuit appears inside it.'
---

A small network reads a random string, and then the same string again. Inside it there are 59,648 weights, and training only changes those.

Nothing in the first copy can be guessed. The tokens come out of a hat of 96, one after another, and the next one is as likely to be any of them. The second copy is the same string, so it can be guessed exactly: the token that followed this one last time is the token that follows it now. To use that, the network has to find the earlier copy, and nobody tells it how. That is what it learns, and the learning arrives as a cliff.

That circuit is the **induction head**, described in [In-context Learning and Induction Heads](https://arxiv.org/abs/2209.11895) (Olsson et al., 2022). The paper found it in small _transformers_ and argued that it carries in-context learning: the ability to use the prompt itself as data.

Two numbers carry the story. The **loss** is a price, and the price of an answer is set by the chance the network gives it: a chance of nine in ten costs 0.1, one in a thousand costs 7. Each time the chance falls by a factor of ten, the price rises by about 2.3, so a blind guess among 96 tokens costs 4.56.

On the first copy the price never moves from 4.6. On the second it falls to 0.01, and every token comes out right.

## The task

One example is a string, then the same string again:

```
7 42 3 91 15 68 ... | 7 42 3 91 15 68 ...
```

The network reads it left to right, and at each position it rates each of the 96 tokens. The one it rates highest is its answer.

The length moves between 8 and 32 tokens from one batch to the next. A batch is the 128 strings that one training step reads. That moving length matters. With a fixed one, a head could learn to look a fixed distance back, which breaks the moment the repeat gets longer or shorter.

## The measure

Every number below comes from the same place: 24 batches of 128 strings, drawn once from a seed, never trained on. At each checkpoint the network answers the second copy of each string.

**Right** is the share of those answers that hit the exact token. **Price** is the mean loss on the second copy. **Score** is that price minus the price on the first copy, so zero means the repeat was worth nothing to the network.

## The model

Each token becomes a _vector_: a list of 64 numbers. One table does that, with a row for each of the 96 tokens. A second table gives each position its own vector, which is how the network knows where in the string it is.

Then three _blocks_, and nothing else. A block is one _attention_ step, with a rescale before it and a sum after it; there is no feed-forward layer, the dense layer that usually follows attention.

The attention step is the interesting part. Each position builds a _query_ from its vector, and every position it is allowed to see offers a _key_. The match between a query and a key becomes a number, higher for a better match, and a softmax turns the numbers of a position into shares that add to one, so the best match takes the largest share. Each position then takes a weighted mix of the _values_, the vectors of the positions it matched, and one projection turns that mix back into 64 numbers.

| blocks | weights |
| ---: | ---: |
| 1 | 26,752 |
| 2 | 43,200 |
| **3** | **59,648** |

A last rescale is followed by one final layer, the readout, which turns the vector at each position into 96 numbers, one per token. The readout weights are the same table as the input, read from the other side. One table, two jobs.

## The jump

![Induction score against tokens seen, for one, two and three blocks. One block falls to −1.1 and stays there. Two blocks fall to −4.5. Three blocks fall to −4.6 at about three million tokens.](/blog/induction-jump.svg)

*Figure 1. The same measurement for three depths. One block learns a habit and stops; two and three learn the task.*

The horizontal line is zero, which is as good as guessing. One block slides down to −1.1 and never crosses. Two blocks reach −4.5. Three fall at about three million tokens, and that is where the answers start coming out right.

| blocks | price on the second copy | right |
| ---: | ---: | ---: |
| 1 | 3.76 | 14.0% |
| 2 | 0.29 | 92.7% |
| **3** | **0.01** | **100.0%** |

Those three rows are single runs, measured on the same 24 batches. The score keeps the unit of the price, so it reads directly: 2.3 points is a factor of ten in the chance. At −4.6 the network is about a hundred times more likely to give the right token on the second copy than on the first.

## The circuit

![Two panels against tokens seen. Above, the loss on the first copy stays at 4.6 while the loss on the second copy falls to almost nothing at about three million tokens. Below, the attention of one head on the token that followed the earlier copy rises from 0.04 to 0.9 in the same window.](/blog/induction-birth.svg)

*Figure 2. The price and the head, in the same window.*

A block holds two **heads**, and each head is one way of looking: its own query, its own keys, its own share of the attention. Above, the price on the second copy falls. Below, one head goes from 0.04 to 0.9 of its attention on the position that holds the answer.

| block | head | previous token | after the earlier copy |
| ---: | ---: | ---: | ---: |
| 0 | 0 | **0.812** | 0.000 |
| 1 | 1 | 0.368 | 0.013 |
| 2 | 0 | 0.028 | 0.507 |
| 2 | 1 | 0.000 | **0.955** |

Each row is the mean attention of one head over the queries of the second copy. Block 0 does the first step: its head moves the token at `p - 1` into position `p`, so every position now carries, underneath its own token, the token that came before it.

Block 2 does the second. A head looks for the position whose previous token is the token it is reading now. That position is `p - L + 1`, the copy from last time, and the token sitting there is the answer. It puts 0.955 of its attention on that position, and copies the token it finds.

The two ends are the circuit, and they cannot be the same block. The block that finds the previous token would have to write it down before reading it, and one attention step happens all at once. This is the ablation the paper asks for: remove block 0 or block 2, and the network is back to guessing.

## What it takes

The table below is the same measurement over three runs per depth.

| blocks | right, three runs | price on the second copy |
| ---: | --- | ---: |
| 1 | 14.0%, 12.6%, 9.9% | 3.76, 3.72, 3.87 |
| 2 | 92.7%, 92.8%, 92.1% | 0.29, 0.27, 0.30 |
| 3 | 100.0%, 99.6%, 99.9% | 0.01, 0.04, 0.01 |

Three runs means three random starts, each one set by a seed; every run is measured on the same 24 batches. One block is right one time in eight: enough to look like progress, nowhere near the task. Two blocks are right nine times in ten. Three are always right.

Two controls say the network is reading, not counting. Shuffle the second copy and the answer is gone. Put four random tokens between the two copies and it stays, at the same price.

## Why it matters

Nothing in the training asked for this circuit. It asked for the next token, and the network built the circuit on its own. That is the part worth keeping: a _transformer_ is not a stack of opaque matrices, and gradient descent assembles small algorithms inside it. This is the first one that was found, measured, and then switched off to prove it was doing the work.

Olsson et al. report the same circuit in large models, where it copies a name from earlier in the prompt, holds a format, or continues a pattern. That is a claim about those models, not about this one.

## Reproduce it

```
git clone https://github.com/jacano/induction-heads
cd induction-heads
make run
```

You need the .NET SDK 11 or newer. The first build downloads libtorch, a few hundred megabytes. The run takes about three minutes, writes one row every 25 steps, prints the table of heads, and draws the three figures.

## Scope

One task, one size, three seeds. The network is 59,648 weights and the strings are random tokens, so nothing here is measured on a real language model. The claim that the circuit carries in-context learning at scale comes from the papers cited, not from these runs.

The other half of the pair is [grokking](/blog/grokking-from-memory-to-rule/). There, the network already answers every training sum and the jump is in generalisation. Here nothing is answered at the start.



