---
title: 'Induction heads: the jump from nothing to a circuit'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'A network of 59,648 weights learns to repeat a string, and a circuit appears inside it.'
---

A small network reads a random string, and then the same string again. It has 59,648 weights.

The first reading costs 4.6, the price of a guess among 96 _tokens_. The second starts at the same price and ends at 0.01, with every token right. That fall is an **induction head**: a circuit that finds the earlier copy of the token it is reading, and copies what came after it. It is the smallest machine behind in-context learning.

## The task

One example is a string of tokens, then the same string again:

```
7 42 3 91 15 68 ... | 7 42 3 91 15 68 ...
```

The network reads it left to right and gives a score to each of the 96 tokens at each position. The loss is the price of the right token: a chance of 90% costs 0.1, one in a thousand costs 7. Each time the chance falls by a factor of ten, the price rises by about 2.3.

The length moves between 8 and 32 tokens from batch to batch, so no head can learn to look a fixed distance back. The only way to the answer is to read the tokens.

## The model

Each token becomes a vector of 64 numbers, and a second table adds where in the string it sits. Then three blocks of _attention_, and nothing else: no MLP.

A block rescales the vectors and lets the positions look at each other. One position asks a question, every earlier position offers a key, and the matching entries multiplied and added give a score. A softmax turns the scores into shares, each position takes a weighted mix of the values, and one projection turns the mix back into 64 numbers. The result is added to the vector it came from.

| blocks | weights |
| ---: | ---: |
| 1 | 26,752 |
| 2 | 43,200 |
| **3** | **59,648** |

A last rescale is followed by one readout. The readout weights are the same table as the input, read from the other side.

## The jump

![Induction score against tokens seen, for one, two and three blocks. One block falls to −1.1 and stays there. Two blocks fall to −4.5. Three blocks fall to −4.6 at about three million tokens.](/blog/induction-jump.svg)

The horizontal line is zero, which is as good as guessing. One block falls to −1.1 and stops. Two fall to −4.5. Three fall to −4.6 at about three million tokens.

| blocks | second copy | right |
| ---: | ---: | ---: |
| 1 | 3.76 | 14.0% |
| 2 | 0.29 | 92.7% |
| **3** | **0.01** | **100.0%** |

The score is a difference of two prices, and each 2.3 of difference is a factor of ten in the chance. A score of −4.6 means the network is about a hundred times more likely to give the right token on the second reading than on the first.

## The circuit

![Two panels against tokens seen. Above, the loss on the first copy stays at 4.6 while the loss on the second copy falls to almost nothing at about three million tokens. Below, the attention of one head on the token that followed the earlier copy rises from 0.04 to 0.9 in the same window.](/blog/induction-birth.svg)

The loss and the circuit move in the same window. The second reading falls, and one head goes from 0.04 to 0.9 of its attention on the position that holds the answer.

| block | head | previous token | after the earlier copy |
| ---: | ---: | ---: | ---: |
| 0 | 0 | **0.812** | 0.000 |
| 1 | 1 | 0.368 | 0.013 |
| 2 | 0 | 0.028 | 0.507 |
| 2 | 1 | 0.000 | **0.955** |

Block 0 sends the previous token forward: head 0 moves the token at `p - 1` into position `p`. Block 2 reads it: a head looks for the position whose previous token is the token it is reading now, which is `p - L + 1`, and copies what sits there.

The two ends are the circuit. Remove block 0 or block 2 and the network is back to guessing. One block cannot hold both ends, because the block that finds the previous token has nowhere to keep it if it is also the block that must read it.

## What it takes

| blocks | right, three seeds | second copy |
| ---: | --- | ---: |
| 1 | 14.0%, 12.6%, 9.9% | 3.76, 3.72, 3.87 |
| 2 | 92.7%, 92.8%, 92.1% | 0.29, 0.27, 0.30 |
| 3 | 100.0%, 99.6%, 99.9% | 0.01, 0.04, 0.01 |

One block is right one time in eight. Two are right nine times in ten. Three are always right.

Shuffle the second copy and the answer is gone. Put four random tokens between the two copies and it stays, at the same cost. The network finds the earlier copy by what the tokens are, not by where they sit.

## Reproduce it

```
git clone https://github.com/jacano/induction-heads
cd induction-heads
make run
```

You need the .NET SDK 11 or newer. The first build downloads libtorch, a few hundred megabytes. The run takes about three minutes, writes one row every 25 steps, prints the table of heads and draws the three figures.

The other article of the pair is [grokking](/blog/grokking-from-memory-to-rule/). There the jump is in generalisation; here it is in what the network can do at all.
