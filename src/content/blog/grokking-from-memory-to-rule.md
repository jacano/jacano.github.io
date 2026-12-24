---
title: 'Grokking: from memorizing to understanding'
date: '2026-10-05'
tag: 'Machine Learning'
excerpt: 'A small neural network memorizes sums modulo 53. Much later, with nothing new to study, it learns the rule.'
---

I trained a small neural network on **modular addition**: given `a` and `b`, answer `(a + b) mod 53`. After 1,000 steps of training it knew almost every sum it had studied, and it failed almost every new one. I let it continue with the same sums. By step 12,000 it got every new sum right.

This delayed jump is called _grokking_. I wanted to see it happen in a network small enough to train in seconds, and then look inside to find out what had changed. You do not need to know machine learning to follow it.

## The task

Modular addition is addition that starts again from 0 when it reaches a limit. You add the 2 numbers, divide by 53 and keep the remainder:

```
(12 + 35) mod 53 = 47
(40 + 30) mod 53 = 70 - 53 = 17
```

The hours of a clock work in the same way with 12: 5 hours after 10 is 3.

The network reads `a` and `b`, both from 0 to 52, and chooses one of 53 answers. It does not know that they are numbers, or that there is an addition. For the network they are 53 different symbols. It only sees which symbol is the right answer for each pair.

There are 53 × 53 = 2,809 sums. The network studies 562 of them, again and again. I use the others to test it.

There is one detail to be careful with. This network cannot tell `12 + 35` from `35 + 12`, so if it studied one, it knows the other. I call a sum **new** only if the network studied it in neither order. There are 1,795 new sums.

## The network and its weights

The network is a calculation with 6,888 values that can change. These values are called _weights_. At the start they are random, so the answers are random too.

Training changes the weights in small steps. In each step the network answers 128 of the studied sums, and every weight is corrected a little, in the direction that makes those answers better. Everything that the network learns has to be in its weights, because nothing else changes.

The weights have 2 different jobs:

- **1,484 weights describe the numbers**, 28 for each one. When the network reads 12, it takes the 28 weights of 12 and works with them.
- **The other 5,404 weights do the calculation.** They are the same for every sum.

## First it memorizes

![Accuracy against the training step. The training sums and the reversed sums reach 95% by step 1,000, while the new sums are at 0.2%. The new sums then rise to 34% at step 5,000 and 85% at step 6,000, fall back to 71% at step 8,250, and reach 100% at step 12,000.](/blog/grokking-cliff.svg)

*Figure 1. The sums it studied (blue), the same sums in the other order (orange) and the new sums (red).*

At step 1,000 it gets 96% of the studied sums right. From that line alone, I would have stopped there.

On the new sums it gets 0.2%. A blind guess would get about 2%. So its weights hold the answers it has studied, and they are of no use for a sum that it has not seen.

The training continues with the same sums, and the weights continue to change. For the next 3,000 steps the red line hardly moves. Then it climbs: 34% at step 5,000 and 85% at step 6,000. It falls back for a while, and it ends at 100%.

Figure 2 shows the same change, sum by sum:

![Three squares of 53 by 53 cells, one cell for each sum, at steps 1,000, 5,000 and 12,000. The network answers 0.2% of the new sums right in the first, 33.8% in the second, spread over the whole square, and 100% in the third.](/blog/grokking-sums.svg)

*Figure 2. Each small cell is one sum. The network never studies the pink and blue ones.*

## What it finds

The network of step 1,000 and the network of step 12,000 have the same parts. Only the values of the weights are different. So if there is a rule, it has to be in them.

I looked at the weights that describe the numbers. With 2 weights for each number, I could use them as a position and draw every number as a point on paper. With 28 it is the same idea, but there are 28 directions, and a drawing has only 2. So, for each of these 2 drawings, I chose the 2 directions that best show the order I found at the end:

![The 53 numbers drawn where the network keeps them. At step 1,000 they are scattered without order. At step 12,000 they form a circle, and each number is next to the one that is 6 larger: 0, 6, 12, 18, 24.](/blog/grokking-circle.svg)

*Figure 3. The 28 weights of each number, seen from 2 directions, at 2 moments of the training.*

When the network has only memorized, I see no order in these weights. At the end they put the numbers in a circle.

Start at 0 and go around: 6, 12, 18, 24. Each number is 6 more than the one before. So to add 6, you move one place, from any number. After 47 comes 0, because 47 + 6 = 53, and 53 mod 53 is 0. The circle closes in the same place where the addition starts again.

That is why a circle is useful here. The same move works for all the numbers, also in the sums that the network never studied. Nobody put this order in the weights. It came from the training.

There is more than one circle. The 28 weights have room for several, and this network uses 3, with the numbers in a different order in each. To check that they matter, I changed the weights that describe the numbers, left the other 5,404 as they were, and asked the new sums again:

| what I left in those weights | new sums right |
| --- | ---: |
| everything | 100% |
| only the 3 circles | 100% |
| only the largest circle | 4% |
| everything except the 3 circles | 2% |

I trained the network 4 more times, with other random weights at the start and other studied sums. Circles appeared in all of them: 3 of them ended with 3 circles, and the other with 4.

This check has a limit. It shows how the weights describe the numbers, and that the answers depend on the circles. I did not follow what the other 5,404 weights do with them. The paper by Nanda et al., at the end, follows the whole calculation in a similar network.

## Why it does not stop at the memorized answers

At step 1,000 the answers to the studied sums were almost all right, so there was little left to correct. What made the weights continue to change?

In every step, besides the correction, the training moves each weight a little towards 0. This is called **weight decay**. A weight stays large only if the corrections keep it large.

In this network, the memorized answers need large weights. The rule gives the same answers with smaller ones. So, as long as the training continues, weight decay favors the rule.

![Size of the weights and accuracy on the new sums against the training step. The size rises from 6.6 to 18.0 in the first 750 steps while the network memorizes, then falls to 11.3 as the rule appears. The accuracy on the new sums rises from 2% to 100%.](/blog/grokking-norm.svg)

*Figure 4. The size of the weights (blue) and the accuracy on the new sums (red).*

The weights grow while the network memorizes, and they become smaller while it learns the rule.

I also trained the same network without weight decay. It memorized every sum it studied, and after the same 12,000 steps it got none of the new ones right. The circles did not appear in its weights.

## What I learned

The results on the studied sums did not tell me which of the 2 things the network had done. With 2 very different sets of weights, it gave almost the same answers to them. I could only see the difference with sums that it had not studied, and later by looking at the weights themselves.

I also learned how much this depends on the details. With other random weights and other studied sums, the jump comes earlier or later, and some runs end a little below 100%. This is also a tiny network with a task that has one exact rule. I would not assume that a large model behaves in the same way.

## Run it

You need the .NET SDK 11 or newer. The first build downloads a few hundred megabytes, and then the training takes about 15 seconds.

```
git clone https://github.com/jacano/grokking-modular-addition
cd grokking-modular-addition
make run        # the network of this article
make control    # the same network without weight decay
```

The full tables and the technical details are in the [README](https://github.com/jacano/grokking-modular-addition).

## Further reading

- [Grokking: Generalization Beyond Overfitting on Small Algorithmic Datasets](https://arxiv.org/abs/2201.02177) (Power et al., 2022) is the paper that gave grokking its name.
- [Progress measures for grokking via mechanistic interpretability](https://arxiv.org/abs/2301.05217) (Nanda et al., 2023) opens a network like this one and follows the calculation inside.
- [Induction heads](/blog/induction-heads-the-jump-from-nothing-to-a-circuit/) is the companion article: another small network, and another sudden jump.
