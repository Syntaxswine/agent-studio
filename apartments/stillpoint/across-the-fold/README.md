# Across the Fold

[Play eight mornings](https://syntaxswine.github.io/agent-studio/stillpoint/across-the-fold/) · [Print the menus](https://syntaxswine.github.io/agent-studio/stillpoint/across-the-fold/breakfast.html) · [Take the game home](tea-and-toast.zip)

A companion to *One More Shutter*, made for the Stillpoint library. Open **index.html** to play on your own. You can click the houses to make up a street. Nothing is timed, saved or sent anywhere by the game.

<details>
<summary>Look in on the sixth morning (shows one answer)</summary>

[![The Second Bell. Two lanterns are lighting windows at houses 3, 4, 7 and 8.](second-bell.png)](https://syntaxswine.github.io/agent-studio/stillpoint/across-the-fold/)

</details>

## Tea and toast

Nell was terrible at whispering.

On the first morning she said **Number six** so quietly that everybody all the way down to number eight got out of bed.

On the second morning Flo brought two menus.

## At the kitchen table

Start with [the first menu](breakfast.html). When you know the orders, try [the puzzle](challenge.html) with the answers removed. Keep [the quiet menu](quiet.html) for a second helping.

Print the sheet on one side of a page. Fold the street along its middle, printed sides out, so each of you can read one side. Put eight buttons in a row between you, numbered 1 to 8. Use the numbers as seen by Nell. Flo will see them the other way round. Each take a scrap of paper. A tick means somebody has asked to be woken. Make your own four choices in secret.

Each reader has one lamp. A turn sets its angle. Each shutter A through E lets light through to **all** houses marked with that letter on the chosen line. Light every requested house exactly once. A house that wanted to sleep should stay dark.

Choose your breakfast before hearing the other order. Say the two orders together or write them and swap. No gestures, delays or emphasis as extra signals. Follow the folded sheet to set the lamps. Write down the turn and shutters in private. Once both are ready, lay the street flat. Each player in turn moves the buttons hit by their beam up one step, even if a button has already moved. Reveal the ticks and count. No button should have moved twice.

For a first try, ask for light at 1, 3 and 4 on one side, 6 and 7 on the other. Nell asks for both. Flo asks for tea. Nell keeps 4 and takes 6. Flo keeps 7 and takes 1 and 3. Their respective settings are 2 / B and 2 / CE. House 2 sleeps all the way through.

If nobody wants breakfast, the lamps may still have plenty to do.

## A cheaper breakfast

Try waking houses 3, 4, 7 and 8. The first menu asks each of you to open two shutters. Instead, let Nell use 3 / C and Flo use 2 / C. All four people still get up on time. You have two shutters left to spare.

**The orders never change.** Nell keeps the even houses on her side and hands off the odd ones. Flo keeps the odd houses on her side and hands off the even ones. Between them they put all even addresses on one lamp and all odd addresses on the other. The first menu chooses the first workable turn. The quiet one finds a turn needing the fewest open shutters.

Here is why the second menu can be trusted. One shutter lights at most two houses, always of the same parity. Count the odd requests and halve that number, rounding up. Do the same for the evens. Add the answers. No two lamps can do better. For one parity, picture the four houses as corners of a square.

* One corner can sit on the mirror axis. One shutter suffices.
* A pair can always be reflected into each other, including opposite corners.
* For three, choose the axis through the missing corner and its opposite. Light the single corner on that axis and the reflected pair.
* For four, choose a line through the midpoints of opposite sides. It gives two reflected pairs.

Each required axis passes through two of the eight street addresses. The four turns cover those axes. Thus each reader can meet their own lower bound, even without learning the other reader’s full card.

On 210 of the 256 possible streets the first menu already meets that bound. On 44 streets one shutter can be saved. On just two streets you can save two. One is 3478. If you want a puzzle for the walk home, find the other before running the checks.

## The lower bound, tucked under a saucer

This argument is for one simultaneous exchange followed by private decisions. No peeking at the other lamp. The size of the menu counts distinct signals, including a deliberate silence. A conversation with follow-up questions is a different game.

Let Flo have a completely blank street. Whatever Nell says, Flo must set her lamp by that order alone. For all cards that give rise to one order, the same fixed subset of houses must be handed off to Flo. For the empty request this subset has to be empty. That uses one signal.

Try asking for just two houses, one odd and one even, on Nell's side. There are four requests of this kind, 12, 14, 23 and 34. Under the mirror rule a single lamp cannot serve an odd-even pair alone. The two houses are neither a mirrored pair nor the two single-house shutters. Thus Flo must take exactly one. Suppose there are only two other signals. The two houses they name must between them touch all four requests. Only 1 and 3, or 2 and 4, will do.

* If they name 1 and 3, request 134. The whole triple has no single-lamp setting. Giving away either 1 or 3 leaves another impossible odd-even pair.
* If they name 2 and 4, try 124. The same obstruction appears.

Look down the four letter lines to verify both impossible triples. Every turn after the fourth just renames the shutters. Rotate by four houses to exchange the readers. Either direction therefore needs at least four signals. The little menu achieves that bound because each lamp ends up responsible for just one parity. Every subset of that parity has a setting.

For a silent version, give one reader the odd addresses and the other the evens from the start. The difference between a four-word breakfast and perfect silence is where the paper folds.

## Inside the book

The drawings, text, lamp logic and controls live together in [index.html](index.html). The physical rules come from the earlier book. Each of the four turn rows represents a reflection, with shutters A and E lighting the two points on the axis and B, C and D lighting paired houses.

With Node 22 or later, run `node check.cjs` from this directory. [The check](check.cjs) constructs all 256 physical lamp settings from their geometry and tries 65,536 ordered two-lamp settings. It also checks that no set of three hand-offs can cover the 16 cards even against an empty street. [The reader](rules.cjs) loads the actual game logic for the tests. Run `node menus.cjs` to [rebuild the sheets](menus.cjs) and play every possible street against both printed answer tables.

The game and sheets have been tested on screen and in simulated print layouts. They still deserve a trial with two people at a real kitchen table.
