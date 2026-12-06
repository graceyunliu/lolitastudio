# Product Requirements Document

## Creative World Exploration & Opportunity Discovery Engine

**Project codename:** lolitagc (lolita generated content; formerly "World Engine")
**Version:** 0.1
**Status:** Discovery / Scaffold
**Primary constraint:** ~5 hours per month
**Primary creator:** Solo creator

---

## 1. Product Vision

Build a lightweight system that helps a solo creator transform moments of cultural, historical, emotional, and aesthetic inspiration into:

1. **Creative worlds**
2. **Visual experiments**
3. **Digital artifacts**
4. **Audience and market experiments**
5. **Structured learning about where creative energy and external demand intersect**

The system should preserve human curiosity and creative judgment.

It must **not** become an automated content factory optimized only for clicks or sales.

### Core principle

> AI generates possibilities.
> The human identifies meaning.
> The system captures learning.

---

## 2. Problem Statement

Creative inspiration currently arrives unpredictably.

For example:

```text
Article about 李清照
        ↓
Emotional resonance
        ↓
Interest in her historical world
        ↓
Visual imagination
        ↓
Ideas for digital prints
```

The problem is not a lack of ideas.

The problem is that these ideas can disappear without a structured process for:

* capturing them,
* developing them,
* experimenting with them,
* publishing them,
* and learning from audience response.

The engine creates a persistent feedback loop around creative exploration.

---

## 3. Initial Use Case

### World Seed: 李清照

**Source:** A biographical story about Li Qingzhao set against the historical backdrop of the Song Dynasty.

**Emotional resonance:** The creator is particularly interested in:

> A person remaining true to herself through extreme changes in life.

Specific themes include: selfhood, freedom, resilience, beauty, hierarchy, gender roles, defiance, loss, displacement.

**Central creative tension:**

> **Beauty under constraint.**

or:

> **Freedom inside a highly structured world.**

---

## 4. Product Goal

The goal is **not initially to maximize revenue**.

The initial goal is:

> Discover where personal creative energy, cultural specificity, visual quality, and external audience interest intersect.

Over time, this may produce: digital prints, Etsy products, visual collections, storytelling products, educational products, books, physical products, content, or other business opportunities.

The engine should not assume the final product category in advance.

---

## 5. System Architecture

```text
                    ┌──────────────────┐
                    │   WORLD SEEDS    │
                    │ Articles         │
                    │ History          │
                    │ People           │
                    │ Poetry           │
                    │ Textiles         │
                    │ Objects          │
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │ CREATIVE INTAKE  │
                    │ What moved me?   │
                    │ What did I see?  │
                    │ Why does it      │
                    │ matter?          │
                    └────────┬─────────┘
                             ▼
              ┌────────────────────────────┐
              │       WORLD MODEL          │
              │ Person                     │
              │ History                    │
              │ Emotional tension          │
              │ Aesthetic language         │
              │ Symbols / motifs           │
              └─────────────┬──────────────┘
                            ▼
              ┌────────────────────────────┐
              │   CREATIVE HYPOTHESIS      │
              │       POPULATION           │
              │ Direction A / B / C / D    │
              └─────────────┬──────────────┘
                            ▼
                    ┌──────────────────┐
                    │ AI + HUMAN       │
                    │ EXPERIMENTATION  │
                    │ Generate         │
                    │ Select           │
                    │ Refine           │
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │    ARTIFACTS     │
                    │ Prints           │
                    │ Collections      │
                    │ Images           │
                    │ Concepts         │
                    └────────┬─────────┘
                             ▼
              ┌────────────────────────────┐
              │     DISTRIBUTION TEST      │
              │ Etsy / Social / Other      │
              └─────────────┬──────────────┘
                            ▼
              ┌────────────────────────────┐
              │        SIGNALS             │
              │ Human interest, Views,     │
              │ Favorites, Sales, Comments,│
              │ Personal energy            │
              └─────────────┬──────────────┘
                            ▼
                    ┌──────────────────┐
                    │     LEARNING     │
                    │ What surprised   │
                    │ us? What deserves│
                    │ another branch?  │
                    └────────┬─────────┘
                             └──────────↺
```

