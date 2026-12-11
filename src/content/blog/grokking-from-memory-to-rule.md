---
title: 'Grokking: the jump from memory to rule'
date: '2026-10-05'
tag: 'Machine Learning'
excerpt: 'A small neural network memorizes 562 sums, and then learns to add.'
---

A small neural network learns to add numbers modulo 53. Inside it there are 7,672 numbers, and training only changes those.

After 1,000 steps it answers 97% of the sums it trained on, and 20% of the unseen sums. Guessing would give 1.9%, because there are 53 possible answers. So the network has its own sums by heart, and little else.

Then the rest arrives. Between step 3,000 and step 6,000 the accuracy on the unseen sums climbs from 21% to 95%. At step 7,000 it reaches 100%: all 2,247 unseen sums come out right. A dip at step 9,000 takes it back to 92%, and step 10,000 returns it to 100%.

That late jump is **grokking**. The name comes from [Grokking: Generalization Beyond Overfitting on Small Algorithmic Datasets](https://arxiv.org/abs/2201.02177) (Power et al., 2022), which saw it in small networks trained on small algorithmic tasks. The network here is one _transformer_ block, the same idea as the models behind chat programs. The experiment is two C# files and takes about 15 seconds.

## The task

Add the two numbers, then divide by 53 and keep the remainder. That is addition modulo 53, and the answer is always a number from 0 to 52:

```
12 + 35 = 47          below 53, so it stays
40 + 30 = 70          70 - 53 = 17
50 + 50 = 100         100 - 53 = 47
```

The network reads two symbols, one for each number. It gives a score to each of the 53 answers, and the highest score is the answer.

There are 2,809 sums, because each first number from 0 to 52 can go with each second number from 0 to 52. I train on 562 of them. The other 2,247 are the unseen sums, and the network never sees them. A network can always repeat a sum it has seen, so the unseen sums are the only proof that it learned addition.

## The model

The whole network is one block. It reads the two numbers, lets them look at each other, and then answers.

- Each number is a _token_. One table turns a token into a vector, a list of 28 numbers.
- One _attention_ step. Each _token_ asks a question and offers an answer. The names for these are the query, the key and the value. The score of two tokens is the dot product of one query with the other key: multiply the matching numbers and add them up. A softmax turns the two scores into weights between 0 and 1 that add up to 1, so the bigger score gets the bigger share. Each token then collects a weighted mix of the two values.
- A small _MLP_ follows: a hidden layer of the same width, a ReLU that turns negative numbers into zero, and back to 28 numbers.
- The two positions are added together, and one last layer, the readout, turns the result into 53 scores.

There is no table that says which slot a number sits in, because the model does not need one. Addition does not care about the order, so the readout adds the two positions, and the answer cannot depend on which number arrived first.

The 7,672 numbers break down like this: 1,484 for the table of number vectors, 3,136 for the four tables in the _attention_ step, 1,568 for the two _MLP_ layers, and 1,484 for the readout.

TorchSharp computes how much to change each number at every step, so the model is one class and the training loop is a handful of lines.

## The jump

![Accuracy against the training step. Training accuracy reaches 97% by step 1,000 and holds near 98%, while the accuracy on the unseen sums stays at 20%. The unseen sums then rise to 60% at step 4,500, 95% at step 6,000 and 100% at step 7,000.](/blog/grokking-cliff.svg)

The blue line is the training sums, and the red line the unseen sums. At step 1,000 the blue line is at 97% and the red line at 20%. The red line then stays at 20% for another 2,000 steps, while the blue line sits near 98% and touches 100% at step 4,000.

The interesting part is what happens between step 3,000 and step 7,000. The network is not stuck. It already knows the answers to its own sums. During those steps it replaces what it memorized with a rule that also works for the unseen sums, and the red line climbs to meet the blue one.

## What the loss shows

Accuracy says how often the network is right. The loss says how much chance the network gives to the right answer, averaged over the sums: it is small when that chance is high, and it punishes a confident mistake hard.

![Loss on the answer, logarithmic scale, against the training step. The training loss falls below 0.3 by step 750, while the unseen loss rises to 11 at the same step and stays above 7 for 2,000 steps. After step 5,000 the unseen loss falls too, and it ends at 0.07, close to the training loss.](/blog/grokking-loss.svg)

By step 750 the training loss is 0.3 and the unseen loss is 11. A loss of 11 means the right answer gets about one in sixty thousand of the chance, so the network is not only wrong, it is confidently wrong. Memorizing the training sums made it worse on everything else.

The unseen loss then falls with the accuracy, down to 0.07 at the end, which is about 93% for the right answer. Both curves finish together, which is what a rule looks like.

## Why it happens

Two different solutions can explain the 562 training sums. The first is a table: store the answer to each of them. It is quick, and it says nothing about a sum that is not in the table. The second is addition modulo 53, which answers every sum.

Both are possible, and the training has no preference between them. **Adam**, the optimizer, is the rule that moves the numbers: at each step it nudges every number in the direction that makes the loss smaller, and it never asks how big the numbers are. What decides here is **weight decay**, a second pull inside the same step: every number drifts a little towards zero, so none of them can grow for free. A table needs big numbers, one for each stored answer, while the rule needs smaller ones. So the table becomes more expensive as the run goes on, and the cheaper solution wins.

This figure shows it:

![Size of the numbers and accuracy against the training step, each on its own axis. The size rises from 7.0 to 18.1 in the first 750 steps while the network memorizes, then falls to 11.3 as the rule appears. The accuracy on the unseen sums rises from 2% to 100%.](/blog/grokking-norm.svg)

The size of the numbers starts at 7.0, climbs to 18.1 in the first 750 steps while the network stores the table, and then falls to 11.3. The decay charges for every number at every step, and it is the only part of the training that pulls them down. So the size falls while the unseen accuracy waits, and it settles near 11 when the rule is in place.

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

Accuracy on the training sums says little on its own. In this run the network answers every training sum by step 4,000, and it still misses more than half of the unseen sums. The decay is what separates the table from the rule, and the rule needs very few numbers: 28 values per position, 7,672 in total.

I am not a machine learning researcher. This was a small experiment, which I could reproduce from start to end, understand and enjoy watching. The code, the data and the logs are in [github.com/jacano/grokking-torchsharp](https://github.com/jacano/grokking-torchsharp), so anyone who wants to see it happen can run it in fifteen seconds.
