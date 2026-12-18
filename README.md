# Windvotes

<https://jakewins.github.io/windvotes/>

> [!NOTE]
> This README is written by a human (me, Jake!). Nearly everything else in this repo is built by Claude Code agent teams under my supervision. For transparency, you can follow the work the agents have done in [JOURNAL.md](JOURNAL.md), and the tasks I've given them in [TASK.md](TASK.md).

This is a model of an alternative universe: _What would have happened to electricity prices in SE4 and SE3 if we hadn't denied nearly every wind park project Swedish entrepreneurs wanted to build?_

## Background

> [!NOTE]
> The details of how the model works are in this repo. It contains the complete model and source data, so you can inspect it, tweak it, and criticize it. If you find a real error, open a ticket and I'm happy to discuss!

The electricity price in Europe is set by a public, well-documented algorithm called _Euphemia_. 
Energy suppliers say what price they are willing to sell at, and energy retailers say what they are willing to pay, and the algorithm finds where those two supply and demand curves meet, which becomes the electricity price. 

Different energy sources cost different things. Natural gas is expensive right now because of the Russian invasion of Ukraine and the American war with Iran, so gas turbine operators need to ask a lot for each kWh they produce. 
Wind turbines use no fuel, so they are willing to sell at nearly any price. Solar is similar to wind (but makes little difference here since there's so little sun). Nuclear plants land somewhere in between, and so on. 

This makes a sort of "ladder" - if demand is very low, it will be served just by the cheap producers, like wind, solar and hydro, and the price will be very low. 
But if there aren't enough producers to meet the demands the energy retailers sent in, then more expensive producers get their "bids filled", and the price moves up to pay what those producers ask.

Things get a bit more complex once you involve "Bidding Zones", what the media calls price areas. If you're interested in how we model that, ask your agent to explain the model from the code. 

## Model

Our model is kind of simple:

- We estimate the actual "bid ladder" for each quarter hour in Q4 2026
- We look at the weather for that quarter hour and calculate how much wind would have been produced by the rejected wind parks 
- We edit the "bid ladder" so it includes that "what if" wind production
- We run a "micro euphemia" to find what the price would have been

Again, for details, see the model itself, it's right here in the repo.

## How do I know this is correct?

Well, as they say, the best way to get the right answer on the internet is to publish the wrong answer. 
I think the *idea* of this model is correct, but there may very well be bugs or data errors; I encourage you to look for them and report them as issues to the repo. 

The model is, so far, *only* machine audited - eg. several "adversarial" teams of agents have been tasked with trying to find modelling errors, bad input data, bugs and incorrect outputs. 