---

## 6. Component 1 — World Seed Registry

A **World Seed** is anything that creates genuine curiosity (e.g. 李清照, Song Dynasty brocades, a poem, a historical object, a photograph, an article, an architectural style).

### Required fields

| Field               | Description                       |
| ------------------- | --------------------------------- |
| Seed ID             | Unique identifier                 |
| Source              | Where it came from                |
| Date discovered     | When encountered                  |
| What happened?      | Brief description                 |
| Emotional resonance | What moved the creator            |
| Visual imagination  | What appeared mentally            |
| Questions           | What the creator wants to explore |
| Status              | Captured / Active / Archived      |

---

## 7. Component 2 — World Model

A World Model converts inspiration into a structured creative space.

**Historical Layer:** Time period, Geography, Political environment, Social structure
**Human Layer:** Main person(s), Relationships, Conflict, Choices, Transformation
**Emotional Layer:** Core tension, Emotional themes, Contradictions
**Visual Layer:** Materials, Colors, Architecture, Clothing, Objects, Motifs, Landscapes

### Example

```text
WORLD: LI QINGZHAO

Historical: Song Dynasty
Human: Poet, scholar, woman navigating upheaval
Core tension: Selfhood versus social constraint
Visual language: Silk, Brocade, Ink, Celadon, Gardens, Books, Rain, Boats
Emotional language: Beauty, Loss, Freedom, Defiance, Memory
```

---

## 8. Component 3 — Creative Hypothesis Population

Do not immediately choose one interpretation. Create a **population of competing creative hypotheses**.

**H1 — Song Beauty**
Focus: Pure aesthetic beauty.
Question: Can Song visual language stand alone as contemporary decorative art?

**H2 — Private Intellectual World**
Focus: Books, poetry, collecting, objects, private spaces.
Question: What did an intellectual woman's inner world feel like?

**H3 — Freedom Inside Constraint**
Focus: Traditional systems disrupted from within.
Question: Can structured visual systems represent the experience of personal freedom?

**H4 — Beauty After Upheaval**
Focus: War, displacement, memory, loss.
Question: What happens when a refined world is broken apart?

**H5 — The Invisible Presence**
Focus: Li Qingzhao represented indirectly.
Question: Can a person be felt through the world and objects she leaves behind?

---

## 9. Component 4 — Creative Experiment Engine

Each hypothesis generates small experiments. An experiment is **not a finished product requirement** — it is a question.

### Example

```text
Experiment: Can a Song brocade pattern visually communicate
"freedom inside constraint"?

Method: Generate five visual interpretations.
Human evaluation: Select the one that feels emotionally meaningful.
Output: One or more visual artifacts.
```

### Required experiment fields

Experiment ID, Parent World, Parent Hypothesis, Question, AI tools used, Inputs/prompts, Output, Human evaluation, Next action

---

## 10. Component 5 — Artifact Registry

Artifacts are the outputs (individual print, print collection, wallpaper, visual study, product concept).

| Field           | Description             |
| --------------- | ------------------------ |
| Artifact ID     | Unique ID                |
| Parent world    | Origin                   |
| Hypothesis      | Creative direction       |
| Format          | Print, collection, etc.  |
| Time invested   | Approximate effort       |
| Personal rating | Creator judgment         |
| Published?      | Yes/No                   |
| Location        | Etsy/social/etc.         |

---

## 11. Component 6 — Signal Collection

**Internal signal** (creator evaluates): Did this excite me? Do I want to explore further? Did something surprise me? Does this feel original? Does this world have more depth?

**External signal** (market/audience): views, saves/favorites, sales, comments, shares, search behavior.

> A sale is a signal, but it is not the only signal.

---

## 12. Learning Engine

