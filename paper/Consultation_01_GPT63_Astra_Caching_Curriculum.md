I think you're considerably closer to hoarding than your current results might suggest. And I would **hold off on introducing working memory until you've conducted a few more behavioral experiments.**

There's something particularly interesting about the camping behavior. It may actually be evidence that your learning mechanism is working quite well.

You've created an environment in which the burrow has historically been one of the most reliable predictors of food. Your creature may have learned an entirely reasonable strategy given its experience.

The question is whether you can change that experience so that the creature discovers a more productive strategy on its own.

I would make several changes to your curriculum.

# 1. You've accidentally skipped a primitive skill

Looking at your existing curriculum, you've taught the following sequence:

```mermaid
flowchart TD
    A[Locate object] --> B[Pick up object]
    B --> C[Maintain grip]
    C --> D[Locate burrow]
    D --> E[Transport object]
    E --> F[Release object]
    F --> G[Receive reward]
    G --> H[Environment resets]
    style H fill:#bb5555,color:#fff
```

The environment has been performing the final step of the behavior for the creature.

**The reset is effectively a prosthetic behavioral skill.**

Every time you reset the creature, you remove the opportunity for it to learn how to transition from a completed delivery into another foraging expedition.

Then, when you remove the reset, you're simultaneously asking it to discover several new behaviors:

- Disengage from a previously rewarding location.
- Reorient itself toward the outside world.
- Resume searching while empty-handed.
- Recognize another opportunity to collect something.
- Initiate an already learned behavioral sequence from an unfamiliar starting condition.

That's quite a substantial jump in difficulty.

I would introduce an entire grade dedicated to **disengagement and re-engagement**.

# 2. Grade 4.5 — The Return Journey

I would temporarily forget about getting it to make two deliveries.

Instead, teach it to leave.

There's an established behavioral teaching technique called *backward chaining*, where you teach the final portion of a behavioral sequence first, then progressively introduce earlier portions. Both forward and backward chaining have been studied extensively, with effectiveness depending on the learner and task. [pubmed.ncbi.nlm.nih.gov](https://pubmed.ncbi.nlm.nih.gov/22219530/?utm_source=chatgpt.com)

You've predominantly been using forward chaining. I would now use backward chaining to connect the end of one delivery to the beginning of the next.

## Class 4.5A — Leaving the nest

Start the creature inside the burrow, empty-handed. No objects to deliver. No complicated prerequisites.

Place an ordinary, edible food item immediately outside the burrow.

Let its existing food-seeking behavior do the work.

| Lesson | Food distance beyond burrow | Additional difficulty |
|---|---:|---|
| 1 | 0.05 units | Directly ahead |
| 2 | 0.08 units | Directly ahead |
| 3 | 0.13 units | Slight angular variation |
| 4 | 0.21 units | Random orientation |
| 5 | 0.34 units | Random orientation |
| 6 | 0.55 units | Any side of burrow |
| 7 | 0.89 units | Any side of burrow |
| 8 | 1.44 units | Wider search required |
| 9 | 2.33 units | Reduced sensory prominence |
| 10 | 3.77 units | Ordinary foraging conditions |

These are illustrative distances. I'd calibrate them against your creature's body size, sensor range and movement speed.

The important thing is that the creature physically travels to its reinforcement.

There is no reward for crossing an invisible boundary. There is simply food in the world.

## Class 4.5B — Delivery followed by departure

Now reintroduce the object.

When the creature successfully deposits an object, make a small edible reward available **outside the burrow**.

Initially, place it so close that the creature can detect it immediately after releasing the object.

```mermaid
flowchart TD
    A[Pick up object] --> B[Carry to burrow]
    B --> C[Deposit object]
    C --> D[Food becomes available outside]
    D --> E[Turn and leave burrow]
    E --> F[Find and eat food]
    F --> G[Resume exploration]
    style D fill:#387b65,color:#fff
    style E fill:#387b65,color:#fff
```

This changes the spatial relationship between the behavior and its reinforcement.

Previously, the burrow was both the destination and the feeding location. Now it is a place where something happens that makes another location worth visiting.

