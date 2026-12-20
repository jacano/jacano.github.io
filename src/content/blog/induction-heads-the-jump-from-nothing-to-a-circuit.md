---
title: 'Induction heads: the jump from nothing to a circuit'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'A network of 59,648 weights learns to repeat a string, and a circuit appears inside it.'
---

The network is shown random strings, then the same string again. For 3 million tokens it gets 1% of the repeated string right, measured on batches it never trained on. That is what chance gives. Then, in 300,000 tokens, it answers every token right.

That jump is an **induction head**, from [In-context Learning and Induction Heads](https://arxiv.org/abs/2209.11895) (Olsson et al., 2022). The interesting part is not that the network learns to copy. It is that nothing was added. The same 59,648 numbers changed job, and the circuit appeared inside them.

This is the measurement, the mechanism, and a 59,648-weight implementation you can run in 3 minutes. Its companion is [grokking, the jump from memory to rule](/blog/grokking-from-memory-to-rule/), where the network already knows the answers and the jump is in generalisation. The code is at [github.com/jacano/induction-heads](https://github.com/jacano/induction-heads).

## The task

The network reads a string of tokens, and then the same string again:

```
7 42 3 91 15 68 ... | 7 42 3 91 15 68 ...
```

At each position it rates every token in the alphabet, and the highest rating is its answer.

Nothing in the first copy can be guessed. The tokens come out of a hat, and the next one is as likely to be any of them. The second copy is the same string, so it can be guessed exactly, but only by a network that has worked out how to look back.

## The data

The alphabet holds 96 _tokens_. A token is one symbol of the input, and a string holds between 8 and 32 of them. Nothing is stored: every example is built while the run is going. Any token can follow any other, which is what makes the first copy a dead end.

Training is the loop that shows the network examples and corrects it after each one. It reads 128 strings at a time, and that group is one _batch_. Every string in a batch has the same length, drawn once for the batch, and the next batch draws another. That matters. With a fixed length the network could learn to look a fixed distance back, and the trick would break the moment the repeat got longer or shorter.

The measurement uses its own 24 batches, drawn once and never trained on.

## The measure

**Loss** says how wrong one answer was. It is 0 when the network is sure and right, 4.56 when it is guessing among 96 tokens, and more than 4.56 when it is sure and wrong. The loss in the tables is the mean over the second copy.

**Score** is the loss on the second copy minus the loss on the first. Zero means the repeat was worth nothing, and a more negative score is better. **Accuracy** is the share answered exactly right, on the second copy.

## The network

A token becomes a _vector_: a list of 64 numbers. A table does that: one row for each token, and the row is the vector. A second table gives each position its own vector, which is how the network knows where in the string it is.

![An animated diagram, read left to right. 3 tokens enter as boxes. An arrow leads to a box of vectors, 64 numbers per position. An arrow leads to 3 blocks in a row, each labelled block 0, block 1, block 2 with 2 head dots. An arrow leads to a column of 96 scores, one of them highlighted. Dashed connectors flow between the boxes and the 3 blocks light in sequence.](/blog/induction-architecture.svg)

*Figure 1. The chain, in motion: tokens, vectors, 3 blocks, and the scores.*

Then 3 _blocks_, and nothing else. A block is one _attention_ step, with 2 small helpers. The first rescales the vector, so the numbers stay in range. The second adds the result back to the input. There is no feed-forward layer, the dense layer that usually follows attention.

The attention step is the interesting part: it is how a token looks at the others. Each token builds a _query_ from its vector, and every token it is allowed to see offers a _key_. The match between a query and a key becomes a number, and a better match gives a higher number. A softmax turns those numbers into shares that add to one: the best match takes the largest share. Each token then takes a weighted mix of the _values_, the vectors of the tokens it matched. One projection turns that mix back into 64 numbers.

Everything the network learns is in its _weights_.

| blocks | weights |
| ---: | ---: |
| 1 | 26,752 |
| 2 | 43,200 |
| **3** | **59,648** |

A last rescale is followed by one final layer, the readout, which turns the vector at each position into one number per answer. There are 96, one per token. The readout weights are the same table as the input, read from the other side. The same table does both jobs.

## The jump

![Induction score against tokens seen, for 1, 2 and 3 blocks. 1 block falls to −1.1 and stays there. 2 blocks fall to −4.5. 3 blocks fall to −4.6 at about 3 million tokens.](/blog/induction-jump.svg)

*Figure 2. The same measurement for 3 depths. The 1-block run learns a habit and stops; the 2- and 3-block runs learn the task.*

The horizontal line is zero, which is as good as guessing. The 1-block line slides down to −1.1 and never crosses. The 2-block line reaches −4.5. The 3-block line falls at about 3 million tokens, and that is where the answers start coming out right.

| blocks | loss on the second copy | accuracy |
| ---: | ---: | ---: |
| 1 | 3.76 | 14.0% |
| 2 | 0.29 | 92.7% |
| **3** | **0.01** | **100.0%** |

Those 3 rows are single runs, measured on the same 24 batches. The score is a difference of losses. At −4.6 the network gives the right token about 100 times more chance on the second copy than on the first.

| blocks | accuracy, 3 runs | loss on the second copy |
| ---: | --- | ---: |
| 1 | 14.0%, 12.6%, 9.9% | 3.76, 3.72, 3.87 |
| 2 | 92.7%, 92.8%, 92.1% | 0.29, 0.27, 0.30 |
| 3 | 100.0%, 99.6%, 99.9% | 0.01, 0.04, 0.01 |

Every depth gets 3 runs, each from a different seed. The seed is the number that fixes the random draws. All runs are measured on the same 24 batches. The 1-block run is always at the bottom of that range, and the 3-block run is always at the top. The middle row moves: 92.1% in the worst run, 92.8% in the best. The moment of the jump moves too: the 3-block runs arrive between 3.2 and 7.9 million tokens.

The 1-block run gets 14% of the second copy right: about 14 times chance, and nowhere near the task. A falling score cannot tell a habit from a circuit. The share of right answers can.

## Inside the jump

![2 panels against tokens seen. Above, the loss on the first copy stays at 4.6 while the loss on the second copy falls to almost nothing at about 3 million tokens. Below, the attention of one head on the token that followed the earlier copy rises from 0.04 to 0.9 in the same window.](/blog/induction-birth.svg)

*Figure 3. The loss and the head, in the same window.*

A block holds 2 **heads**. Each head is one way of looking: its own query, its own keys, its own share of the attention. Above, the loss on the second copy falls. Below, one head goes from 0.04 to 0.9 of its attention on the position that holds the answer.

| block | head | previous token | after the earlier copy |
| ---: | ---: | ---: | ---: |
| 0 | 0 | **0.812** | 0.000 |
| 1 | 1 | 0.368 | 0.013 |
| 2 | 0 | 0.028 | 0.507 |
| 2 | 1 | 0.000 | **0.955** |

Each row is the mean attention of one head over the queries of the second copy. Block 0 does the first step. Its head moves the token at `p - 1` into position `p`, so every position now carries, underneath its own token, the token that came before it.

Block 2 does the second. A head looks for the position whose previous token is the token it is reading now. That position is `p - L + 1`, the copy from last time, and the token sitting there is the answer. It puts 0.955 of its attention on that position, and copies the token it finds.

Both ends are the circuit, and they cannot be the same block. The block that finds the previous token would have to write it down before reading it, and one attention step happens all at once.

The 2 controls say the circuit follows tokens and not places. Shuffle the second copy and the answer is gone. Put 4 random tokens between the copies and it stays, at the same loss.

This run is 59,648 weights on random strings. Olsson et al. found the same circuit in large language models, where it copies a name from the prompt, holds a format, or continues a pattern.

## The control

The control is the same run with 1 block instead of 3. It reaches −1.1 and gets 14% of the second copy right, measured on the same 24 batches, and no amount of training moves it. The whole effect is in the blocks that follow.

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

The run takes about 3 minutes. It writes one row every 25 steps, and draws the 2 charts of this article. At the end it prints the controls:

```
what the network is shown          second copy   right
the same string twice                   0.01  100.0 %
a different string                      9.92    1.0 %
the same tokens, shuffled              10.19    2.9 %
```

Those 3 rows are measured on the same 24 batches. The first is the repeat. On the other 2 the network is worse than guessing, because it is sure there is a copy and there is none.

The column the program calls *right* is the accuracy defined above.



