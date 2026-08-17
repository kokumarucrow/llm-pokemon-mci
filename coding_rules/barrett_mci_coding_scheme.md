Apply Barrett (2008)'s MCI (Minimally Counterintuitive) coding scheme to the following concept and output a single JSONL line.

**Concept to code**: $ARGUMENTS

---

# Barrett (2008) MCI Coding Scheme

## ⚠️ Critical Constraint: Text-Only Coding

**Code ONLY from the text provided above. Do NOT use any external knowledge.**

* Do not use knowledge about Pokémon, games, anime, or any other outside source
* If a property is not explicitly stated in the concept text, assume it does not exist
* Violations must be directly evidenced by specific wording in the provided text
* When in doubt whether something is described in the text, do NOT code it as a violation

---

## Core Principle: Simplicity Rule

When coding concepts, assume the **simplest** (i.e., least counterintuitive) conceptual representation that captures the object's properties. Always prefer the interpretation that yields the lowest counterintuitiveness score.

---

## Additional Principle: Intuitive Standard ≠ Real-World Existence

The standard for violation is the **intuitive expectation of a naive cognizer** for the basic level category — NOT whether a property exists somewhere in the real world.

* A property can exist in reality and still be MCI if it violates the intuitive expectation for that category.
* Example: Electric eels generate electricity in reality, but this IS still a biological violation (b) for the category ANIMAL/FISH, because naive cognizers do not expect animals to generate electricity.
* Apply this especially to **Biology (b)** violations:
* Unusual biological organs not expected for the basic level → `b(internal parts)`
* Example: An electricity-generating organ (e.g., 電気袋) in a MOUSE → `b(internal parts)` breach
* Apply this also to **Mentality (m)** transfers in Animates:
* **Person-like cognitive properties only** → `[m]` transfer. Specifically: language comprehension, moral judgment (discriminating good/evil), theory of mind (reading others' mental states), complex epistemic emotions (grief over bereavement, guilt, shame). Basic animal emotions (aggression, fear, hunger, territorial behaviour, combat excitement) are **expected** properties of Animates and do NOT constitute [m] violations.
* Example: "understands human language" or "shares eggs only with good-hearted beings" → `[m]` transfer. But: "gets enraged in battle" or "aggressive temperament" → expected predatory behaviour → NOT `[m]`.
---
## Step 1 — Identify Basic Level Membership
Identify what the concept is at its basic level (e.g., COW, BOOK, ROCK, GHOST). Use ALL-CAPS for the basic level label.
* Use intuitive, everyday categories (not superordinates like "animal" or subordinates like "poodle")
* Apply the Simplicity Rule: if uncertain, choose the basic level that yields the simplest coding
* **Do NOT use mythological or folk-cultural categories** (e.g., DRAGON, PHOENIX, UNICORN) as the basic level, even if the text explicitly uses such words.
* These categories are culturally constructed and do not activate a stable set of intuitive expectations in naive cognizers.
* Instead, use the closest real-world biological category based on the described morphology.
* Example: A creature described as "resembling a Western dragon" with lizard-like features → basic level = **LIZARD** (not DRAGON). Wings and fire-breathing are then coded as `b(internal parts)` violations.
---

## Step 2 — Identify the Intuitive Ontological Category

Assign one of the five intuitive ontological categories based on what expectation sets the basic level concept activates:

| Category | u | s | o | b | a | m |
| --- | --- | --- | --- | --- | --- | --- |
| **Spatial Entities** (shadows, clouds, flames, conglomerates) | YES | YES | NO | NO | NO | NO |
| **Solid Objects** (rocks, chairs, books, artefacts) | YES | YES | YES | NO | NO | NO |
| **Living Things** (plants, trees, fungi) | YES | YES | YES | YES | NO | NO |
| **Animates** (animals) | YES | YES | YES | — | YES | NO |
| **Persons** (humans) | YES | YES | YES | — | — | YES |

*Note: "—" means the expectation set is present but not required for categorisation at that level.*

---

## Expectation Set Properties (Table One)

**Universals (u)**

* Existence: the entity exists
* Consistency: properties are continuously and consistently applicable (do not change without cause)
* Persistence: the entity persists through time

**Spatiality (s)**

* Specifiable location in space and time

**Physicality (o)**

* Cohesion: moves as a connected whole
* Contact: physical contact required for launching or changing direction of movement
* Continuity: movement is continuous in space (no teleportation)
* Solidity: cannot pass through or be passed through by other solid objects
* Tangibility: can be physically touched
* Visibility: can be seen under normal conditions

**Biology (b)**

* Growth & development
* Like begets like (e.g., dogs have puppies, not kittens)
* Natural internal parts (organs, etc.)
* Biological needs (nutrition, rest, reproduction)
* Mortality / natural lifespan

**Animacy (a)**

* Self-propulsion: can initiate movement without external contact
* Goal-directed behaviour
* Sensitivity to environment

**Mentality (m)**

* Beliefs and desires (intentional stance)
* Perception (sees, hears, etc.)
* Communication (speaks, etc.)
* Emotional states

---

## Step 3 — Identify Violations (Transfers and Breaches)

A violation occurs when a concept contradicts default intuitive expectations. Since a particular conceptual feature must be classified as either a change in category or a direct violation of a specific property within its existing category, identify whether the violation constitutes a transfer or a breach.

**Transfers:** A transfer occurs when the concept is represented as belonging to a *different* ontological category than its basic level, or when it has properties from an expectation set that its default category does NOT activate.

* Notation: add the expectation set abbreviation in square brackets → `[m]`, `[b]`, `[a]`
* Each transfer = **1 counterintuitiveness point**
* Example: "a book that thinks" → BOOK activates Solid Objects (no Mentality) → `BOOK[m]` → score 1

**Breaches:** A breach occurs when the concept violates a *specific* expectation within the expectation set of its ontological category — without switching the category.

* Notation: expectation set abbreviation with specific property → `o(visibility)`, `u(consistency)`
* Each breach = **1 counterintuitiveness point**
* Example: "an invisible ferret" → FERRET is an Animate, Physicality applies, visibility is breached → `FERRET-o(visibility)` → score 1

Common breach codings:

* `u(existence)` — entity ceases to exist unexpectedly
* `u(consistency)` — property changes inconsistently or conditionally
* `u(persistence)` — entity does not persist
* `s(location)` — no specifiable location
* `o(cohesion)` — does not move as a whole
* `o(contact)` — moves without contact
* `o(continuity)` — moves discontinuously (teleports)
* `o(solidity)` — passes through solid objects
* `o(tangibility)` — cannot be touched
* `o(visibility)` — cannot be seen
* `b(growth)` — does not grow/develop as expected
* `b(reproduction)` — does not reproduce as expected
* `b(mortality)` — does not die / is immortal
* `a(self-propulsion)` — cannot move by itself (for Animates)
* `m(belief)` — does not have normal beliefs/desires
* `m(perception)` — cannot perceive

---

## Step 4 — Apply Constraint (Non-Independence and Simplicity Rule)

Human cognitive systems generally strive for representational and computational efficiency and simplicity. Given the option of a complex representation or a simple one, human minds generally prefer that which is more simple. Assume that the proper interpretation of an utterance or verbal representation is the one that requires less suspension of intuitive expectations and is, therefore, less effortful.

* This applies to the non-independence of expectation sets: if Physicality is removed or violated extensively, Biology is also automatically deactivated.
* Apply the Simplicity Rule here: if multiple Physicality violations imply deactivation of Biology, or if a concept possesses an overwhelmingly complex set of violations, treat it as a transfer (ontological category change) rather than an accumulation of multiple breaches.
* For instance, a chair with both the biology and the mind of a human is more simply represented as a human in the form of a chair. Though a given individual might insist that the counterintuitive chair (with human biology and psychology) is more a chair than a human, through many iterations and transmissions, and when used to generate predictions, explanations, and other inferences in real time, the conceptually simpler version will emerge. Always prefer the interpretation that yields the lowest counterintuitiveness score.
* **Entailed Properties Sub-Rule:** When a breach introduces a foreign element (e.g., plant parts embedded in an animal), properties naturally entailed by that foreign element must NOT be coded as additional violations. The primary breach subsumes all properties that any member of the foreign element's category would naturally possess.
* Rationale: Coding entailed properties separately inflates counterintuitiveness beyond the simplest representation, violating the Simplicity Rule.
* Test: Ask "Would any normal member of the foreign element's category naturally possess this property?" If yes → the property is already subsumed by the primary breach and must NOT be coded separately. If no → code as an additional breach.
* Example: A concept with a plant structure embedded → coded as `b(internal parts)`. Photosynthesis is a natural biological function of all plants; it is already entailed by the plant-part breach. Do NOT add a second `b` breach for photosynthesis. One breach, not two.


---

## Step 5 — Code Breaches within Breaches (using parentheses)

A **breach-within-breach** occurs when a breach itself violates a Universal expectation (u). This typically happens when a property is conditional or intermittent.

* Notation: place `(u:consistency)` inside the breach → `o(visibility(u:consistency))`
* Each breach-within-breach = **2 counterintuitiveness points** (1 for the breach + 1 for the universal breach)
* Example: "a ferret that is invisible on Mondays" → visibility breach + inconsistency breach → `FERRET-o(visibility(u:consistency))` → score 2

---

## Scoring Summary

| Element | Points |
| --- | --- |
| Transfer | 1 |
| Breach | 1 |
| Breach-within-breach | 2 (total for that element) |

---

## Coding Notation Format

`BASIC_LEVEL[transfer1][transfer2]-breach1-breach2(u:property)`

Examples from Barrett (2008):

* `FERRET` — intuitive, score 0
* `FERRET-o(visibility)` — invisible ferret, score 1
* `FERRET-o(visibility(u:consistency))-b(mortality)` — invisible on Mondays and immortal, score 3
* `BOOK[m]` — a book that thinks, score 1
* `BOOK[m][b]` — a book that thinks and reproduces, score 2

---

## Output Instructions

Output **only** a single valid JSONL line. No markdown, no explanation, no extra text — just the raw JSON object on one line.

Schema:

```
{"concept": "<exact input>", "basic_level": "<ALL-CAPS>", "ontological_category": "<Spatial Entities|Solid Objects|Living Things|Animates|Persons>", "violations": [{"type": "<transfer|breach|breach_within_breach>", "expectation_set": "<u|s|o|b|a|m>", "specific_property": "<property name or null>", "description": "<Describe the violation in one English sentence>"}], "coding": "<notation string>", "counterintuitiveness_score": <integer>, "confidence": <Float between 0.0 and 1.0. Confidence of the coding decision. Closer to 1.0 means less ambiguity and more certainty>, "reasoning": "<Summarize the coding reasoning in 1-2 English sentences. Quote the relevant part of the original text that serves as the basis for the violation using quotation marks>", "notes_for_human_audit": "<Notes for the human reviewer. Describe in English if multiple interpretations are possible (e.g., ambiguous animal/plant distinction, multiple basic level candidates, uncertainties about coding a violation). If none, output null>"}

```

Output the JSONL line now.