Gradually increase the distance between the deposit location and the reward.

I would also progressively randomize the reward's direction so that the creature doesn't simply learn a particular motor sequence.

## Class 4.5C — Bridge into the next pickup

This is where I think things get especially interesting.

Place the next carryable object near the edible reward.

Then progressively change the arrangement.

| Lesson | Arrangement |
|---|---|
| 1 | Food immediately beside the next object |
| 2 | Food slightly before the next object |
| 3 | Food slightly beyond the next object |
| 4 | Smaller food reward beside the next object |
| 5 | Next object has a more prominent sensory signature |
| 6 | Food reward occasionally omitted |
| 7 | Food reward increasingly rare |
| 8 | Only the next object remains |

Keep the environment continuous throughout this phase.

The intended result is that the sensory experience of encountering another collectible becomes associated with the opportunity for further reinforcement.

Eventually, the behavior should form a loop.

```mermaid
flowchart LR
    A[Forage] --> B[Collect]
    B --> C[Transport]
    C --> D[Deposit]
    D --> E[Depart]
    E --> A
    style E fill:#387b65,color:#fff
```

There is no explicit instruction to repeat. Repetition emerges because the end of one behavior produces the conditions under which another learned behavior is useful.

Whether that association actually develops will depend on your learning mechanism and its ability to assign credit across time.

# 3. I would change how the burrow works physically

There's another potential issue here that I think deserves attention.

**What does a successfully deposited object look and smell like to the creature?**

If depositing an object leaves it sitting on the ground, fully detectable and immediately accessible, the creature may experience several competing incentives:

- The burrow smells increasingly like food.
- The nearest collectible is the one it just deposited.
- Remaining stationary minimizes energy expenditure.
- Previous experience suggests food appears here.
- Leaving requires moving away from attractive sensory stimuli.

Camping might be the most locally rewarding behavior available.

I would experiment with making the burrow function like a physical storage mechanism.

For instance, imagine a squirrel pushing a nut into a hole.

| Object state | Physical properties |
|---|---|
| Loose | Detectable, approachable, collectible |
| Carried | Moves with the creature |
| Deposited | Settles into a recessed storage cavity |
| Stored | Reduced odor and limited accessibility |
| Retrieved | Accessible and edible again |

This can all be accomplished through environmental mechanics.

The world doesn't need to inspect the creature's neural state or communicate a goal. A recessed container can naturally block some sensory signals and prevent immediate accidental recollection.

Later, you can teach intentional retrieval.

This also introduces a useful principle.

**The environment itself can provide a form of external memory.**

A deposited object physically changes the world, and that changed world can influence subsequent behavior.

# 4. Determine whether working memory is actually necessary

A purely reactive creature could theoretically perform an unlimited number of caching trips if its current sensory observations contain enough information to select useful actions.

Consider the following hypothetical learned associations.

| Current sensory experience | Potential learned behavior |
|---|---|
| Empty mouth, collectible nearby | Approach and collect |
| Occupied mouth, burrow detectable | Approach burrow |
| Occupied mouth, inside burrow | Release |
| Empty mouth, inside burrow, collectible detectable outside | Depart |
| Empty mouth, nothing detectable | Explore |
| Hungry, accessible food nearby | Eat |

You don't have to program these rules. They're examples of associations that could emerge through experience.

None inherently requires remembering the previous delivery.

The creature's physical state and environment already encode much of its progress through the sequence.

