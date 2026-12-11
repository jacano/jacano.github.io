---
title: 'Grokking: the jump from memory to rule'
date: '2026-10-05'
tag: 'Machine Learning'
excerpt: 'A small neural network memorizes 562 sums, and then learns to add.'
---

A small neural network learns to add numbers modulo 53. Inside it there are 7,672 numbers, which the field calls weights, and training only changes those.

After 1,000 steps it answers 97% of the sums it trained on, and 20% of the unseen sums. Guessing would give 1.9%, because there are 53 possible answers. So the network has its own sums by heart, and little else.

Then the rest arrives. From step 3,000 to step 7,000 the accuracy on the unseen sums goes from 21% to 100%: all 2,247 come out right. A dip at step 9,000 takes it back to 92%, and step 10,000 returns it to 100%.

That late jump is **grokking**. The name comes from [Grokking: Generalization Beyond Overfitting on Small Algorithmic Datasets](https://arxiv.org/abs/2201.02177) (Power et al., 2022), which saw it in small networks trained on small algorithmic tasks. The network here is one _transformer_ block, of the kind that chat models stack dozens of times. The experiment is two C# files and takes about 15 seconds.

## The task

Add the two numbers, then divide by 53 and keep the remainder. That is addition modulo 53, and the answer is always a number from 0 to 52:

```
12 + 35 = 47          below 53, so it stays
40 + 30 = 70          70 - 53 = 17
50 + 50 = 100         100 - 53 = 47
```

The network reads the two numbers and gives a score to each of the 53 answers. The highest score is the answer.

There are 2,809 sums, because each first number from 0 to 52 can go with each second number from 0 to 52. I train on 562 of them. The other 2,247 are the unseen sums, and the network never sees them. A network can always repeat a sum it has seen, so the unseen sums are the only proof that it learned addition.

## The model

The whole network is one block. It reads the two numbers, lets them look at each other, and then answers.

- Each number is a _token_. One table turns a token into a vector, a list of 28 numbers.
- One _attention_ step. Each _token_ asks a question and offers an answer. The names for these are the query, the key and the value. The score of two tokens is the dot product of one query with the other key: multiply the matching numbers and add them up. A softmax turns the two scores into weights between 0 and 1 that add up to 1, so the bigger score gets the bigger share. Each token then collects a weighted mix of the two values.
- A small _MLP_ follows: a hidden layer of the same width, a ReLU that turns negative numbers into zero, and back to 28 numbers.
- The two positions are added together, and one last layer, the readout, turns the result into 53 scores.

There is no table that says which position a number sits in, because the network does not need one. Addition does not care about the order, so the readout adds the two positions, and the answer cannot depend on which number arrived first.

The 7,672 numbers break down like this: 1,484 in the table that turns a number into a vector, 3,136 in the _attention_ step, 1,568 in the two _MLP_ layers, and 1,484 in the readout.

**TorchSharp**, the .NET version of PyTorch, computes how much to change each number at every step. That is why the network is one class and the training loop is a handful of lines.

## The jump

![Accuracy against the training step. Training accuracy reaches 97% by step 1,000 and holds near 98%, while the accuracy on the unseen sums stays at 20%. The unseen sums then rise to 60% at step 4,500, 95% at step 6,000 and 100% at step 7,000.](/blog/grokking-cliff.svg)

The blue line is the training sums, and the red line is the unseen sums. At step 1,000 the blue line is at 97% and the red line at 20%, and for the next 2,000 steps the red line does not move while the blue line holds near 98%.

The network is not stuck, though. It already knows the answers to its own sums, and from step 3,000 it starts to trade what it memorized for a rule that also works on the unseen sums. The blue line reaches 100% at step 4,000, and the red line climbs to meet it.

## What the loss shows

Accuracy counts the answers that come out right. The loss looks at the chance behind each answer, and it does not forgive a confident mistake.

The network does not answer with one number. Its 53 scores become 53 chances that add up to 1, the same way the two attention weights did, and training pushes the chance of the right answer up. The loss charges for how much chance the right answer got: a chance of 90% costs 0.1, one in a thousand costs 7, and one in sixty thousand costs 11.

![Loss on the answer, logarithmic scale, against the training step. Both curves start near 4, which is one chance in 53 for the right answer. The training loss falls to 0.3 by step 750, while the unseen loss climbs to 11 and stays above 7 for 2,000 steps. After step 5,000 the unseen loss falls too, and both end near 0.07.](/blog/grokking-loss.svg)

At step 0 the two curves sit near 4, because the network is guessing and every answer gets one chance in 53. The blue line then falls to 0.3 as the network learns its 562 sums. The red line goes the other way: it climbs to 11, more than a thousand times less chance for the right answer than at the start.

Memorizing did not leave the network undecided: it gets four unseen sums in five wrong, and on those it is sure of the wrong answer.

At step 3,000 the red line turns. It falls with the blue one, and both end below 0.08, which is more than 92% of the chance for the right answer, on the training sums and on the unseen ones. That is what a rule looks like.

## Why it happens

Two different solutions can explain the 562 training sums. The first is a lookup table: store the answer to each of them. It is quick, and it says nothing about a sum that is not in the table. The second is addition modulo 53, which answers every sum.

A table is also sure of itself. For a sum that is not in it, it still answers with confidence, which is why the unseen loss climbs before it falls.

Both solutions fit the training sums equally well, and the training has no preference between them. **Adam**, the optimizer, is the rule that moves the numbers: at each step it nudges every number in the direction that makes the loss smaller, and it never asks how big the numbers are. What decides here is **weight decay**, a second pull inside the same step: every number drifts a little towards zero, so none of them can grow for free. A table needs big numbers, one for each stored answer, while the rule needs smaller ones. So the table becomes more expensive as the run goes on, and the cheaper solution wins.

![Size of the numbers and accuracy against the training step, each on its own axis. The size rises from 7.0 to 18.1 in the first 750 steps while the network memorizes, then falls to 11.3 as the rule appears. The accuracy on the unseen sums rises from 2% to 100%.](/blog/grokking-norm.svg)

The size of the numbers starts at 7.0, climbs to 18.1 in the first 750 steps while the network stores the table, and then falls to 11.3. Only the decay pulls them down, and it does so at every step, so the size falls while the unseen accuracy waits. It settles near 11 when the rule is in place.

## Two ways to apply the same decay

The same decay can do different things, depending on where it goes. Here it is inside the step: Adam moves each number towards a smaller loss and, in the same motion, the decay pulls it a little towards zero. **AdamW** does the second part after the step, as a separate shrink. With AdamW this run never learns addition. It ends at 20.5% on the unseen sums, about the same as the run with no decay at all, and the numbers end at a size of about 32 instead of 11.

So weight decay means two different things, and one of them does nothing here.

## The control

With the decay at zero, the network memorizes the 562 sums and stops there. From step 1,000 to step 12,000, the accuracy on the unseen sums stays between 20.2% and 20.4%. The size of the numbers grows to 37, because nothing charges for them, and the unseen loss reaches 44.

That level is the same one the main run holds before the jump, so a fifth of the unseen sums is what the table gives away for free. It never goes above that on its own.

| run | unseen sums | size of the numbers |
| --- | ---: | ---: |
| with decay | 100% | 11.3 |
| no decay | 20.2% | 37.0 |
| AdamW | 20.5% | 31.9 |

The three runs differ in one number and one flag: how much decay, and where the optimizer applies it. The decay is what turns the table into the rule.

## Reproduce it

You need the .NET SDK 11 or newer. The first build downloads PyTorch's native library, a few hundred megabytes.

```bash
git clone https://github.com/jacano/grokking-torchsharp
cd grokking-torchsharp
make run
```

The run takes about 15 seconds and writes a CSV with one row every 250 steps and the figures of this article. The last 2,000 of its 12,000 steps make the changes smaller and smaller, down to zero, so the run stops on the solution it found instead of jumping around it.

After training, `make save` writes the network to disk and `make infer` asks for a sum:

```bash
make infer PAIR=12+35
```

```
inference 12+35 = 47  [ok]  top: 47 (98%), 21 (1%), 20 (0%)
```

![The chance the network gives to each of the 53 possible answers for 12 + 35: answer 47 takes 98%, and every other answer stays close to 0%, so the network solves one of the unseen sums.](/blog/grokking-probabilities.svg)

`12 + 35` is one of the unseen sums, so the 98% on `47` is addition at work, not a stored answer.

## What I take from this

Accuracy on the training sums says little on its own. In this run the network answers every training sum by step 4,000, and it still misses more than half of the unseen sums. Before that it does worse: memorizing makes it sure of the wrong answer. The decay is what separates the table from the rule, and the rule needs very few numbers: 28 per position, 7,672 in total.

I am not a machine learning researcher. This was a small experiment, which I could reproduce from start to end, understand and enjoy watching. The code, the data and the logs are in [github.com/jacano/grokking-torchsharp](https://github.com/jacano/grokking-torchsharp), so anyone who wants to see it happen can run it in fifteen seconds.
