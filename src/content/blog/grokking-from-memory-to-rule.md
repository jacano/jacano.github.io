---
title: 'Grokking: the jump from memory to rule'
date: '2026-10-05'
tag: 'Machine Learning'
excerpt: 'A small neural network memorizes 562 sums, and then learns to add.'
---

At step 1,000 the network answers 96% of the 562 sums it trained on. On the 2,247 it never saw, measured the same way, it gets 19% right. Guessing would give 1.9%, so it has memorized its own sums and little else. It stays near that for four thousand steps. Then it learns to add.

That late jump is **grokking**, from [Grokking: Generalization Beyond Overfitting on Small Algorithmic Datasets](https://arxiv.org/abs/2201.02177) (Power et al., 2022). The interesting part is not that the network gets better. It is that the network was already perfect on everything it could see, and the thing that changed was which of two solutions it was using.

This is the measurement, the mechanism, and a 6,888-weight implementation you can run in fifteen seconds. Its companion is [induction heads](/blog/induction-heads-the-jump-from-nothing-to-a-circuit/), where a network learns a task it could not do at all. The code is at [github.com/jacano/grokking-torchsharp](https://github.com/jacano/grokking-torchsharp).

## The task

Add the two numbers, then divide by 53 and keep the remainder. The answer is always a number from 0 to 52:

```
12 + 35 = 47          below 53, so it stays
40 + 30 = 70          70 - 53 = 17
50 + 50 = 100         100 - 53 = 47
```

Every pair from 0 to 52 gives one sum, so there are 53 × 53 = 2,809. The program builds all of them when it starts; there is no data file. I train on 562, picked at random, and measure the other 2,247, which the network never sees. That is the only proof that it learned addition. A network can always repeat a sum it has seen.

Each step reads 128 of the 562, drawn again at random. That number is a narrow choice. With 32 or 64 the step is too noisy to find the rule.

## The network

The whole network is one block: one _attention_ step, one _MLP_ (a small feed-forward layer), and one readout.

![The block as a chain. Two tokens become two vectors of 28 entries; a rescale that has no weights; an attention step where the two vectors compare with each other and mix; the vector each token started from added back; another rescale; an MLP of 28 to 28 to 28 with a ReLU; the vector added back again; the two vectors added into one of 28 entries; and the readout, which turns 28 entries into 53 numbers. A dashed line marks the flow from left to right.](/blog/grokking-architecture.svg)

*Figure 1. One block: attention, then an MLP, then the readout.*

- Each number is a _token_. One table turns it into a _vector_ of 28 numbers.
- One _attention_ step. Each token builds a _query_ from its vector, and the match between two is the dot product of their queries. A softmax turns the matches into shares that add to one, each token takes a weighted mix, and one projection turns it back into 28 numbers.
- A small _MLP_ follows: a hidden layer of the same width, a ReLU that turns negative entries into zero, and back to 28 numbers.
- The two vectors, one per position, are added together, and one readout turns the sum into 53 numbers, one per answer.

Two details are housekeeping, with no weights. Each step adds its result back to the vector it started from, and rescales it first, so the entries stay in a workable range.

Nothing tells the network which position a number sits in: no position table, no index. Addition does not care about the order, and the readout adds the two vectors. The network cannot tell the operands apart, and it does not have to.

## The jump

![Accuracy against the training step. Training accuracy reaches 96% by step 1,000 and holds near 98%, while the accuracy on the unseen sums stays at 20%. The unseen sums then rise to 47% at step 5,000 and 88% at step 6,000, fall back to 75% at step 8,250, and reach 100% at step 12,000.](/blog/grokking-cliff.svg)

*Figure 2. Accuracy on the 562 training sums and on the 2,247 unseen ones.*

The blue line is the accuracy on the training sums, the red line on the unseen ones. The network is near perfect on what it studied, and flat on everything else, for four thousand steps.

Then the red line moves, and not in a straight line. At step 8,250 it falls back to 75% on its way up. The network is moving from one way of answering to another, and for a while it holds both.

![Loss on the answer, logarithmic scale, against the training step. Both curves start near 4, which is 1/53 of the chance for the right answer. The training loss falls to 0.4 by step 750, while the unseen loss climbs to 12 and stays above 7 for 2,000 steps. After step 5,000 the unseen loss falls too, and both end near 0.07.](/blog/grokking-loss.svg)

*Figure 3. The loss on the right answer, on a logarithmic scale.*

Accuracy counts right answers. The loss looks at the chance behind each answer, and it does not forgive a confident mistake. It is a price: a chance of nine in ten costs 0.1, one in a thousand costs 7. Each time the chance falls by a factor of ten, the price rises by about 2.3, which is why the figure uses a logarithmic scale.

At step 0 both curves sit near 4, which is 1/53 of the chance. The blue line falls to 0.4 as the network memorizes. The red line goes the other way, and climbs to 12. That is more than a thousand times less chance than at the start: on four of five unseen sums, the network is sure of the wrong answer.

From step 4,000 the red line turns, and both end below 0.08. That is what a rule looks like.

The table below is the same run, measured at six checkpoints.

| step | training sums | unseen sums | size of the weights |
| ---: | ---: | ---: | ---: |
| 0 | 1.2% | 2.1% | 6.6 |
| 1,000 | 95.7% | 19.3% | 18.0 |
| 4,000 | 99.1% | 24.6% | 15.9 |
| 6,000 | 100.0% | 88.2% | 12.9 |
| 8,250 | 93.8% | 75.3% | 13.5 |
| 12,000 | 100.0% | 100.0% | 11.3 |
Every row is one checkpoint of the run, measured on all 562 training sums and all 2,247 unseen ones.

## Why it happens

Two solutions explain the 562 training sums. One is a lookup table: one answer for each, fast to learn, and it says nothing about a sum that is not in it. The other is addition modulo 53, which answers every sum.

Both fit the training sums equally well. **Weight decay** decides between them. At every step each weight drifts a little towards zero, so none can grow for free. A table needs big weights, because each stored answer has to come out above the other 52 for that sum. The rule needs smaller ones. So the table becomes more expensive as the run goes on, and the cheaper solution wins.

![Size of the weights and accuracy against the training step, each on its own axis. The size, the square root of the sum of the squares of the 6,888 weights, rises from 6.6 to 18.0 in the first 750 steps while the network memorizes, then falls to 11.3 as the rule appears. The accuracy on the unseen sums rises from 2% to 100%.](/blog/grokking-norm.svg)

*Figure 4. The size of the weights, and the unseen accuracy, in the same run.*

The size of the weights is the square root of the sum of the squares. It rises from 6.6 to 18.0 while the network stores the table, and falls to 11.3 as the rule appears. Only the decay pulls it down, at every step, and it settles near 11 when the rule arrives.

## The control

The main run uses a decay of 0.005. `--wd 0` sets it to zero and changes nothing else. The network then memorizes and stops. The unseen accuracy stays between 20.0% and 20.1% for the whole run, the size grows to 38, and the unseen loss reaches 59.

One setting is the difference between the table and the rule.

## What the numbers do not say

**"Stop when the validation loss stops improving."** This run is the counter-example. The unseen accuracy sits at about 20% for four thousand steps, then moves to 100%. A run that looks stuck can still be changing which solution it uses.

**"Memorizing is the end of learning."** It is the start. The table and the rule fit the training sums equally well, and the accuracy cannot tell them apart. What changes is the size of the weights, and the decay turns that into an advantage.

**"Grokking is a bigger network doing something smarter."** It is the same network, the same data and the same loss. The expensive solution loses because it is expensive. And the long plateau needs a small dataset. A language model trained on trillions of tokens cannot memorize them all, so it is pushed to generalize from the start.

That the same trade explains long training and weight decay in other networks is an argument, not a measurement here.

## Run it

You need the .NET SDK 11 or newer. The first build downloads libtorch, a few hundred megabytes.

```
git clone https://github.com/jacano/grokking-torchsharp
cd grokking-torchsharp
make run
```

The run writes a CSV with one row every 250 steps and the figures of this article. The last 2,000 of its 12,000 steps take the learning rate to zero, so the run ends on the solution it found.

At the end the network answers four sums it never trained on:

```
inference 12+35 = 47  [ok]  top: 47 (97%), 6 (1%), 40 (0%)
inference 7+44 = 51  [ok]  top: 51 (93%), 5 (1%), 39 (1%)
inference 50+50 = 47  [ok]  top: 47 (97%), 13 (1%), 6 (1%)
inference 0+13 = 13  [ok]  top: 13 (95%), 20 (2%), 32 (1%)
```

Those four lines are the output, measured on sums the network never saw, and all four are right.

![The chance the network gives to each of the 53 possible answers for 12 + 35: answer 47 takes 97%, and every other answer stays close to 0%, so the network solves one of the unseen sums.](/blog/grokking-probabilities.svg)

*Figure 5. The chances for one unseen sum, 12 + 35.*

`12 + 35` is unseen, so the 97% on `47` comes from the rule, not from a stored answer.

Run it with `make run ARGS="--wd 0"` and the network never gets there. That is the whole experiment: one number, and the difference between a table and a rule.

