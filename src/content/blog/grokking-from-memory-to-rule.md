---
title: 'Grokking: from memorizing to understanding'
date: '2026-10-05'
tag: 'Machine Learning'
excerpt: 'A small neural network memorizes sums modulo 53. Much later, with nothing new to study, it learns the rule.'
---

Imagine a student who memorizes every answer in the book. In class, the student looks brilliant. In the exam, with new questions, the student fails. Now imagine that the student keeps reading the same book, with nothing new in it, and some time later gets every new question right.

That is what happened to a small neural network that I trained on **modular addition**: given `a` and `b`, answer `(a + b) mod 53`. The effect is called _grokking_, and you do not need to know machine learning to follow it.

## The task: addition modulo 53

Modular addition is addition that wraps around. You add the 2 numbers, divide by 53 and keep the remainder:

```
(12 + 35) mod 53 = 47
(40 + 30) mod 53 = 70 - 53 = 17
```

A clock does the same with 12: 5 hours after 10 is 3. The network reads `a` and `b`, both from 0 to 52, and chooses one of the 53 possible answers. Nobody tells it that the inputs are numbers, or that there is an addition. It sees 53 different symbols, and which symbol is the right answer for each pair.

This is a classic task to study grokking, because each pair has exactly one right answer, and there are few enough pairs to test them all.

There are 53 × 53 = 2,809 sums. The network studies 562 of them, again and again. The others are for the exam.

The exam has to be fair. For this network, `12 + 35` and `35 + 12` are the same question, so if it studied one, it knows the other. I count only the 1,795 sums that are new in both orders.

## Brilliant in class, lost in the exam

![Accuracy against the training step. The training sums and the reversed sums reach 95% by step 1,000, while the new sums are at 0.2%. The new sums then rise to 34% at step 5,000 and 85% at step 6,000, fall back to 71% at step 8,250, and reach 100% at step 12,000.](/blog/grokking-cliff.svg)

*Figure 1. The sums it studied (blue), the same sums in the other order (orange) and the new sums (red).*

Look only at the blue line. At step 1,000, after 1,000 small corrections, the network knows 96% of the sums it studied. You could say that it has finished learning.

Now look at the red line. On the new sums it gets 0.2%, and a blind guess would get 2%. It is not lost and guessing. It is sure of its answers, and they are wrong. It has a list of answers, and it has not understood what a sum is.

For thousands of steps, almost nothing seems to happen. At step 4,000 it gets 6% of the new sums. Then the red line takes off. It reaches 85% at step 6,000, stumbles on the way, and ends at 100%.

Nobody gave it new sums. It went over the same 562, and it found the rule behind them: addition modulo 53.

## Why change what already works?

This is the strange part. The network already had the right answers. What was left to improve?

There are 2 ways to get the studied sums right: keep a list of answers, or know the rule. The list comes first because it is quick to build. But it is big, and here size has a price.

What a network knows is stored in numbers called _weights_, and this one has 6,888. In every step of the training, each weight gets a small pull towards zero. This is called **weight decay**. It works like rent: the larger the weights, the more the network pays to keep them.

A list of hundreds of separate answers needs large weights. The rule covers all of them with smaller ones. So the network builds the list, pays for it step after step, and slowly moves to the solution that costs less.

![Size of the weights and accuracy on the new sums against the training step. The size rises from 6.6 to 18.0 in the first 750 steps while the network memorizes, then falls to 11.3 as the rule appears. The accuracy on the new sums rises from 2% to 100%.](/blog/grokking-norm.svg)

*Figure 2. The size of the weights (blue) and the accuracy on the new sums (red).*

You can see the move in the figure. The weights grow while the network fills its list, and they shrink as the rule takes over.

What if there is no rent? I trained the same network without weight decay. It memorized every sum it studied, and it stayed there. At the end it got none of the new sums right.

## The idea to keep

From the outside, memorizing and understanding can look the same. Both give the right answer to a question you have studied. Only a new question tells them apart.

And here, to understand was not to store more. It was to find a simpler way to hold the same answers. The network got there because keeping the complicated way had a cost, and because the training did not stop when the results already looked perfect.

This is a tiny network in a tiny world. Another random start moves the jump, and some runs end a little below 100%. In a large model, memory and rules are mixed, and the change is much harder to see.

## Run it

You can watch the jump on your own computer. You need the .NET SDK 11 or newer. The first build downloads a few hundred megabytes, and then the training takes about 15 seconds.

```
git clone https://github.com/jacano/grokking
cd grokking
make run        # the network of this article
make control    # the same network without weight decay
```

The full tables and the technical details are in the [README](https://github.com/jacano/grokking).

## Further reading

- [Grokking: Generalization Beyond Overfitting on Small Algorithmic Datasets](https://arxiv.org/abs/2201.02177) (Power et al., 2022) is the paper that gave grokking its name.
- [Progress measures for grokking via mechanistic interpretability](https://arxiv.org/abs/2301.05217) (Nanda et al., 2023) opens a network like this one and finds the rule inside.
- [Induction heads](/blog/induction-heads-the-jump-from-nothing-to-a-circuit/) is the companion article: another small network, and another sudden jump.
