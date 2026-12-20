---
title: 'Induction heads: the jump from nothing to a circuit'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'A network of 59,648 weights learns to repeat a string, and a circuit appears inside it.'
---

For three million tokens the network is guessing. Then, in about three hundred thousand, it answers every token right. The weights did not change shape; they changed job.

That jump is a small example of a capability appearing from nothing. The circuit behind it is the one that makes a prompt work: the network reads what you wrote, and copies what came after it last time.

Here is the measurement, the circuit, and a 59,648-weight implementation you can run in three minutes. The observation comes from [In-context Learning and Induction Heads](https://arxiv.org/abs/2209.11895) (Olsson et al., 2022). Its companion is [grokking, the jump from memory to rule](/blog/grokking-from-memory-to-rule/), where the jump is in generalisation instead of capability. The code is at [github.com/jacano/induction-heads](https://github.com/jacano/induction-heads).

## The task

The network reads a string of tokens, and then the same string again:

```
7 42 3 91 15 68 ... | 7 42 3 91 15 68 ...
```

At each position it rates every token in the alphabet, and the highest rating is its answer.

Nothing in the first copy can be guessed. The tokens come out of a hat, and the next one is as likely to be any of them. The second copy is the same string, so it can be guessed exactly, but only by a network that has worked out how to look back.

## The data

The alphabet holds 96 tokens, and a string holds between 8 and 32 of them. Nothing is stored: every example is built while the run is going. Any token can follow any other, which is what makes the first copy a dead end.

Training reads 128 strings at a time, and that group is one _batch_. Every string in a batch has the same length, drawn once for the batch, and the next batch draws another. That matters. With a fixed length the network could learn to look a fixed distance back, and the trick would break the moment the repeat got longer or shorter.

The measurement uses its own 24 batches, drawn once from a seed and never trained on.

## The measure

**Loss** is the price of one answer, set by the chance the network gave to the right token. A chance of nine in ten costs 0.1; one in a thousand costs 7. Each time the chance falls by a factor of ten, the price rises by about 2.3. The loss in the tables is the mean over the second copy.

**Score** is the loss on the second copy minus the loss on the first. Zero means the repeat was worth nothing. **Accuracy** is the share of the second copy answered with the exact token.

A blind guess among 96 tokens costs 4.56. That is where every run starts.

## The network

Each token becomes a _vector_: a list of 64 numbers. One table does that, with a row for each of the 96 tokens. A second table gives each position its own vector, which is how the network knows where in the string it is.

![An animated diagram, read left to right. Three tokens enter as boxes. An arrow leads to a box of vectors, 64 numbers per position. An arrow leads to three blocks in a row, each labelled block 0, block 1, block 2 with two head dots. An arrow leads to a column of 96 scores, one of them highlighted. Dashed connectors flow between the boxes and the three blocks light in sequence.](/blog/induction-architecture.svg)

*Figure 1. The chain, in motion: tokens, vectors, three blocks, and the scores.*

Then three _blocks_, and nothing else. A block is one _attention_ step, with a rescale before it and a sum after it. There is no feed-forward layer, the dense layer that usually follows attention.

The attention step is the interesting part. Each position builds a _query_ from its vector, and every position it is allowed to see offers a _key_. The match between a query and a key becomes a number, higher for a better match. A softmax turns those numbers into shares that add to one, so the best match takes the largest share. Each position then takes a weighted mix of the _values_, the vectors of the positions it matched. One projection turns that mix back into 64 numbers.

| blocks | weights |
| ---: | ---: |
| 1 | 26,752 |
| 2 | 43,200 |
| **3** | **59,648** |

A last rescale is followed by one final layer, the readout, which turns the vector at each position into 96 numbers, one per token. The readout weights are the same table as the input, read from the other side. One table, two jobs.

## The jump

![Induction score against tokens seen, for one, two and three blocks. One block falls to −1.1 and stays there. Two blocks fall to −4.5. Three blocks fall to −4.6 at about three million tokens.](/blog/induction-jump.svg)

*Figure 2. The same measurement for three depths. One block learns a habit and stops; two and three learn the task.*

The horizontal line is zero, which is as good as guessing. One block slides down to −1.1 and never crosses. Two blocks reach −4.5. Three fall at about three million tokens, and that is where the answers start coming out right.

| blocks | loss on the second copy | accuracy |
| ---: | ---: | ---: |
| 1 | 3.76 | 14.0% |
| 2 | 0.29 | 92.7% |
| **3** | **0.01** | **100.0%** |

Those three rows are single runs, measured on the same 24 batches. The score is a difference of losses, so 2.3 points is a factor of ten in the chance. At −4.6 the network is about a hundred times more likely to give the right token on the second copy than on the first.

| blocks | accuracy, three seeds | loss on the second copy |
| ---: | --- | ---: |
| 1 | 14.0%, 12.6%, 9.9% | 3.76, 3.72, 3.87 |
| 2 | 92.7%, 92.8%, 92.1% | 0.29, 0.27, 0.30 |
| 3 | 100.0%, 99.6%, 99.9% | 0.01, 0.04, 0.01 |

Three runs per depth, each from a different seed (the number that fixes the random draws), measured on the same 24 batches. One block is always at the bottom of that range, and three is always at the top. The middle row moves: 92.1% in the worst run, 92.8% in the best. The moment of the jump moves too: the three-block runs arrive between 3.2 and 7.9 million tokens.

One block gets 14% of the second copy right: about fourteen times chance, and nowhere near the task. A falling score cannot tell a habit from a circuit. The share of right answers can.

## The mechanism

![Two panels against tokens seen. Above, the loss on the first copy stays at 4.6 while the loss on the second copy falls to almost nothing at about three million tokens. Below, the attention of one head on the token that followed the earlier copy rises from 0.04 to 0.9 in the same window.](/blog/induction-birth.svg)

*Figure 3. The loss and the head, in the same window.*

A block holds two **heads**. Each head is one way of looking: its own query, its own keys, its own share of the attention. Above, the loss on the second copy falls. Below, one head goes from 0.04 to 0.9 of its attention on the position that holds the answer.

| block | head | previous token | after the earlier copy |
| ---: | ---: | ---: | ---: |
| 0 | 0 | **0.812** | 0.000 |
| 1 | 1 | 0.368 | 0.013 |
| 2 | 0 | 0.028 | 0.507 |
| 2 | 1 | 0.000 | **0.955** |

Each row is the mean attention of one head over the queries of the second copy. Block 0 does the first step. Its head moves the token at `p - 1` into position `p`, so every position now carries, underneath its own token, the token that came before it.

Block 2 does the second. A head looks for the position whose previous token is the token it is reading now. That position is `p - L + 1`, the copy from last time, and the token sitting there is the answer. It puts 0.955 of its attention on that position, and copies the token it finds.

The two ends are the circuit, and they cannot be the same block. The block that finds the previous token would have to write it down before reading it, and one attention step happens all at once.

Two controls say the circuit follows tokens and not places. Shuffle the second copy and the answer is gone. Put four random tokens between the copies and it stays, at the same loss.

This run is 59,648 weights on random strings. Olsson et al. found the same circuit in large language models, where it copies a name from the prompt, holds a format, or continues a pattern.

## The control

The control is the same run with one block instead of three. It reaches −1.1 and gets 14% of the second copy right, measured on the same 24 batches, and no amount of training moves it. The whole effect is in the blocks that follow.

```
make run ARGS="--blocks 1"
```

## Run it

You need the .NET SDK 11 or newer. The first build downloads libtorch, a few hundred megabytes.

```
git clone https://github.com/jacano/induction-heads
cd induction-heads
make run
```

The run takes about three minutes. It writes one row every 25 steps and draws the three figures. At the end it prints the controls and the table of heads:

```
what the network is shown          second copy   right
the same string twice                   0.01  100.0 %
a different string                      9.92    1.0 %
the same tokens, shuffled              10.19    2.9 %
```

Those three rows are measured on the same 24 batches. The first is the repeat. On the other two the network is worse than guessing, because it is sure there is a copy and there is none.

The column the program calls *right* is the accuracy defined above.


