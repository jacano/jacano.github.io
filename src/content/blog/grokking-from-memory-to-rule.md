---
title: 'Grokking: the jump from memory to rule'
date: '2026-10-05'
tag: 'Machine Learning'
excerpt: 'A small neural network memorizes 562 sums, and then learns to add.'
---

A small neural network learns to add numbers modulo 53. Inside it there are 6,888 weights, and training only changes those.

After 1,000 steps it answers 96% of the sums it trained on, and 19% of the unseen sums. Every answer has 53 sums that give it, so guessing would give 1/53, which is 1.9%. So the network has memorized its own sums, and little else.

Then the rest arrives: slowly at first, then all at once, until every unseen sum gets the right answer.

That late jump is **grokking**. The name comes from [Grokking: Generalization Beyond Overfitting on Small Algorithmic Datasets](https://arxiv.org/abs/2201.02177) (Power et al., 2022), which saw it in small networks trained on small algorithmic tasks. The network here is one _transformer_ block, the kind that an _LLM_ stacks dozens of times. The experiment is two C# files, and the run, 12,000 training steps, takes about 15 seconds.

## The task

Add the two numbers, then divide by 53 and keep the remainder. That is addition modulo 53, and the answer is always a number from 0 to 52:

```
12 + 35 = 47          below 53, so it stays
40 + 30 = 70          70 - 53 = 17
50 + 50 = 100         100 - 53 = 47
```

The network reads the two numbers and gives a score to each of the 53 answers. The highest score is the answer it gives.

Every pair of numbers from 0 to 52 gives one sum, so there are 53 × 53 = 2,809 sums. The program builds all of them when it starts; there is no data file. I train on 562 of them, picked at random. The other 2,247 are the unseen sums. I never train on them; I only measure what the network does with them.

A network can always repeat a sum it has seen, so the unseen sums are the only proof that it learned addition. Each of the 12,000 steps reads 128 of the 562, drawn again at random, and moves every weight a little. That number is a choice, and a narrow one: with 32 or 64 the step is too noisy to find the rule, and 256 works but takes longer.

## The model

The whole network is one block. It reads the two numbers, lets them look at each other, and then answers.

![The block as a chain. Two tokens become two vectors of 28 entries; a rescale that has no weights; an attention step where the two vectors score each other and mix; the vector each token started from added back; another rescale; an MLP of 28 to 28 to 28 with a ReLU; the vector added back again; the two vectors added into one of 28 entries; and the readout, which turns 28 entries into 53 scores. A dashed line marks the flow from left to right.](/blog/grokking-architecture.svg)

- Each number is a _token_. One table, with a row for each of the 53 numbers, turns a token into a vector, a list of 28 entries.
- One _attention_ step. Each _token_ asks a question. The score of two tokens is the dot product of their two questions: multiply the matching entries and add them up. A softmax turns the two scores into two shares between 0 and 1 that add up to 1, so the bigger score gets the bigger share. Each token then collects a weighted mix of the two vectors.
- A small _MLP_ follows: a hidden layer of the same width as the vector, a ReLU that turns its negative entries into zero, and back to a vector of 28 entries.
- The two vectors, one per position, are added together, and one last layer, the readout, turns the sum into 53 scores.

Two details of the code are not in that list: each step adds its result back to the vector it started from, and each step first rescales the vector so that its entries stay in a workable range. Both are housekeeping, and neither has weights of its own.

Nothing tells the network which position a number sits in: no second table, no index added to the vector. Addition does not care about the order, and the readout adds the two vectors, so the answer is the same whichever number arrived first. The model cannot tell the two operands apart, and it does not have to.

TorchSharp, the .NET version of PyTorch, computes how much to change each weight at every step. That is why the network is one class and the training loop is a few lines.

## The jump

![Accuracy against the training step. Training accuracy reaches 96% by step 1,000 and holds near 98%, while the accuracy on the unseen sums stays at 20%. The unseen sums then rise to 47% at step 5,000 and 88% at step 6,000, fall back to 75% at step 8,250, and reach 100% at step 12,000.](/blog/grokking-cliff.svg)

The blue line is the accuracy on the training sums, and the red line is the accuracy on the unseen sums. Between step 1,000 and step 3,000 the red line hardly moves, while the blue line holds near 98%.

The network is not stuck, though. From step 4,000 it starts to trade what it memorized for a rule that also works on the unseen sums. The blue line is at 100% by step 5,500, and the red line climbs to meet it. The climb is not straight: at step 8,250 the red line falls back to 75%, and it reaches 100% at step 12,000.

## What the loss shows

Accuracy counts the right answers. The loss looks at the chance behind each answer, and it does not forgive a confident mistake.

The network does not answer with one number. Its 53 scores become 53 chances, the same way the attention scores became shares, and training pushes the chance of the right answer up.

The loss is a price, and it rises as the chance of the right answer falls: a chance of 90% costs 0.1, one in a thousand costs 7, one in sixty thousand costs 11. Each time the chance falls by a factor of ten, the price rises by about 2.3, which is why the next figure puts the loss on a logarithmic scale.

![Loss on the answer, logarithmic scale, against the training step. Both curves start near 4, which is 1/53 of the chance for the right answer. The training loss falls to 0.4 by step 750, while the unseen loss climbs to 12 and stays above 7 for 2,000 steps. After step 5,000 the unseen loss falls too, and both end near 0.07.](/blog/grokking-loss.svg)

At step 0 the two curves sit near 4, because the network is guessing and every answer gets 1/53 of the chance. The blue line then falls to 0.4 as the network learns the training sums. The red line goes the other way: it climbs to 12, more than a thousand times less chance for the right answer than at the start.

Memorizing did not leave the network undecided: it gets four out of five unseen sums wrong, and on those it is sure of the wrong answer.

From step 4,000 the red line turns. It falls with the blue one, and both end below 0.08, which is more than 92% of the chance for the right answer, on the training sums and on the unseen ones. That is what a rule looks like.

## Why it happens

Two different solutions can explain the 562 training sums. The first is a lookup table: store one answer for each of the 562. It is fast to learn, and it says nothing about a sum that is not in the table. The second is addition modulo 53, which answers every sum.

Nothing teaches the network to be unsure, so a sum it has never seen still gets a confident answer. That is why the unseen loss climbs before it falls.

Both solutions fit the training sums equally well. **Adam**, the optimizer, is the rule that moves the weights: at each step it nudges each of the 6,888 weights in the direction that makes the loss smaller, and it has no reason to shrink them. What decides here is **weight decay**, a second pull at every step: each weight drifts a little towards zero, so none of them can grow for free. A table needs big weights, because each stored answer has to come out above the other 52 for that sum; the rule needs smaller ones. So the table becomes more expensive as the run goes on, and the cheaper solution wins.

To follow that trade, one number has to stand for all 6,888 weights: square each one, add the squares, and take the square root. That number says how large the weights are together, and this article calls it the _size_ of the weights.

![Size of the weights and accuracy against the training step, each on its own axis. The size, the square root of the sum of the squares of the 6,888 weights, rises from 6.6 to 18.0 in the first 750 steps while the network memorizes, then falls to 11.3 as the rule appears. The accuracy on the unseen sums rises from 2% to 100%.](/blog/grokking-norm.svg)

The size of the weights starts at 6.6, climbs to 18.0 in the first 750 steps while the network stores the table, and then falls to 11.3. Only the decay pulls the weights down, and it does so at every step, so their size falls while the unseen accuracy stays flat. It settles near 11 when the rule arrives.

## The control

The main run uses a decay of 0.005. `--wd 0` sets it to zero and changes nothing else.

With the decay at zero, the network memorizes the training sums and stops there: from step 1,000 to step 12,000, the accuracy on the unseen sums stays between 20.0% and 20.1%, the size of the weights grows to 38, and the unseen loss reaches 59.

That is the level the main run holds before its jump, and the table reaches it and stays. One setting, 0.005 instead of 0, is the difference between the table and the rule.

## Reproduce it

You need the .NET SDK 11 or newer. The first build downloads PyTorch's native library, a few hundred megabytes.

```bash
git clone https://github.com/jacano/grokking-torchsharp
cd grokking-torchsharp
make run
```

The run writes a CSV with one row every 250 steps and the figures of this article. The last 2,000 of its 12,000 steps make each change to the weights smaller and smaller, down to zero, so the weights stop moving and the run ends on the solution it found.

At the end the network answers four sums it never trained on:

```
inference 12+35 = 47  [ok]  top: 47 (97%), 6 (1%), 40 (0%)
inference 7+44 = 51  [ok]  top: 51 (93%), 5 (1%), 39 (1%)
inference 50+50 = 47  [ok]  top: 47 (97%), 13 (1%), 6 (1%)
inference 0+13 = 13  [ok]  top: 13 (95%), 20 (2%), 32 (1%)
```

The run also draws the chances for `12 + 35`:

![The chance the network gives to each of the 53 possible answers for 12 + 35: answer 47 takes 97%, and every other answer stays close to 0%, so the network solves one of the unseen sums.](/blog/grokking-probabilities.svg)

`12 + 35` is one of the unseen sums, so the 97% on `47` comes from the rule, not from a stored answer.

## What I take from this

The training accuracy is not evidence. It goes up while the model is only memorizing, and the unseen loss turns first: a run that looks stuck for thousands of steps is still moving underneath, and only that loss shows it.

What it takes is small: one block, a vector of 28 entries at each position, and 6,888 weights in total.

I am not a machine learning researcher. This was a small experiment, which I could reproduce from start to end, understand and enjoy watching. The code and the log of the run are in [github.com/jacano/grokking-torchsharp](https://github.com/jacano/grokking-torchsharp), so anyone who wants to see it happen can run it and watch the jump.
