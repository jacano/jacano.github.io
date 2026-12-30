---
title: 'Grokking: from memorizing to understanding'
date: '2026-10-05'
tag: 'Machine Learning'
excerpt: 'A small neural network memorizes sums modulo 53. Much later, with nothing new to study, it learns the rule.'
---

I trained a small neural network on **modular addition**: given `a` and `b`, answer `(a + b) mod 53`. After 1,000 steps of training, it was right on almost all the sums it had studied, and wrong on almost all the new ones. I let the training continue with the same sums. At step 12,000 it got all the new sums right.

This delayed jump is called _grokking_. I wanted to see it in a network small enough to train in seconds, and then look inside to find out what had changed. You do not need to know machine learning to follow it.

## The task

Modular addition is addition that starts again from 0 when it reaches a limit. You add the 2 numbers, divide by 53 and keep the remainder:

```
(12 + 35) mod 53 = 47
(40 + 30) mod 53 = 70 - 53 = 17
```

The hours of a clock work in the same way, with 12 instead of 53: 5 hours after 10 o'clock, it is 3 o'clock.

The network reads `a` and `b`, both from 0 to 52, and gives one of 53 answers. Nobody tells it that they are numbers, or that the task is an addition. It only sees the right answer for some pairs.

There are 53 × 53 = 2,809 sums, and I separate them into 3 groups:

- **Studied sums** (562): the network trains with them, again and again.
- **Reversed sums** (452): the studied sums in the other order. This network cannot tell `12 + 35` from `35 + 12`, so if it knows one, it knows the other.
- **New sums** (1,795): the network studies neither these sums nor their reverse. They are the real test.

The network has 6,888 _weights_: the values that the training can change. They are random at the start. In each step, the network answers some studied sums, and the training changes the weights a little to make those answers better. Everything the network learns is in its weights.

## What happens

![Percentage of sums right against the training step. The studied sums are at 96% and the reversed sums at 95% at step 1,000, while the new sums are at 0.2%. The new sums then rise to 34% at step 5,000 and 85% at step 6,000, fall back to 71% at step 8,250, and reach 100% at step 12,000.](/blog/grokking-cliff.svg)

*Figure 1. The studied sums (blue), the reversed sums (orange) and the new sums (red).*

At step 1,000 the network gets 96% of the studied sums right. If I had looked only at the blue line, I would have stopped the training there.

But it gets only 0.2% of the new sums right, and a blind guess would get about 2%. So the network has memorized the studied sums, and that does not help it with the new ones.

For the next 3,000 steps the red line hardly moves. Then it climbs: 34% at step 5,000 and 85% at step 6,000. It falls back to 71% at step 8,250, and it ends at 100%.

Figure 2 shows the same change, sum by sum:

![Three squares of 53 by 53 cells, one cell for each sum, at steps 1,000, 5,000 and 12,000. The network gets 0.2% of the new sums right in the first, 33.8% in the second, spread over the whole square, and 100% in the third.](/blog/grokking-sums.svg)

*Figure 2. Each cell is one sum. The new sums are pink when the answer is wrong and blue when it is right.*

## What the network finds

To get the new sums right, the network needs a rule. I looked for it in its weights.

Each number from 0 to 52 has 28 weights of its own, which the network uses every time it reads that number. If there were only 2, I could draw each number as a point on paper. With 28, I have to choose from which side to look. This is the side that best shows the order at the end of the training:

![The 53 numbers, placed by their weights. At step 1,000 they are scattered without order. At step 12,000 they form a circle, and each number is next to the one that is 6 larger: 0, 6, 12, 18, 24.](/blog/grokking-circle.svg)

*Figure 3. The 53 numbers, placed by their weights, at step 1,000 and at step 12,000.*

At step 1,000 I see no order. At step 12,000 the numbers form a circle.

Start at 0 and go around: 6, 12, 18, 24. Each number is 6 more than the one before. So to add 6, you move 1 place, from any number. To add 12, you move 2 places. After 48 comes 1, because 48 + 6 = 54, and 54 mod 53 is 1. The last number is 47, and after it comes 0 again, because 47 + 6 = 53, and 53 mod 53 is 0. The circle closes, and no number is left out.

That is why a circle is useful here. The same moves work for all the numbers, so they also work for the new sums.

The network uses 3 circles like this one, each with the numbers in a different order. To check that they matter, I removed parts of the weights of the numbers and tested the new sums again:

| what I kept | new sums right |
| --- | ---: |
| everything | 100% |
| only the 3 circles | 100% |
| only the largest circle | 4% |
| everything except the 3 circles | 2% |

I repeated the training 4 times, with other random weights at the start and other studied sums. The circles appeared every time: 3 of the networks ended with 3 circles, and the other with 4.

The check in the table has a limit. It shows that the network needs the circles, but I did not follow how it calculates with them. The paper by Nanda et al., in the further reading, does that for a similar network.

## Why it does not stop at memorizing

At step 1,000 the studied sums were almost all right. Why did the network continue to change?

In every step, the training also moves each weight a little towards 0. This is called **weight decay**. In this network, memorizing needs large weights, and the rule works with smaller ones. So, as long as the training continues, _weight decay_ favors the rule.

![Size of the weights and percentage of new sums right against the training step. The size rises from 6.6 to 18.0 in the first 750 steps while the network memorizes, then falls to 11.3 as the rule appears. The new sums rise from 2% to 100%.](/blog/grokking-norm.svg)

*Figure 4. The size of all the weights together (blue) and the new sums (red).*

The weights grow while the network memorizes, and they become smaller while it learns the rule.

I also trained the same network without _weight decay_. It memorized all the studied sums, and at step 12,000 it got none of the new sums right. The circles did not appear.

## What I learned

The studied sums did not tell me if the network had memorized them or had learned the rule. I could only see it with the new sums, and later in the circles.

I also learned how much this depends on the details. When I repeated the training, the jump came earlier or later, and some networks ended a little below 100%. And this is a tiny network, with a task that has one exact rule, so I would not assume that a large model behaves in the same way.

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

- [Grokking: Generalization Beyond Overfitting on Small Algorithmic Datasets](https://arxiv.org/abs/2201.02177) (Power et al., 2022) is the paper that gave _grokking_ its name.
- [Progress measures for grokking via mechanistic interpretability](https://arxiv.org/abs/2301.05217) (Nanda et al., 2023) opens a network like this one and follows the calculation inside.
- [Induction heads](/blog/induction-heads-the-jump-from-nothing-to-a-circuit/) is the companion article: another small network, and another sudden jump.
