---
title: 'Induction heads: the jump from nothing to a circuit'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'A network of 59,648 weights learns to repeat a string, and a circuit appears inside it.'
---

The network is shown random strings, then the same string again. For the first 2.5 million tokens the loss on the second copy stays above 4, close to 4.56, the loss of a guess among 96 tokens. In the next 2 million tokens it falls to 0.4. By the end, the network answers every token right.

That jump is the work of an **induction head**, described in [In-context Learning and Induction Heads](https://arxiv.org/abs/2209.11895) (Olsson et al., 2022). An induction head is a part of the network. It looks for an earlier copy of the token it is reading, and copies what came next. The interesting part is not that the network learns to copy. It is that nothing was added. The same 59,648 numbers changed job, and the circuit appeared inside them.

This is the measurement, the mechanism, and a 59,648-weight implementation you can run in about 4 minutes. Its companion is [grokking, the jump from memory to rule](/blog/grokking-from-memory-to-rule/), where the network already knows the answers and the jump is in how well it does on new sums. The code is at [github.com/jacano/induction-heads](https://github.com/jacano/induction-heads).

You do not need to know machine learning to read this. If you can read a for loop and know what a list is, you can follow it. Terms are explained in plain words, and there is a short list of words at the end.

**The short version.** A function with 59,648 numbers learns to repeat a random string. At first it guesses. Then, after about 3 million tokens, the loss falls and it learns the task. Inside the same numbers, two small parts now do one job: one copies the token before each position; the other finds where the current token appeared before, and copies what came after it. That is an induction head.

## The task

The network reads a string of tokens, and then the same string again:

```
7 42 3 91 15 68 ... | 7 42 3 91 15 68 ...
```

At each position it rates every token it knows, and the highest rating is its answer.

Nothing in the first copy can be guessed. The tokens come out of a hat, and the next one is as likely to be any of them. The second copy is the same string, so it can be guessed exactly, but only by a network that has worked out how to look back.

## The data

The alphabet holds 96 _tokens_. A token is one symbol of the input, and a string carries between 8 and 32 of them. Nothing is stored: every example is built while the run is going. Any token can follow any other, which is what makes the first copy a dead end.

Training is the loop that shows the network examples and corrects it after each one. It reads 128 strings at a time, and that group is one _batch_. Every string in a batch has the same length, picked once for the batch, and the next batch picks another. That matters. With a fixed length the network could learn to look a fixed distance back. Then the trick would break as soon as the repeat got longer or shorter.

The curves use 24 batches of 128 strings, drawn once and never trained on. The final tables use one fresh batch of 128 strings of 24 tokens.

## The measure

**Loss** says how wrong one answer was. It is 0 when the network is sure and right, 4.56 when it is guessing among 96 tokens, and more than 4.56 when it is sure and wrong. The loss in the tables is the mean over the second copy.

**Score** is the loss on the second copy minus the loss on the first. Zero means the network does no better on the second copy than on the first. A more negative score is better. The loss on the first copy is not fixed. It rises from 4.56 to about 4.7, so part of the fall in the score comes from a worse first copy. **Accuracy** is the fraction of second-copy answers that are exactly right.

## The network

If you write code: the network is a function. It takes a list of token numbers and returns 96 scores at each position. Its only state is its weights: 59,648 numbers.

A token becomes a _vector_: a list of 64 numbers. A table maps each token to its vector, one row each. A second table gives each position its own vector, which is how the network knows where in the string it is.

![An animated diagram, read left to right. 3 tokens enter as boxes. An arrow leads to a box of vectors, 64 numbers per position. An arrow leads to 3 blocks in a row, each labelled block 0, block 1, block 2 with 2 head dots. An arrow leads to a column of 96 scores, one of them highlighted. Dashed connectors flow between the boxes and the 3 blocks light in sequence.](/blog/induction-architecture.svg)

*Figure 1. The chain, in motion: tokens, vectors, 3 blocks, and the scores.*

Then 3 _blocks_, and nothing else. A block is one _attention_ step, with 2 small helpers. The first rescales the vector, so the numbers stay in range. The second adds the result back to the input. There is no feed-forward layer: no extra small network after the attention step.

The attention step is the interesting part: it is how a token looks at the others. Each token builds a _query_ from its vector, and every token it is allowed to see offers a _key_. The match between a query and a key becomes a number, and a better match gives a higher number. A softmax turns those numbers into fractions that add to one. The best match gets the largest fraction. A fraction of 0.25 is 25%. Each token then takes a weighted average of the _values_, the vectors of the tokens it matched. One projection turns that average back into 64 numbers. A token may look only at itself and at the tokens before it; that is the mask. Without it, a token in the second copy could look one step ahead, at its own answer.

Everything the network learns is in its _weights_. The model is in `src/Network.cs`.

| blocks | weights |
| ---: | ---: |
| 1 | 26,752 |
| 2 | 43,200 |
| **3** | **59,648** |

A last rescale is followed by one final layer, the readout, which turns the vector at each position into one number per answer. There are 96, one per token. The readout uses the same table as the input, with its rows and columns swapped. The same table does both jobs.

## The jump

![Induction score against tokens seen, for 1, 2 and 3 blocks. 1 block falls to −1.1 and stays there. 2 blocks fall to −4.5. 3 blocks fall to −4.6 by about 4 million tokens.](/blog/induction-jump.svg)

*Figure 2. The same measurement for 3 depths. The 1-block run learns a habit and stops; the 2- and 3-block runs learn the task.*

The horizontal line is zero, which is as good as guessing. The 1-block line slides down to −1.1 and stays there. The 2-block line reaches −4.5. The 3-block line falls to −4.6 by about 4 million tokens, and that is where the answers start coming out right.

| blocks | loss on the second copy | accuracy |
| ---: | ---: | ---: |
| 1 | 3.76 | 14.0% |
| 2 | 0.29 | 92.7% |
| **3** | **0.01** | **100.0%** |

Those 3 rows are single runs, measured the same way. At a score of −4.6, the network is about 100 times more likely to give the right token on the second copy than on the first. Two blocks already learn the task: they reach 92.7% and a loss of 0.29. The third block closes the gap to 100%. The rest of this section uses the 3-block run.

| blocks | accuracy, 3 runs | loss on the second copy |
| ---: | --- | ---: |
| 1 | 14.0%, 12.6%, 9.9% | 3.76, 3.72, 3.87 |
| 2 | 92.7%, 92.8%, 92.1% | 0.29, 0.27, 0.30 |
| 3 | 100.0%, 99.6%, 99.9% | 0.01, 0.04, 0.01 |

Each depth gets 3 runs, measured the same way. A seed is the number that sets the random draws, and each run uses a different one. The 1-block run is always at the bottom of that range, and the 3-block run is always at the top. The middle row moves between 92.1% and 92.8%. The moment of the jump moves too: the first checkpoint with a score below −3 occurs between 3.2 and 7.9 million tokens.

Chance is 1 in 96, so a guess would get about 1%. The 1-block run gets 14% of the second copy right, about 14 times that, and is nowhere near the task. A falling score cannot tell a habit from a circuit. Accuracy can tell them apart.

## Inside the jump

![2 panels against tokens seen. Above, the loss on the first copy stays at 4.6 while the loss on the second copy falls from 4.6 to 0.4 by about 4.5 million tokens. Below, the fraction of one head's attention on the token that followed the earlier copy rises from 0.04 to 0.9.](/blog/induction-birth.svg)

*Figure 3. The loss and the head, in the same run.*

A block holds 2 **heads**. Each head is one way of looking: its own query, its own keys, its own fraction of the attention. Above, the loss on the second copy falls. Below, the fraction of one head's attention on the position that holds the answer rises from 0.04 to 0.9.

| block | head | previous token | after the earlier copy |
| ---: | ---: | ---: | ---: |
| 0 | 0 | **0.812** | 0.000 |
| 1 | 1 | 0.368 | 0.013 |
| 2 | 0 | 0.028 | 0.507 |
| 2 | 1 | 0.000 | **0.955** |

Each row is the mean attention of one head over the positions of the second copy. Block 0 does the first step. Its head copies the token at `p - 1` into position `p`. So each position now also carries the token that came before it.

Block 2 does the second. A head looks for the position whose previous token is the token it is reading now. That position is `p - L + 1`, the copy from last time, and the token sitting there is the answer. It puts 0.955 of its attention on that position, and copies the token it finds.

For example, take a string that starts `A B C ... A B C`. When the head reads the second `B`, it looks for the earlier position that has `B` just before it. That is the `C` after the first `B`. It copies that `C`.

These two parts form the circuit, and they cannot be the same block. The block that finds the previous token would have to write it down before reading it. One attention step happens all at once.

The attention fractions show where a head looks. They do not show what the network needs. In the table, L0H0 means block 0, head 0. The program turns one head or block off and measures again:

| turned off | accuracy | loss |
| --- | ---: | ---: |
| L0H0 | 70.0% | 1.73 |
| L0H1 | 47.1% | 3.05 |
| L1H0 | 90.3% | 0.76 |
| L1H1 | 92.0% | 0.69 |
| L2H0 | 80.8% | 0.77 |
| L2H1 | 99.2% | 0.17 |
| block 0 | 3.8% | 7.81 |
| block 1 | 70.6% | 1.57 |
| block 2 | 1.1% | 5.91 |

The full model answers 100.0% at a loss of 0.01. Blocks 0 and 2 are necessary. The head with 0.955 is not necessary: with it off, the network still answers 99.2% right. The other head in block 2, with 0.507 on the answer position, does part of its work. The circuit is redundant.

The 2 controls show that the circuit follows tokens, not places. Shuffle the second copy and the answer is gone. Put 4 random tokens between the copies and it stays, at the same loss.

This run has 59,648 weights and uses random strings. Olsson et al. found the same circuit in large language models, and argue it is the source of most of their in-context learning. The paper calls this a hypothesis. For small models with no MLP it reports strong causal evidence: turning the heads off hurts. For larger models with an _MLP_ the evidence is correlational: the heads and the learning appear together.

This is a toy: tokens chosen at random with equal chance, a 96-token alphabet, strings of 8 to 32 tokens, and attention only. It shows the mechanism. It cannot show that the claim holds for a language model.

## The control

The control is the same run with 1 block instead of 3. It reaches −1.1 and gets 14% of the second copy right, measured the same way. More training does not move it in these runs. The whole effect is in the blocks that follow.

```
make control
```

## Run it

You need the .NET SDK 11 or newer. The first build downloads libtorch, a few hundred megabytes.

```
git clone https://github.com/jacano/induction-heads
cd induction-heads
make run
```

The run takes about 4 minutes. It prints its progress and draws the two figures. `make control` runs the one-block control.

## Try it

You do not need to know the maths to try the code. Change one thing, run it again, and compare the figures. The settings are at the top of `src/Program.cs`.

- Change the number of blocks: `make run ARGS="--blocks 1"` or `--blocks 2`.
- Change the seed: `make run ARGS="--seed 1"`.
- Change the alphabet size or the string length (`Vocab`, `LMin`, `LMax`).
- Remove the position table and see whether the network still learns.

## Words used here

- A _token_ is one input symbol. Here it is a number from 0 to 95.
- A _vector_ is a list of numbers.
- A _weight_ is a number the network learns. Training changes the weights.
- The _loss_ is a number that says how wrong an answer is.
- _Accuracy_ is the fraction of answers that are right.
- A _training step_ reads one _batch_ of examples and changes the weights once.
- A _batch_ is a group of examples read together.
- A _block_ is one step of the network: one _attention_ step and its 2 helpers.
- _Attention_ is how a token mixes in information from other tokens. A _head_ is one way of looking at them.
- A _circuit_ is a small group of parts that does one job.
- A _query_, a _key_ and a _value_ are the 3 vectors in an attention step. A query is a search; a key is a label; a value is the information that gets passed on.
- A _softmax_ turns a list of numbers into fractions that add to one.
- A _linear layer_ multiplies a vector by a table of learned numbers. The article also calls one a _projection_.
- The _readout_ is the last layer. It turns each vector into a score for each possible answer.
- A _mask_ stops a token from looking at positions it is not allowed to see.
- The _MLP_ is a small two-layer network inside a block.
- _Generalisation_ is how well the network does on examples it has not seen. _In-context learning_ is learning from the examples in the input, without changing the weights.
- A _checkpoint_ is a point where the program measures the network.
- A _seed_ is the number that sets the random choices.

## Further reading

- [A Mathematical Framework for Transformer Circuits](https://transformer-circuits.pub/2021/framework/index.html) (Elhage et al., 2021) gives the notation for the two-head circuit.
- [In-context Learning and Induction Heads](https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html) (Olsson et al., 2022), the same paper with its figures.
- [Birth of a Transformer: A Memory Viewpoint](https://arxiv.org/abs/2306.00802) (Bietti et al., 2023) follows the induction head as it forms.
- [Induction Heads as an Essential Mechanism for Pattern Matching in In-context Learning](https://arxiv.org/abs/2407.07011) (Crosbie & Shutova, 2024) turns them off in larger models to see what happens.
