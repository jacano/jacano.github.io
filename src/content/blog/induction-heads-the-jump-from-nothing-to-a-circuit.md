---
title: 'Induction heads: how a network learns to use its context'
date: '2026-12-20'
tag: 'Machine Learning'
excerpt: 'How a small network learns to use what it has just read, without changing a single weight.'
---

Tell a chatbot that your dog is called Zumbo. Ten messages later, ask for the name of your dog, and it answers "Zumbo". That name was not in its training, and nothing inside it has changed since then. So where does the answer come from?

It comes from the conversation itself. To see how a network learns to do that, I trained a small one from zero and waited for the moment when it appears. You do not need to know machine learning to follow it.

## Where an answer can come from

A network like this can take an answer from its weights or from its context.

Its _weights_ are the values that the training changes. Everything the network learns is in them, and after the training they do not change.

Its _context_ is the text that it is reading now. It is new every time.

I wanted a task where only the context helps, so I used a walk. You go for a walk in a town you do not know, and you name the things you pass. The next day you take the same walk again:

```
day 1:  tree bench bakery fountain church statue bridge school
day 2:  tree bench bakery fountain church statue bridge school
```

On day 1 you cannot know what comes next. On day 2 you can, because you have already passed it.

The network reads the 2 days as a single list, and after each word it has to answer with the next one. There are 96 different words, and every walk is a new random list, so it does not help to memorize the walks. On day 1 the network can only guess, and a blind guess is right about 1% of the time. On day 2 the answer is always in the context.

## What happens

![2 panels against words read. Above, the loss on day 1 never goes below 4.6, while the loss on day 2 falls from 4.6 to 0.4 by about 4.5 million words. Below, the attention that one head gives to the right word rises from 0.03 to 0.9 at the same time.](/blog/induction-birth.svg)

*Figure 1. Above, the loss, which measures how wrong the answers are: 4.6 is a blind guess and 0 is perfect. Below, how much one part of the network, a head, looks at the right word.*

For the first 2.5 million words, the network does little more than guess. Then the loss on day 2 falls. At the end, in walks that I keep only for testing, it gets 99.9% of day 2 right. The loss on day 1 does not improve, because nothing in the context says what comes next.

Figure 2 shows the same change, word by word:

![The answers of the network on day 2 of the walk tree, bench, bakery, fountain, church, statue, bridge, school, at 3 moments. After 2.0 million words it gets 2 of the 7 answers right, and answers greenhouse 4 times. After 2.9 million it gets 5 right. After 29.8 million it gets all 7 right. In all the test walks, it gets 6%, 50% and 99.9% right.](/blog/induction-answers.svg)

*Figure 2. The answers on day 2 of one walk. The first word is given, because nobody can know it. At the first 2 moments, this walk goes better than the average.*

## What the network finds

How would you do it by hand? You are at the `bench`. You go back to the last time you passed the `bench`, and you check what came next.

The network does something similar with _attention_: an operation that lets each word look at the earlier ones and take information from them. The parts that do it are called _heads_. This network has 6, in 3 blocks of 2, and the blocks work one after the other. The training decides which words each head looks at.

The task needs 2 of these heads:

![The walk tree, bench, bakery, on 2 days. First, the previous-word head: each word also keeps the word before it, so the bakery of day 1 keeps bench. Then, the induction head: the network is at the bench of day 2, looks for the word that keeps bench, finds the bakery of day 1, and answers bakery.](/blog/induction-steps.svg)

*Figure 3. The 2 heads, with the start of the walk.*

1. **The previous-word head**, in the first block, looks at the word before. After it, each word also keeps its previous word: the `bakery` of day 1 keeps `bench`.
2. **The _induction head_**, in the last block, looks for the word that keeps the current one. At the `bench` of day 2, it finds the `bakery` of day 1, because that one keeps `bench`. The answer is `bakery`.

Nobody programmed this. It came from the training.

The induction head uses the result of the previous-word head, so it has to be in a later block. That is why one block is not enough: with 1 block the network gets 14% of day 2 right, with 2 it gets 93%, and with 3 almost everything.

To check that these heads matter, I turned off the 6 heads, one at a time. I also changed the walks, to see if the network only counts how many words to go back:

| what I changed | day 2 right |
| --- | ---: |
| nothing | 100% |
| the previous-word head off | 9% |
| the induction head off | 0% |
| any one of the other 4 heads off | more than 80% |
| 4 random words between the 2 days | 100% |
| day 2 in another order | 3% |

With 4 words in between, the network has to go back further, and it still gets the answers right. With day 2 in another order, what came next on day 1 is no longer the answer, and it fails. So it does not count: it follows the words.

This check has a limit. It shows that the network needs these 2 heads, but I did not follow the whole calculation. The paper by Elhage et al., at the end, explains it in detail.

## What I learned

The network did not memorize any walk. It learned to use its context, and that works with walks it has never seen.

The training needed millions of words to change the weights. After that, the network uses a new walk after reading it once, and no weight changes. This is called _in-context learning_.

It is what happens with Zumbo. Researchers have found induction heads in large language models too, and they argue that these heads explain much of how those models use a conversation. For models of that size it is still a hypothesis. My network is tiny and its task is very simple, so I would not assume that a large model works in the same way.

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

- [In-context Learning and Induction Heads](https://arxiv.org/abs/2209.11895) (Olsson et al., 2022) is the paper that studies them in large models.
- [A Mathematical Framework for Transformer Circuits](https://transformer-circuits.pub/2021/framework/index.html) (Elhage et al., 2021) explains in detail how these 2 heads work together.
- [Grokking](/blog/grokking-from-memory-to-rule/) is the companion article: another small network, and another sudden jump.
