---
title: 'Understand your electricity patterns over a year'
date: '2026-09-14'
tag: 'Energy'
excerpt: 'Your bill says how much electricity you used, but not when. I wrote a small tool that shows the hours behind it.'
---

The electricity bill arrives, and it is higher than you expected. You look for the reason and you find totals. Was it the oven, the heating, that week with guests? The bill does not say.

So you look for a better tariff, and the offers make you choose: one price for all day, or cheap nights and expensive evenings? You cannot answer, because you do not know when you use your electricity.

Your meter does record it, hour by hour. If you live in Spain, you can ask for that record, and this article shows how to read it.

## Not every hour costs the same

Most homes in Spain have a tariff called [2.0TD](https://www.boe.es/buscar/act.php?id=BOE-A-2020-1066). Part of what you pay is for the use of the grid, and since 2021 that part changes with the hour:

![A week of the 2.0TD tariff, hour by hour. From Monday to Friday, the peak hours are 10:00 to 14:00 and 18:00 to 22:00, the flat hours are 08:00 to 10:00, 14:00 to 18:00 and 22:00 to 24:00, and the off-peak hours are 00:00 to 08:00. Saturday and Sunday are off-peak all day.](/blog/energy-2td-week.svg)

*Figure 1. One week of the tariff. The weekend is cheap all day.*

- **Peak (P1)** is the most expensive: Monday to Friday, 10:00-14:00 and 18:00-22:00.
- **Flat (P2)** is in between: Monday to Friday, 08:00-10:00, 14:00-18:00 and 22:00-24:00.
- **Off-peak (P3)** is the cheapest: every night from 00:00 to 08:00, and the whole weekend.

National holidays with a fixed date, such as 1 May, are off-peak all day. Easter and local holidays are not. In Ceuta and Melilla the hours are a little different.

So 2 homes can use the same electricity in a month and pay different bills. The only difference can be the hours when they use it.

## Your year is already recorded

The company that sends you the bill is not the one that reads the meter. That is the _distributor_, the owner of the cables in your area. You cannot choose it, and your bill names it.

If yours is [e-distribucion](https://www.edistribucion.com/), your hourly readings are in its private area. But the website shows them in small pieces, and it is hard to see a full year that way.

So I wrote a small tool that downloads all your history and turns it into one report. You need Python 3.9 or newer:

```bash
pipx install edistribucion-client
edistribucion login --save   # one time
edistribucion                # the report
```

The report adds up your hours in the 3 periods. It also shows your use by year, month, day of the week and hour.

## Choose the tariff that fits your hours

The split between the 3 periods gives a first idea. It is only a starting point:

- **Most of it is off-peak:** look for a low off-peak price.
- **A lot of it is peak:** look for a low peak price, or for one flat price.
- **The 3 are similar:** one flat price is simpler.

Then put your numbers in a comparator, such as [luzfija.es](https://github.com/almax-es/luzfija.es), whose code is public.

There is one problem with the data. Some hours in the record are **estimated**: the distributor did not have the real reading, so it filled the gap with a guess. The report marks them, and it finds the longest period with real data only. Use that period to compare. If it is much shorter than a year, remember that you do not use the same electricity in winter and in summer.

## The part you pay with the lights off

There is another number on your bill: the **contracted power**. It is the most electricity that you can use at the same moment, and you pay for it every day, even when nobody is at home.

It is not the same as the energy. The energy, in kWh, is all the electricity that you use in the month. The power, in kW, is how much you use at one moment. An oven and a heater turned on together need more power than one after the other, even if the energy is the same.

- **Too high**, and you pay for power that you never use.
- **Too low**, and the supply cuts off when you turn on too many things.

The report gives your **maximum demanded power**, the highest that you really needed in any 15 minutes, and it lists the months when you went over the limit. Set your contracted power just above that maximum. The website does not give this figure for every month, so look first at which months are missing.

You can set 2 values. Be careful with the names, because they do not mean the same as in the energy periods. For power, P1 covers the peak and flat hours together, and P2 covers the off-peak hours.

## What I learned

The bill tells me how much I used. To compare tariffs, I also need to know when.

The hours of a full year do not choose the tariff for you, but they make the choice less of a guess. And in this case the data already existed. It was only hard to read.

## Before you change anything

The tool is free, and [its code and guide are public](https://github.com/jacano/edistribucion-client). It is not official: Endesa, the group that owns e-distribucion, does not support it, and the website can change at any time. It works only with that distributor and with the 2.0TD tariff, so check your bill first.

Use it only with your own account, and check the results before you change a tariff or a contracted power. The report is only as good as the readings behind it.

The rules of the 3 periods are in [Circular 3/2020 of the CNMC](https://www.boe.es/buscar/act.php?id=BOE-A-2020-1066), article 7. You can also see your readings yourself in the [private area](https://zonaprivada.edistribucion.com/) of e-distribucion.
