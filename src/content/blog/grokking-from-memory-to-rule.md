---
title: 'Grokking: the jump from memory to rule'
date: '2026-10-05'
tag: 'Machine Learning'
excerpt: 'A small neural network memorizes 562 sums, and then learns to add.'
---

The network is shown 562 sums. For 4,000 steps it gets about 20% of the 2,247 unseen sums right, measured at every checkpoint. Chance is 1 in 53, so a guess would get about 2%. The network does about 10 times as well, and is still nowhere near the task. Then, in 8,000 steps, it answers all 2,247 right.

That jump is **grokking**, described in [Grokking: Generalization Beyond Overfitting on Small Algorithmic Datasets](https://arxiv.org/abs/2201.02177) (Power et al., 2022). Grokking is a late jump: the network has already memorized the training data, and later it learns a rule that works on new data. The interesting part is not that the network gets better. It is that the network was already at 96% of the sums it had seen, measured at step 1,000. What changed was which of 2 solutions it was using.

This is the measurement, the mechanism, and a 6,888-weight implementation you can run in 15 seconds. Its companion is [induction heads](/blog/induction-heads-the-jump-from-nothing-to-a-circuit/), where a network learns a task it could not do at all. The code is at [github.com/jacano/grokking-torchsharp](https://github.com/jacano/grokking-torchsharp).

You do not need to know machine learning to read this. If you can read a for loop and know what a list is, you can follow it. Terms are explained in plain words, and there is a short list of words at the end.

**The short version.** A function with 6,888 numbers learns to add modulo 53. It first memorizes the 562 sums it is shown, and fails on the 2,247 it has not seen. Then, with weight decay, the cheap memory gives way to a rule, and it answers every sum right. That is grokking.

## The task

Add the 2 numbers, then divide by 53 and keep the remainder. The answer is always a number from 0 to 52:

```
12 + 35 = 47          below 53, so it stays
40 + 30 = 70          70 - 53 = 17
50 + 50 = 100         100 - 53 = 47
```

## The data

Every pair from 0 to 52 gives one sum, so there are 53 × 53 = 2,809. Nothing is stored: the program builds all of them when it starts. A pair is one index from 0 to 2,808: divide by 53 for the first number, and keep the remainder for the second.

The run trains on 562 of them, picked with a shuffle, and measures the other 2,247, which the network never sees. That is the only proof that it learned addition: a network can always repeat a sum it has seen.

Training is the loop that shows the network examples and corrects it after each one. It reads 128 of the 562 at a time, and that group is one _batch_, drawn again at random. The batch size matters: with 32 or 64 the step is too noisy to find the rule.

## The measure

Every accuracy and loss below is measured on all 562 training sums and all 2,247 unseen ones.

**Loss** says how wrong one answer was. It is 0 when the network is sure and right, 3.97 when it is guessing among 53, and more than 3.97 when it is sure and wrong. **Accuracy** is the fraction of answers that are exactly right.

## The network

If you write code: the network is a function. It takes 2 token numbers and returns 53 scores. Its only state is its weights: 6,888 numbers.

Each number is a _token_. A token is one symbol of the input. A token becomes a _vector_: a list of 28 numbers. A table maps each token to its vector, one row each.

![An animated diagram, read left to right. 3 tokens enter as boxes, 12, a plus sign, and 35. An arrow leads to a box of vectors, 28 numbers per position. An arrow leads to 1 block labelled attention, with 1 head dot on the line that joins them, and an MLP below it. An arrow leads to a column of 53 scores, one of them highlighted. Dashed connectors flow between the boxes and the block pulses.](/blog/grokking-architecture.svg)

*Figure 1. The chain, in motion: tokens, vectors, 1 block, and the scores.*

Then 1 _block_. A block is one _attention_ step, with 2 small helpers. The first rescales the vector, so the numbers stay in range. The second adds the result back to the input. Then comes the _MLP_.

The attention step is the interesting part: it is how a token looks at the others. Each token builds a _query_ from its vector, and every token it is allowed to see offers a _key_. In this block the query is also the key, because one projection makes both. The match between a query and a key becomes a number, and a better match gives a higher number. A softmax turns those numbers into fractions that add to one. The best match gets the largest fraction. A fraction of 0.25 is 25%. Each token then takes a weighted average of the _values_, the vectors of the tokens it matched. One projection turns that average back into 28 numbers. Both tokens see each other: this block has no mask.

The _MLP_ follows: 2 linear layers of 28 to 28, with a ReLU between them that turns every negative entry into zero. Then the readout turns the sum of the 2 vectors into one number per answer. There are 53, from 0 to 52.

Everything the network learns is in its _weights_: 6,888 numbers. The model is in `src/Network.cs`.

Nothing tells the network which position a number sits in: no position table, no index. Addition does not care about the order, and the readout adds the 2 vectors. The network cannot tell the operands apart, and it does not have to.

## The jump

![Accuracy against the training step. Training accuracy reaches 96% by step 1,000 and holds near 98%, while the accuracy on the unseen sums stays at 20%. The unseen sums then rise to 47% at step 5,000 and 88% at step 6,000, fall back to 75% at step 8,250, and reach 100% at step 12,000.](/blog/grokking-cliff.svg)

*Figure 2. Accuracy on the 562 training sums and on the 2,247 unseen ones.*

The blue line is the accuracy on the training sums, the red line on the unseen ones. The network is near perfect on what it studied, and flat on everything else, for 4,000 steps.

Then the red line moves, and not in a straight line. At step 8,250 it falls back to 75% on its way up. The network is moving from one way of answering to another, and for a while it holds both.

![Loss on the answer, logarithmic scale, against the training step. Both curves start near 4, which is a blind guess among 53 answers. The training loss falls to about 0.35 by step 750, while the unseen loss climbs to 12 and stays above 7 for about 3,000 steps. After step 5,000 the unseen loss falls too, and both end at or below 0.07.](/blog/grokking-loss.svg)

*Figure 3. The loss on the right answer, on a logarithmic scale.*

At step 0 both curves sit near 4, which is a blind guess among 53. The blue line falls to about 0.35 as the network memorizes. The red line goes the other way, and climbs to 12, far above the guessing line. On 80% of the unseen sums, the network is sure of the wrong answer.

From step 4,000 the red line turns, and both end below 0.08. That is what a rule looks like.

The table below is the same run, at 6 checkpoints.

| step | training sums | unseen sums | size of the weights |
| ---: | ---: | ---: | ---: |
| 0 | 1.2% | 2.1% | 6.6 |
| 1,000 | 95.7% | 19.3% | 18.0 |
| 4,000 | 99.1% | 24.6% | 15.9 |
| 6,000 | 100.0% | 88.2% | 12.9 |
| 8,250 | 93.8% | 75.3% | 13.5 |
| 12,000 | 100.0% | 100.0% | 11.3 |
Each row is measured on all 562 training sums and all 2,247 unseen ones.

An early stop would have ended this run at step 4,000, with about 25% on the unseen sums and the rule still out of reach.

## Inside the jump

There are 2 ways to pass the training sums. The first is a lookup table: one answer for each, fast to learn, and it says nothing about a sum that is not in it. The other is addition modulo 53, which answers every sum.

Both fit the training sums equally well. **Weight decay** decides between them. At every step each weight drifts a little towards zero, so none can grow for free. A table needs big weights, because each stored answer has to come out above the other 52 for that sum. The rule needs smaller ones. So the table becomes more expensive as the run goes on, and the cheaper solution wins.

![Size of the weights and accuracy against the training step, each on its own axis. The size, the square root of the sum of the squares of the 6,888 weights, rises from 6.6 to 18.0 in the first 750 steps while the network memorizes, then falls to 11.3 as the rule appears. The accuracy on the unseen sums rises from 2% to 100%.](/blog/grokking-norm.svg)

*Figure 4. The size of the weights, and the unseen accuracy, in the same run.*

The size of the weights is the square root of the sum of the squares. It rises from 6.6 to 18.0 while the network stores the table, and falls to 11.3 as the rule appears. Only the decay pulls it down, at every step, and it settles near 11 when the rule arrives.

One limit: the long plateau needs a small dataset. A language model trained on trillions of tokens cannot memorize them all, so it is pushed to generalize from the start. The same trade may explain long training and weight decay in other networks, but that is an argument here, not a measurement.

## The control

The control is the same run with the decay at zero. `--wd 0` sets it to zero and changes nothing else. The network then memorizes and stops. The unseen accuracy, measured on the same 2,247 sums, ends at 20.1%. After step 1,000 it stays between 18.5% and 20.2% for the rest of the run. The size of the weights grows to 38, and the unseen loss reaches 59.

```
make control
```

## Run it

You need the .NET SDK 11 or newer. The first build downloads libtorch, a few hundred megabytes.

```
git clone https://github.com/jacano/grokking-torchsharp
cd grokking-torchsharp
make run
```

The run takes about 15 seconds. It prints its progress and draws the four figures. `make control` runs the same model without weight decay.

![The chance the network gives to each of the 53 possible answers for 12 + 35: answer 47 takes 97%, and every other answer stays close to 0%, so the network solves one of the unseen sums.](/blog/grokking-probabilities.svg)

*Figure 5. The chances for one unseen sum, 12 + 35.*

`12 + 35` is unseen, so the 97% on `47` comes from the rule.

## Try it

You do not need to know the maths to try the code. Change one thing, run it again, and compare the figures. The settings are at the top of `src/Program.cs`.

- Change the seed: `make run ARGS="--seed 7"`.
- Change how much of the data trains the network (`TrainFrac`).
- Change the modulus (`Modulus`) from 53 to 31 or 97.
- Change the weight decay (`Wd`) and find the value where the rule stops arriving.

## Words used here

- A _token_ is one input symbol. Here it is a number from 0 to 52.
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
- _Generalisation_ is how well the network does on examples it has not seen.
- The _MLP_ is a small two-layer network inside a block. _ReLU_ turns negative numbers into zero.
- _Weight decay_ is a small push that moves every weight towards zero at each step.
- A _checkpoint_ is a point where the program measures the network.
- A _seed_ is the number that sets the random choices.

## Further reading

- [Progress measures for grokking via mechanistic interpretability](https://arxiv.org/abs/2301.05217) (Nanda et al., 2023) opens the network and finds the circuit for modular addition.
- [Omnigrok: Grokking Beyond Algorithmic Data](https://arxiv.org/abs/2210.01117) (Liu et al., 2022) connects grokking to the size of the weights.
- [Birth of a Transformer: A Memory Viewpoint](https://arxiv.org/abs/2306.00802) (Bietti et al., 2023) follows the induction head as it forms.