At the end of each cycle, ask "What did we learn?" — not "What won?"

* What surprised us?
* What received attention?
* What did I personally care about?
* What deserves another experiment?
* What should be abandoned?
* Did a new product opportunity appear?

```text
EXPLORE → CREATE → PUBLISH → OBSERVE → LEARN → GENERATE NEW QUESTIONS → EXPLORE AGAIN
```

---

## 13. Monthly Operating Model (Max budget: 5 hours)

**Phase 1 — Discovery (~45 min):** Capture interesting worlds, articles, people, historical moments, visual references.

**Phase 2 — World Development (~45 min):** Develop one active World Seed.

**Phase 3 — Experiments (~2 hrs):** Create a small population of experiments. Target: 3–8 creative candidates.

**Phase 4 — Artifact Production (~1 hr):** Select the strongest outputs. Prepare 1–3 publishable artifacts.

**Phase 5 — Review (~30 min):** Review previous signals. Record what was learned.

---

## 14. Linear Project Structure (recommended)

```text
LOLITAGC
├── 01 — WORLD SEEDS
├── 02 — WORLD MODELS
├── 03 — CREATIVE HYPOTHESES
├── 04 — EXPERIMENTS
├── 05 — ARTIFACTS
├── 06 — DISTRIBUTION
└── 07 — SIGNALS & LEARNING
```

**Project 1: World Seeds** — Create seed intake schema; Capture Li Qingzhao; Build future seed backlog

**Project 2: World Models** — Create World Model template; Build Li Qingzhao World Model; Identify visual language; Identify emotional tensions

**Project 3: Creative Population** — Define hypothesis template; Create first five Li Qingzhao hypotheses; Generate first experiment population

**Project 4: Artifact Pipeline** — Define artifact types; Create naming/version system; Track production time; Create publishing checklist

**Project 5: Signal & Learning** — Define internal signals; Define external signals; Create monthly review template; Create learning log

---

## 15. Success Metrics

**Primary Metric — Creative Learning Velocity:** Are we learning more about interesting creative/product spaces over time?

**Secondary — Creative:** Number of active worlds, experiments, artifacts, personal continuation interest.
**Secondary — Audience:** views, favorites, sales, repeat interest.
**Secondary — Economic (eventually):** revenue, revenue per artifact, revenue per hour invested.

> Revenue is not initially the primary optimization target.

---

## 16. Non-Goals

The system should NOT initially:

- Automatically generate hundreds of images
- Automatically upload mass listings
- Optimize solely for Etsy SEO
- Chase trends blindly
- Force every creative idea into a product
- Become a full-time business
- Require daily work

---

## 17. Future Architecture (not built yet)

```text
SOURCE SCOUT AGENT → Finds potential World Seeds
RESEARCH AGENT → Builds historical context
WORLD BUILDER → Creates structured World Models
CREATIVE DIVERGENCE AGENT → Proposes multiple hypotheses
VISUAL EXPERIMENT AGENT → Creates candidate directions
HUMAN CURATOR → Selects meaningful candidates
MARKET OBSERVER → Collects external signals
LEARNING AGENT → Identifies patterns and new questions
```

The first version should be mostly manual. You need to discover the actual workflow before automating it.

---

## 18. V0.1 Definition of Done

- [ ] One World Seed Registry exists
- [ ] Li Qingzhao is captured as the first World Seed
- [ ] One World Model is complete
- [ ] Five creative hypotheses exist
- [ ] At least five experiments are recorded
- [ ] At least one artifact is produced
- [ ] At least one artifact is published
- [ ] A monthly review template exists
- [ ] The first learning cycle is completed

---

## Final Product Principle

> The purpose of the engine is not to automate creativity.

It is to build a system that helps you notice:

> What worlds pull you in, what you can uniquely create from them, and where those creations unexpectedly connect with other people.

**Unit of evolution:** World → hypothesis → experiment → artifact → signal → learning — not the Etsy listing.
