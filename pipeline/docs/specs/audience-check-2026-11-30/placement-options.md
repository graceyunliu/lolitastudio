# Demand mining: where it lives in Studio

Product designer, Nov 30, 2026. Step one of two.

## 1. The constraint

Mining happens before a project exists. All 9 tabs and the Room live inside a project, and the header never grows. The only part of Studio that exists before gate 1 is Projects > Video ideas.

## 2. Options

| Option | What Grace sees | Good | Bad |
|---|---|---|---|
| New tab in each project | A tenth tab, "Audience" | Easy to find | Too late, the project exists. More tab churn |
| New page beside Projects | A "Signals" page listing every mine | Room to grow | A second system to tend |
| On the idea card in Video ideas | The idea grows one block: what the audience asked for, and the one test | Fills the blank before gate 1. Nowhere new to go | Taller card. Needs a seat task outside a project, which is new |
| A step on "Start a project" | A window asks for a post link first | Hits the agreed trigger | Blocks starting while a pull runs. The result has nowhere to stay |
| The Room | A seat answers with a result card | Judgement as a seat task | No Room exists outside a project |
| Stay outside Studio | Hand-written signal files | Nothing to build | Nothing collected in three weeks, one test with no result |

## 3. Recommendation

**One home: the idea card in Projects > Video ideas.** A mine belongs to an idea and must end in one test stored against that idea. The diagram is blank before gate 1, and the idea list is all Studio has there.

It follows the Nov 26 direction. The pull is mechanical, so it runs on an event (Grace's yes to the cost). Coding comments is judgement, so it is a Research strategist seat task with a result card. Grace decides twice: spend, and accept the test.

**Adds:** one block on the idea card (one line and one button when closed), the usual cost-first confirm window, one result card.

**Does not add:** a tab, a header item, a page, a list of mines, or any typed field except the post link and an edit to the test.

"Start a project" is a nudge, not a home. With no audience check, it asks once: "Read a post's comments first" or "Start without".

## 4. The flow

1. Grace opens an idea, clicks "Read a post's comments" and pastes the link.
2. Studio checks on its own: was this post read before, and is credit left.
3. Studio shows the cost. Grace says yes.
4. Studio pulls the comments in the background, retries once on failure, and keeps text and like counts only, never usernames.
5. Studio hands them to the Research strategist, who groups them into themes and counts separate commenters and likes per theme.
6. A result card lands on the idea: themes that pass the evidence rule, what already exists, caveats, one proposed test with a metric.
7. Grace clicks "Use this test", "Change the test" or "Not convincing".
8. The idea now shows two lines: what the audience asked for, and the one thing to test. "Start a project" carries both over.

## 5. Wireframe

Amounts are examples. The real charge shows after the first run.

```
IDEA  [title]                        ready
Audience check: none yet
[ Read a post's comments ]

Read this post's comments?
Costs up to $1.00. $5.00 left this month.
Up to 200 comments.
[ Cancel ]  [ Yes, spend $1.00 ]

WHAT THE AUDIENCE ASKED FOR
Post: "pov: you and your bestie..."
Read Nov 30. 200 comments.
1. [theme]   31 people, 4,200 likes
2. [theme]   12 people, 900 likes
Already out there: [what comments name]
Careful: one post is a guess, not proof.
Test: [the one thing this video changes]
We will know by: [metric]
[ Use this test ] [ Change the test ] [ Not convincing ]
```

## 6. States to design

- **Nothing yet:** "Audience check: none yet."
- **Running:** "Pulling comments. You can leave this page." Then "Research strategist is reading them."
- **Done:** the result card, then the two lines.
- **Failed:** "Could not read this post: it is private or was removed. Nothing was saved." Button: "Try another post".
- **Out of credit:** "This month's credit is used up. This idea waits for next month." Button: "Raise the budget".
- **Already read:** "This post was read on Nov 12. It is not new evidence." Buttons: "Use the earlier reading", "Read it again".
- **Older than the idea's start:** greyed, dated, "Earlier reading, background only". It cannot fill the test line alone.

## 7. Not now

- No signals page, search, history list or charts across mines.
- No watching accounts, scheduled or bulk mines. One post per mine.
- No importing the old signal files. No Room outside projects.
- Not the release record or weekly numbers. Later, the learn gate writes its result under this same test line.