The problem arises when two situations produce indistinguishable sensory experiences but require different behaviors. This is known as **perceptual aliasing** in reinforcement learning. [chrisman.org](https://www.chrisman.org/Lonnie/papers/chrisman.aaai92.pdf?utm_source=chatgpt.com#page=1)

For example:

| Situation | Desired behavior |
|---|---|
| Empty-handed inside burrow after depositing food | Leave and forage |
| Empty-handed inside burrow during famine | Retrieve stored food |
| Empty-handed inside burrow while exhausted | Rest |

If hunger, fatigue, food availability and environmental conditions are sufficiently distinguishable, a reactive system could learn these differences.

If they are genuinely indistinguishable, some additional source of information is necessary.

## The experiment I would run first

Take several copies of the same trained creature and expose them to the following conditions.

| Experiment | Environmental change | What it investigates |
|---|---|---|
| A | Existing setup | Baseline |
| B | Reward appears just outside burrow | Spatial reward association |
| C | Deposited objects become concealed | Sensory attraction to stored objects |
| D | Next collectible appears immediately outside | Detectability of next opportunity |
| E | Combine B, C and D | Whether the complete transition can be learned |
| F | Begin empty-handed inside the burrow without a preceding delivery | Whether delivery history affects departure |

For F, match orientation, energy, hunger, external stimuli and other physical conditions as closely as possible to the post-delivery situation.

Measure:

- Time between deposit and departure.
- Probability of leaving within a fixed period of awake time.
- Time spent empty-handed inside the burrow.
- Probability of picking up a previously deposited object.
- Probability of locating the next object after leaving.
- Successful deliveries per minute of awake time.

Run these across multiple independently trained creatures if possible.

If E produces reliable repeated deliveries, you've established that your current architecture can perform the behavior under supportive environmental conditions. You can then gradually remove those supports.

If F succeeds while the natural post-delivery condition fails, investigate what the delivery and reward events change in the creature's physiological or learning dynamics.

If everything fails, that would justify a closer examination of sensory resolution, exploration, temporal credit assignment and memory.

# 5. Separate object caching from food caching

I would treat the transition from carrying objects to carrying edible food as an entire developmental stage.

An edible object introduces a competing behavior that may already have an extremely strong reinforcement history.

Your creature has spent its entire life learning that encountering food and eating it is beneficial.

Now you're asking it to inhibit that successful behavior.

That's a significant learning problem in its own right.

## Grade 6 — Food preservation

Introduce an intermediate food type, analogous to an unopened nut or a fruit with a tough shell.

| Class | Food properties | Skill being developed |
|---|---|---|
| 6A | Familiar nonfood object | Reliable repeated transport |
| 6B | Nonfood object with faint food odor | Transport despite food-related stimuli |
| 6C | Strongly scented, sealed food | Carrying something food-like |
| 6D | Food that becomes edible after storage | Association between storage and future consumption |
| 6E | Food edible immediately or after storage | Choice between consumption and preservation |
| 6F | Ordinary food | Generalization |

The sealed food could have an entirely ecological explanation. Perhaps storing it in the burrow softens its shell, allows it to ripen, or makes it easier to consume.

Initially, storage provides a clear advantage.

Eventually, remove that artificial advantage and allow the actual ecological benefits of storage to maintain the behavior.

I would also vary the creature's natural hunger state during these lessons.

A well-fed creature discovering surplus food is a much more promising starting point for caching than a hungry creature encountering its first meal.

# 6. Teach retrieval before teaching famine

This is probably the biggest change I would make to your long-term curriculum.

For a cache to have any intrinsic value to the creature, it needs experience benefiting from a previously created cache.

Otherwise, depositing objects is simply a trick that earns trainer-provided snacks.

I would introduce retrieval as an independent skill.

## Grade 7 — Rediscovering stored resources

| Class | Environmental arrangement |
|---|---|
| 7A | Accessible food already present in burrow |
| 7B | Food partially concealed in burrow |
| 7C | Food requiring a simple physical retrieval action |
| 7D | Food stored by the creature moments earlier |
| 7E | Food stored by the creature before a longer exploration period |
| 7F | Food stored before a sleep cycle |
| 7G | Food recovered during naturally occurring scarcity |

Initially, the creature doesn't even need to have deposited the food itself.

Teach the benefit of having a stocked burrow.

Then connect that benefit to its own earlier behavior.

You want the complete ecological loop to emerge:

```mermaid
flowchart TD
    A[Food abundance] --> B[Eat until sufficiently satisfied]
    B --> C[Encounter surplus food]
    C --> D[Transport surplus to burrow]
    D --> E[Accumulate reserves]
    E --> F[Food availability decreases]
    F --> G[Hunger increases]
    G --> H[Return to burrow]
    H --> I[Retrieve stored food]
    I --> J[Restore energy]
    J --> A
    style E fill:#387b65,color:#fff
    style I fill:#387b65,color:#fff
```

At this point, the reinforcement for caching can eventually come from the creature's own metabolic processes.

That's particularly compatible with your autopoietic philosophy.

# 7. Teach delayed gratification through ecology

Passing your 16-second Marshmallow Test is an encouraging milestone. However, I would be careful about interpreting it as a generalized capacity for delayed gratification.

The creature could have learned any of several strategies:

- Approach the larger food signal.
- Wait near a familiar gate.
- Associate a particular location with greater reinforcement.
- Inhibit consumption in a specific sensory context.
- Actually trade immediate consumption against future benefits.

All can produce a successful trial.

I would build a broader family of lessons around this capability.

## Grade 8 — Intertemporal choice

| Class | Immediate opportunity | Delayed opportunity |
|---|---|---|
| 8A | One treat | Two treats after a delay |
| 8B | One treat | Two treats at a variable delay |
| 8C | One treat | Larger reward requiring physical effort |
| 8D | Eat a seed | Allow it to grow into multiple seeds |
| 8E | Eat unripe fruit | Wait for greater nutritional value |
| 8F | Eat surplus food | Preserve it for later |
| 8G | Continue foraging | Return to previously stored resources |

Importantly, sometimes the immediate reward should be the better choice.

For example:

- The creature is exceptionally hungry.
- The delayed food is unlikely to remain available.
- The delay is excessively long.
- The difference in nutritional value is negligible.
- The creature already has abundant stored reserves.

Otherwise, you may inadvertently teach unconditional waiting.

**The meta-skill you're looking for is the ability to adjust willingness to wait according to circumstances.**

That is a much more interesting achievement than maximizing waiting duration.

# 8. Introduce artificial seasons

Once storage and retrieval are independently reliable, I'd introduce predictable fluctuations in resource availability.

Start with extremely short seasons.

## Grade 9 — Abundance and scarcity

| Lesson | Abundance | Scarcity |
|---|---:|---:|
| 1 | 30 seconds | 0.5 seconds |
| 2 | 30 seconds | 1 second |
| 3 | 30 seconds | 2 seconds |
| 4 | 30 seconds | 4 seconds |
| 5 | 30 seconds | 8 seconds |
| 6 | 45 seconds | 16 seconds |
| 7 | 60 seconds | 32 seconds |
| 8 | 90 seconds | 64 seconds |
| 9 | Variable | Variable |

These are starting examples. The meaningful timescale is determined by its metabolism, collection speed and credit-assignment horizon.

During scarcity, wild food becomes less available while stored food remains accessible.

Keep a sufficient baseline of accessible nutrition to avoid dangerous deprivation during training. The benefit of having reserves can initially be convenience, reduced foraging effort or better energy stability.

Introduce naturally observable predictors of upcoming scarcity:

- Changing ambient light.
- Temperature changes.
- Diminishing food production.
- Seasonal plant coloration.
- Changes in environmental odor.
- Gradual drying of vegetation.

These predictors provide opportunities to learn anticipation without requiring the simulation to announce that a famine is coming.

Eventually, vary the relationship between the cues and resource availability.

## A particularly interesting biological experiment

In a 2007 study, researchers found that western scrub-jays preferentially cached food in locations where they had learned they would lack breakfast the following morning. They also adjusted what they stored according to which food would be unavailable. [pubmed.ncbi.nlm.nih.gov](https://pubmed.ncbi.nlm.nih.gov/17314979/?utm_source=chatgpt.com)

You could adapt that experimental design to your creature.

Give it two burrows:

- Burrow A reliably contains naturally available food after sleep.
- Burrow B reliably lacks naturally available food after sleep.

During the preceding abundance period, allow it to freely distribute surplus food.

Does it eventually store more food in Burrow B?

Then reverse their roles.

That would be a particularly compelling demonstration of adaptive caching, especially if current hunger, travel costs and immediate rewards are controlled.

# 9. Your logarithmic curriculum could be extended

I like the intuition behind your lesson spacing.

Mathematically, if difficulty follows a logarithmic relationship with lesson position,

\[
D(x)=a\ln(1+bx)
\]

then sampling equal increments of difficulty produces exponentially increasing distances along the horizontal axis:

\[
x(D)=\frac{e^{D/a}-1}{b}
\]

That gives you the close initial clustering and progressively wider spacing you're describing.

However, multidimensional behaviors introduce a complication. Difficulty can increase along many independent axes.

For caching, those axes include:

- Transport distance.
- Burrow size.
- Object attractiveness.
- Object quantity.
- Reward delay.
- Reward magnitude.
- Sensory ambiguity.
- Required number of trips.
- Hunger level.
- Environmental variability.
- Time until stored resources become useful.

I would maintain a separate progression curve for each of these.

When introducing a new behavioral requirement, temporarily make the other dimensions easier.

For example:

| Lesson | Burrow size | Distance | Deliveries | External reward |
|---|---:|---:|---:|---:|
| 1 | 2×2 | 4 | 1 | 100% |
| 2 | 1×1 | 4 | 1 | 100% |
| 3 | 4×4 | 0.5 | 2 | 100% |
| 4 | 4×4 | 1 | 2 | 100% |
| 5 | 2×2 | 1 | 2 | 100% |
| 6 | 2×2 | 2 | 2 | 100% |
| 7 | 2×2 | 2 | 2 | 75% |
| 8 | 2×2 | 2 | 2 | 50% |

Reward percentages here refer to the probability of supplemental trainer reinforcement after a valid delivery. The actual stored resource remains available for subsequent use.

Notice how dramatically the spatial difficulty decreases when the second delivery is introduced.

You're allowing previously acquired skills to become easier while the creature discovers how to combine them.

## A subtle problem with the 75% mastery threshold

Suppose each independent behavioral component succeeds 75% of the time.

| Required consecutive successes | Overall probability |
|---|---:|
| 1 | 75.0% |
| 2 | 56.3% |
| 3 | 42.2% |
| 4 | 31.6% |
| 5 | 23.7% |
| 6 | 17.8% |
| 8 | 10.0% |
| 10 | 5.6% |

Real behavioral components won't necessarily be independent, but the compounding problem is important.

Even if one complete delivery succeeds 75% of the time, two consecutive deliveries may only succeed 56% of the time **before accounting for the newly introduced departure behavior**.

If departure succeeds 30% of the time, you're down to approximately 17%.

That can make a curriculum appear to have hit an architectural ceiling.

I would retain your 70–85% range as a working target for introducing new challenges, while separately measuring the reliability of established component skills under varied conditions. I wouldn't assume that exceeding 85% inherently causes overtraining. Generalization to unfamiliar conditions is a better test of that concern.

# 10. If you eventually introduce memory, start with something biologically modest

I wouldn't jump straight to an explicit to-do list, symbolic goals, planning system or large recurrent network.

Given your design philosophy, I'd be very interested in experimenting with **short-lived sensory traces**.

Imagine that sensory neurons do not return immediately to baseline after stimulation.

Instead, they retain a decaying activation.

\[
m_t=e^{-\Delta t/\tau}m_{t-1}
+(1-e^{-\Delta t/\tau})s_t
\]

Where:

- \(s_t\) is current sensory stimulation.
- \(m_t\) is the lingering sensory trace.
- \(\tau\) determines the persistence of that trace.
- \(\Delta t\) is the simulation timestep.

You could provide several generic timescales.

| Trace | Example persistence |
|---|---:|
| Very short | 0.1 seconds |
| Short | 0.5 seconds |
| Medium | 2 seconds |
| Long | 8 seconds |
| Extended | 32 seconds |

Apply this generically to sensory or neural activity, without specifying which experiences matter.

The creature could potentially learn associations involving:

- A recently occupied mouth that is now empty.
- A food odor that has just disappeared.
- A recently encountered object.
- A location recently visited.
- An increasing or decreasing odor concentration.
- A recently experienced reward.

Nothing in the architecture explicitly represents *I have completed a delivery*.

The creature must discover the usefulness of those temporal relationships itself.

You might even already have some functional memory through your stress, curiosity, hunger and energy chemicals, depending on their dynamics.

### One important distinction

There are two separate temporal problems to investigate.

| Problem | Question |
|---|---|
| Working memory | Can the creature use information about a previous experience to determine what to do now? |
| Temporal credit assignment | Can a reward received now strengthen the behavior that contributed to it several seconds ago? |

Your caching problem could be predominantly the second.

If your learning mechanism only reinforces neural activity occurring within a very short interval before receiving food, the creature may have no effective way to associate depositing a resource with eating it much later.

In that case, adding working memory alone may accomplish very little.

A generic decaying synaptic eligibility trace would be worth investigating separately. It would allow recently active connections to remain eligible for modification when reinforcement arrives, without the environment identifying which actions deserve credit.

# 11. A note about your no-punishment philosophy

I appreciate the care you're taking here.

One technical distinction worth considering from behavioral science is that removing access to a desirable stimulus can function as *negative punishment*, even when no numerically negative reward is issued. A timeout can operate this way if it reduces the preceding behavior.

Similarly, an agent that predicts a reward and receives nothing may experience a negative prediction error internally, depending on its learning implementation.

Neither observation establishes that your simulated creature experiences suffering. There is no established basis for inferring subjective experience from these behaviors alone.

If minimizing potentially aversive conditions is a design priority, I would favor:

- Continuous opportunities to explore.
- Naturally occurring consequences.
- Maintaining safe metabolic reserves.
- Reinforcing alternative productive behaviors.
- Making unsuccessful attempts inexpensive.
- Avoiding prolonged isolation or deprivation.

Your proposed ecological approach lends itself quite well to this.

---

# My proposed complete curriculum

| Grade | Subject | Developmental achievement |
|---|---|---|
| 1 | Sensorimotor discrimination | Distinguish eating and grabbing |
| 2 | Object retention | Maintain possession |
| 3 | Directed transport | Carry something to a destination |
| 4 | Intentional release | Deposit an object appropriately |
| **4.5** | **Disengagement** | **Leave a completed task and resume searching** |
| 5 | Repeated collection | Sustain multiple continuous trips |
| 6 | Food preservation | Carry edible resources without consuming them |
| 7 | Resource retrieval | Benefit from previously stored resources |
| 8 | Intertemporal choice | Adapt immediate consumption to future opportunities |
| 9 | Seasonal adaptation | Use reserves during scarcity |
| 10 | Anticipatory caching | Store resources in response to predictors of scarcity |
| 11 | Adaptive hoarding | Adjust reserve quantity to expected future needs |
| 12 | Generalization | Apply these skills in unfamiliar ecosystems |

I'd run your existing Marshmallow Test as a parallel class during several of these grades, periodically testing whether its lessons transfer to other contexts.

---

## What I find most exciting about your project

There's a fundamental distinction between teaching a creature to perform a caching routine and creating the conditions under which a creature **discovers the utility of caching**.

The latter opens up considerably more interesting possibilities.

Imagine eventually observing your creature:

- Storing fewer resources when food is dependable.
- Increasing collection when environmental conditions begin deteriorating.
- Eating immediately when its reserves are critically low.
- Preserving surplus when it is already satisfied.
- Abandoning a cache that has become unreliable.
- Stopping collection when sufficient reserves have accumulated.
- Resuming collection when those reserves are depleted.

You wouldn't necessarily have to teach any of those individually.

They could emerge from the interaction between learned primitive skills, physiological regulation and environmental dynamics, provided the learning architecture can represent and reinforce the relevant relationships.

**My immediate recommendation is to implement Grade 4.5 before changing anything about the brain.** Move the reinforcement outside the burrow, teach departure independently, conceal successfully deposited objects, and gradually connect departure to another collection opportunity.

I would be particularly interested in seeing how your neural plasticity mechanism works, how long reinforcement remains capable of influencing previous neural activity, and exactly what sensory information the creature receives from its mouth and the burrow.

Those three details would help distinguish a curriculum bottleneck from a fundamental architectural limitation.