---
title: 'Grokking: the jump from memory to rule'
date: '2026-10-05'
tag: 'Machine Learning'
excerpt: 'A small neural network memorizes 562 sums, and then learns to add.'
---

A small neural network learns to add numbers modulo 53. Inside it there are 6,888 weights.

After 1,000 steps it answers 96% of the sums it trained on, and 19% of the unseen sums. Guessing would give 1.9%, so it has memorized its own sums and little else.

That late jump is **grokking**, from [Grokking: Generalization Beyond Overfitting on Small Algorithmic Datasets](https://arxiv.org/abs/2201.02177) (Power et al., 2022). The network is one _transformer_ block, the kind a large model stacks dozens of times. It is two C# files, and the run, 12,000 steps, takes about 15 seconds.

## The task

Add the two numbers, then divide by 53 and keep the remainder. The answer is always a number from 0 to 52:

```
12 + 35 = 47          below 53, so it stays
40 + 30 = 70          70 - 53 = 17
50 + 50 = 100         100 - 53 = 47
```

Every pair from 0 to 52 gives one sum, so there are 53 × 53 = 2,809. The program builds all of them when it starts; there is no data file. I train on 562, picked at random, and measure the other 2,247, which the network never sees. That is the only proof that it learned addition: a network can always repeat a sum it has seen.

Each step reads 128 of the 562, drawn again at random. That number is a narrow choice: with 32 or 64 the step is too noisy to find the rule.

## The model

The whole network is one block: one _attention_ step, one _MLP_, and one readout.

![The block as a chain. Two tokens become two vectors of 28 entries; a rescale that has no weights; an attention step where the two vectors score each other and mix; the vector each token started from added back; another rescale; an MLP of 28 to 28 to 28 with a ReLU; the vector added back again; the two vectors added into one of 28 entries; and the readout, which turns 28 entries into 53 scores. A dashed line marks the flow from left to right.](/blog/grokking-architecture.svg)

- Each number is a _token_. One table turns it into a vector of 28 entries.
- One _attention_ step. Each token asks a question, and the score of two is the dot product of their questions. A softmax turns the scores into shares that add to one, each token takes a weighted mix, and one projection turns it back into 28 entries.
- A small _MLP_ follows: a hidden layer of the same width, a ReLU that turns negative entries into zero, and back to 28 entries.
- The two vectors, one per position, are added together, and one readout turns the sum into 53 scores.

Two details are housekeeping, with no weights: each step adds its result back to the vector it started from, and rescales it first, so the entries stay in a workable range.

Nothing tells the network which position a number sits in: no position table, no index. Addition does not care about the order, and the readout adds the two vectors, so the model cannot tell the operands apart, and it does not have to.

## The jump

![Accuracy against the training step. Training accuracy reaches 96% by step 1,000 and holds near 98%, while the accuracy on the unseen sums stays at 20%. The unseen sums then rise to 47% at step 5,000 and 88% at step 6,000, fall back to 75% at step 8,250, and reach 100% at step 12,000.](/blog/grokking-cliff.svg)

The blue line is the accuracy on the training sums, the red line on the unseen ones. Near perfect on what the network studied, flat on everything else, for four thousand steps.

Then the red line moves, and not in a straight line. At step 8,250 it falls back to 75% on its way up, because the network is moving from one way of answering to another, and for a while it holds both.

![Loss on the answer, logarithmic scale, against the training step. Both curves start near 4, which is 1/53 of the chance for the right answer. The training loss falls to 0.4 by step 750, while the unseen loss climbs to 12 and stays above 7 for 2,000 steps. After step 5,000 the unseen loss falls too, and both end near 0.07.](/blog/grokking-loss.svg)

Accuracy counts right answers. The loss looks at the chance behind each answer, and it does not forgive a confident mistake. It is a price: a chance of 90% costs 0.1, one in a thousand costs 7. Each time the chance falls by a factor of ten, the price rises by about 2.3, which is why the figure uses a logarithmic scale.

At step 0 both curves sit near 4, which is 1/53 of the chance. The blue line falls to 0.4 as the network memorizes. The red line goes the other way and climbs to 12, a thousand times less chance than at the start: on four of five unseen sums the network is sure of the wrong answer.

From step 4,000 the red line turns, and both end below 0.08. That is what a rule looks like.

## Why it happens

Two solutions explain the 562 training sums. One is a lookup table: one answer for each, fast to learn, and it says nothing about a sum that is not in it. The other is addition modulo 53, which answers every sum.

Both fit the training sums equally well. **Weight decay** decides between them: at every step each weight drifts a little towards zero, so none can grow for free. A table needs big weights, because each stored answer has to come out above the other 52 for that sum; the rule needs smaller ones. The table becomes more expensive as the run goes on, and the cheaper solution wins.

![Size of the weights and accuracy against the training step, each on its own axis. The size, the square root of the sum of the squares of the 6,888 weights, rises from 6.6 to 18.0 in the first 750 steps while the network memorizes, then falls to 11.3 as the rule appears. The accuracy on the unseen sums rises from 2% to 100%.](/blog/grokking-norm.svg)

The size of the weights, the square root of the sum of the squares, rises from 6.6 to 18.0 while the network stores the table, and falls to 11.3 as the rule appears. Only the decay pulls it down, at every step, and it settles near 11 when the rule arrives.

## The control

The main run uses a decay of 0.005. `--wd 0` sets it to zero and changes nothing else. The network then memorizes and stops: the unseen accuracy stays between 20.0% and 20.1% for the whole run, the size grows to 38, and the unseen loss reaches 59.

One setting is the difference between the table and the rule.

## Why it matters

The usual advice is to stop training when the validation loss stops improving. This run shows what that advice misses: the network can still be improving underneath, and the number that matters can turn after four thousand flat steps.

The turn comes from a competition. Two solutions fit the training sums equally well, and weight decay decides between them, because a table needs larger weights than a rule. That is the argument for a long run, and for weight decay itself: they give the cheaper solution time to win.

One limit: the long plateau needs a small dataset. A model trained on trillions of tokens cannot memorize them all, so it is pushed to generalize from the start.

## Reproduce it

You need the .NET SDK 11 or newer. The first build downloads PyTorch's native library, a few hundred megabytes.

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

![The chance the network gives to each of the 53 possible answers for 12 + 35: answer 47 takes 97%, and every other answer stays close to 0%, so the network solves one of the unseen sums.](/blog/grokking-probabilities.svg)

`12 + 35` is unseen, so the 97% on `47` comes from the rule, not from a stored answer.

The training accuracy is not evidence: it goes up while the network only memorizes, and the unseen loss turns first. The code and the log of the run are in [github.com/jacano/grokking-torchsharp](https://github.com/jacano/grokking-torchsharp), so anyone can run it and watch the jump.




