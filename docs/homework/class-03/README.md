# Class 03 homework: from software to a product people love

Team Anomaly, project Shetu. The homework has five items. This folder is our answer, committed to the team repository (the course says one repo per team, and this is ours). The team presents this as a presentation on **Sunday 20 December 2026**, with a project update the same day (see [6-presentation.md](6-presentation.md)), so everything must be merged by Saturday 19 December.

## Who does what

Each person owns one part, works on their own branch (`feature/class-03-<name>`) and opens their own pull request, so no two people edit the same file. Another member reviews every pull request, as always.

| Who | Owns | What to do |
|---|---|---|
| Tonni | Item 4, the screens | Draw the main screens and the navigation (paper, Figma or any tool) following the Congress layout, and add the images to [4-modules-and-screens.md](4-modules-and-screens.md). Mark the core flow on them and the exact places where AI fits. Fix anything in the file that does not match your drawings. **Also:** interview 1, a manager or head who covered for someone |
| Mahadi | Item 3, boxes 5 and 6 | Read all of [3-product-canvas.md](3-product-canvas.md), then rewrite boxes 5 (features) and 6 (where AI helps) in your own words from what the gateway really does today and what is planned. Check the "Where AI fits" table in item 4 against it. **Also:** interview 2, someone who took a long leave and came back, or someone close to them (ask about the work, never the reason) |
| Nazha | Item 1, the teardown | Open a real pull request on GitHub and check every row of [1-teardown-github-pull-request.md](1-teardown-github-pull-request.md) against the screen. Fix what is wrong, add one or two screenshots, and write what happens in the loading, empty, blocked and error states for lens 5. **Also:** interview 3, someone from HR or an administrator who plans leave |
| Maruf | Items 3 (boxes 1 to 4, 7, 8), 5 and the submission | Write boxes 1 to 4, 7 and 8 of the canvas after Mahadi's pull request is merged. Confirm the payments decision in [5-payments.md](5-payments.md). After the three interviews are in, change the canvas and the screens to match what people said. Check that everything is merged and that all four members see it |

Rules for everyone:
- Interviews are real conversations. Do not write notes for a conversation that did not happen. Never ask why someone was on leave, and never write it down. Each interview has its own file in [interviews/](interviews/).
- Add a worklog note in `docs/worklog/` and, if you used an AI tool, one row at the bottom of `AI-USAGE.md`.
- Read the other four parts before you start, so the work fits together.

## The five items

| Item | File | Status |
|---|---|---|
| 1. Tear down one app we use every day | [1-teardown-github-pull-request.md](1-teardown-github-pull-request.md) | Draft. Nazha checks it against the live screen and adds screenshots |
| 2. Talk to three potential users | [2-user-interviews.md](2-user-interviews.md) | **Not done.** Questions and note sheets are ready. Tonni, Mahadi and Nazha each do one |
| 3. Fill in the product canvas | [3-product-canvas.md](3-product-canvas.md) | Draft. Every box is a hypothesis until the interviews are done |
| 4. Sketch modules and main screens | [4-modules-and-screens.md](4-modules-and-screens.md) | Draft, with screenshots of the real app (17 December). Tonni can add her own drawings. Four tabs: Map, Cover, Hold, Fit (decision 35, proposed) |
| 5. Decide on payments, then push to GitHub | [5-payments.md](5-payments.md) | Decided: no payments in the lab build |
| Presentation, Sunday 20 December | [6-presentation.md](6-presentation.md) | Plan written, and a first draft deck is in `presentation/`. The interview slides are placeholders until the interviews are done |

## Order

1. Everyone starts together: Tonni, Mahadi, Nazha do their interviews and their own part. Maruf merges this first pull request so the files exist.
2. Mahadi's canvas pull request is merged before Maruf edits the other boxes.
3. After the interviews, Maruf updates the canvas and the screens, and everyone reads the final version.
