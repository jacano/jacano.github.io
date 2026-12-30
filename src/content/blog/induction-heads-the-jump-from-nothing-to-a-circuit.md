---
title: 'Induction heads: how a network learns to use its context'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'A small network learns to find the answer in what it has just read. After the training, it does that without changing a single weight.'
---

Tell a chatbot that your dog is called Zumbo. Ten messages later, ask for the name of your dog, and it answers "Zumbo". That name was not in its training, and nothing inside it has changed since then. The answer comes from the conversation itself.

I wanted to see how a network learns to do that. So I trained a small one from zero, on a task where the answer is always in what it has just read, and then I looked inside. You do not need to know machine learning to follow it.

## The same walk on 2 days

You go for a walk in a town you do not know, and you name the things you pass. The next day you take the same walk again:

```
day 1:  tree bench bakery fountain church statue bridge school
day 2:  tree bench bakery fountain church statue bridge school
```

On day 1 you cannot know what comes next. On day 2 you can, because you have already passed it.

The network reads the 2 days as a single list, and after each word it has to answer with the next one. There are 96 different words, and every walk is a new random list.

A network can take an answer from 2 sources. One is its _weights_, the values that the training changes. The other is its _context_, the text that it is reading now. Here the weights cannot hold the answer, because every walk is new. The network has to find it in the context.

## What happens

![The answers of the network on day 2 of the walk tree, bench, bakery, fountain, church, statue, bridge, school, at 3 moments. After 2.0 million words it gets 2 of the 7 answers right, and answers greenhouse 4 times. After 2.9 million it gets 5 right. After 29.8 million it gets all 7 right. In all the test walks, it gets 6%, 50% and 99.9% right.](/blog/induction-answers.svg)

*Figure 1. The answers on day 2 of one walk. The first word is given, because nobody can know it. At the first 2 moments, this walk goes better than the average of the test walks.*

I measure the training by the number of words that the network has read. For the first 2 million words, it does little more than guess. Then it changes fast: between 2.6 and 3.3 million words, it goes from 12% to 88% of day 2 right. It ends at 99.9%, in walks that it has never seen.

Day 1 does not improve, because nothing in the weights or in the context tells the network what comes next.

## What the network finds

How would you do it by hand? You are at the `bench`. You go back to the last time you passed the `bench`, and you check what came next.

The network does something similar with _attention_: an operation that lets each word look at the earlier ones and take information from them. The parts that do it are called _heads_. This network has 6, in 3 blocks of 2, and the blocks work one after the other. The training decides which words each head looks at.

Two of these heads do most of the work:

![The walk tree, bench, bakery, on 2 days. First, the previous-word head: each word also keeps the word before it, so the bakery of day 1 keeps bench. Then, the induction head: the network is at the bench of day 2, looks for the word that keeps bench, finds the bakery of day 1, and answers bakery.](/blog/induction-steps.svg)

*Figure 2. The 2 heads, with the start of the walk.*

1. **The previous-word head**, in the first block, looks at the word before. After it, each word also keeps its previous word: the `bakery` of day 1 keeps `bench`.
2. **The _induction head_**, in the last block, looks for an earlier word that keeps the current word. At the `bench` of day 2, it finds the `bakery` of day 1, because that `bakery` keeps `bench`. The answer is `bakery`.

The _induction head_ uses the result of the previous-word head, so it has to be in a later block. I also trained a network with only 1 block, and it ended at 19% of day 2 right.

Nobody programmed this. It appears during the training, at the same moment as the right answers:

![2 panels against words read. Above, the loss on day 1 never goes below 4.6, while the loss on day 2 falls from 4.6 to 0.4 by about 4.5 million words. Below, the attention that one head gives to the right word rises from 0.03 to 0.9 at the same time.](/blog/induction-birth.svg)

*Figure 3. Above, the loss, which measures how wrong the answers are: 4.6 is a blind guess and 0 is perfect. Below, how much the induction head looks at the right word.*

## Is that how the network does it?

Figure 3 shows 2 things that happen together. That is not enough to say that one causes the other, so I tried to break the explanation in 3 ways.

**Turn off the heads.** Without the previous-word head, the network gets 9% of day 2 right. Without the _induction head_, it gets 0%. If I turn off any one of the other 4 heads, it still gets more than 80%.

**Change the walk.** Perhaps the network only counts how many words to go back. I put 4 random words between the 2 days, and it still got 99.9% right. So it does not count.

**Exchange what 2 words keep.** This is the most direct test. On day 1, `bakery` keeps `bench`, and `statue` keeps `church`. I exchanged them inside the network, without changing the walk: now `bakery` keeps `church`, and `statue` keeps `bench`. If the _induction head_ uses what each word keeps, then at the `bench` of day 2 the network should answer `statue`.

I did this with 5,120 random walks, and I looked at the answers that should change:

| answer after the exchange | how often |
| --- | ---: |
| the exchanged word (`statue`) | 39% |
| the original word (`bakery`) | 9% |
| another word | 52% |

The original answer almost disappears, and the one that I predicted appears 39% of the time. By luck it would be about 1%. So the network does use what each word keeps.

But if these 2 heads were the whole explanation, the first row would be close to 100%. In about half of the cases, the network answers with some other word. So the 2 heads are necessary, but this explanation leaves something out, and I have not found what.

## What I learned

The network did not memorize any walk. It learned to use its context, and that works with walks it has never seen. The training needed millions of words to change the weights. After that, reading a new walk once is enough, and no weight changes. This is called _in-context learning_.

It is what happens with Zumbo. Researchers have found _induction heads_ in large language models too, and they argue that these heads explain much of how those models use a conversation. For models of that size it is still a hypothesis.

I also learned that a clear explanation can be right and incomplete. The first 2 tests agreed with it. Only the third one, where I had to predict a wrong answer, showed me that something was missing. And this is a tiny network with a very simple task, so I would not assume that a large model is easier to explain.

## Run it

You need the .NET SDK 11 or newer. The first build downloads a few hundred megabytes, and then the training takes about 4 minutes. At the end it prints a new walk and the answers of the network.

```
git clone https://github.com/jacano/induction-heads
cd induction-heads
make run        # the network of this article
make control    # the same network with 1 block
```

The full tables and the technical details are in the [README](https://github.com/jacano/induction-heads).

## Further reading

- [In-context Learning and Induction Heads](https://arxiv.org/abs/2209.11895) (Olsson et al., 2022) is the paper that studies _induction heads_ in large models.
- [A Mathematical Framework for Transformer Circuits](https://transformer-circuits.pub/2021/framework/index.html) (Elhage et al., 2021) explains in detail how the 2 heads of this article work together.
- [Grokking](/blog/grokking-from-memory-to-rule/) is the companion article: another small network, and another sudden jump.
