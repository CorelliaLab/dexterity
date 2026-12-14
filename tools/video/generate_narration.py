#!/usr/bin/env python3
"""
Synthesizes calm, clear, Disney-Research-style voiceover narration segments
for the CorelliaLab Dexterity Full Deep Dive walkthrough video using Microsoft
Neural TTS (en-US-BrianNeural at -6% speaking rate) and writes exact PyAV-measured
durations into /tmp/dexterity_vo/manifest.json.

Updated for Demo 04.4 (convex exponential coaching curve + un-cheatable Unseen-Reward
Wait Pad with 0% chemotaxis falsification gate) and MVP-Full v3.2 (serotonin-gated
differential anticipation + frozen-weight Sated vs. Hungry switching).
"""
import asyncio
import json
import sys
from pathlib import Path

import av
import edge_tts

VOICE = "en-US-BrianNeural"
RATE = "-6%"

SEGMENTS = [
    # --- INTRO / TITLE ---
    (
        "seg01_intro",
        "Most modern AI learns like a student cramming for a final exam—and then never learns again. "
        "It trains offline on massive datasets or millions of cloned trials, and once deployed, its brain is frozen. "
        "In this walkthrough, we explore a different path: a single embodied organism that lives in one continuous timeline, "
        "starts completely blind, and grows organically from its first twitches to foraging, multi-trip caching, and genuine unseen-reward delayed gratification.",
    ),

    # --- CHAPTER 1: CONTINUAL LEARNING & AUTOPOIESIS ---
    (
        "seg02_continual",
        "Why continual learning? Because the physical world never holds still—motors wear down, sensors drift, and rules shift mid-stream. "
        "Offline methods sidestep this by cloning thousands of parallel simulators or copying human demonstrations, then locking the weights. "
        "A continual learner has no pause button and no clones: it must keep adapting while living one unbroken life.",
    ),
    (
        "seg03_autopoiesis",
        "That led us to autopoiesis—literally, self-making. "
        "Ordinary machines serve external goals: someone else powers them, repairs them, and writes a task score. "
        "Living organisms are different—their primary mandate is keeping themselves viable. "
        "Here, value is not handed down by a programmer. The organism burns energy just by existing, manages fast and slow fuel reserves, "
        "feels impacts as pain, and must sleep to maintain its own brain—so intelligence emerges in service of staying alive.",
    ),

    # --- CHAPTER 2: ARCHITECTURE, MECHANISM & EVOLUTION ---
    (
        "seg04_blackbox",
        "To keep our experiments honest, we enforce a strict blind boundary. "
        "The organism never sees coordinates, never hears the words food, burrow, or wait pad, and has no idea what body it inhabits. "
        "Across the boundary pass only anonymous numbers: seven unlabeled sensors, four motion signals, energy and pain—and four raw motor outputs. "
        "On day zero, it doesn't even know which wheel turns left or which wire closes its jaw.",
    ),
    (
        "seg05_mechanism",
        "So how do complex behaviors actually collect inside a blind brain? Think of four nested loops working at different speeds. "
        "At sixty times a second, a fast body layer learns how its motors move its sensors simply by wiggling and watching the feedback, backed by instant pain recoil. "
        "Above that, hunger and serotonin tune how strongly the brain weighs immediate bites versus future payoffs, while reverse memory replay traces rewards backward to the actions that caused them. "
        "Finally, built-in sleep cycles prune clutter and recycle dormant neurons—preventing the slow stiffening that normally ruins lifelong neural networks.",
    ),
    (
        "seg06_evolution",
        "Our early versions—one point zero through two point zero—built only this fast survival and habit chassis. "
        "Like a mammal running purely on brainstem and spinal reflexes, it calibrated its body and followed scents—yet stalled whenever a task required chaining two unrewarded steps together. "
        "Version three point one crossed that wall by layering a tiny planning cortex above the sixty-hertz spine. "
        "And version three point two—just sixty-three thousand parameters—adds a serotonin-gated long-horizon critic and an internal stillness clock so the organism can learn to anticipate rewards that aren't even there yet.",
    ),

    # --- CHAPTER 3: CROSS-DISCIPLINARY COACHING (EXTENDED DEEP DIVE) ---
    (
        "seg07_coach_why",
        "Even with a flexible brain, dropping a blind newborn straight into a caching puzzle fails—just like handing a toddler a calculus exam. "
        "Because we never open the brain to hardcode rules, our only lever is how we arrange the world around it. "
        "That pulled us outside computer science—into wild ethology, humane animal training, Montessori education, cognitive science, and ecology.",
    ),
    (
        "seg08_coach_animals",
        "From wild animal behavior, we borrowed physical scaffolding. "
        "Adult meerkats teach pups to hunt scorpions by giving them dead scorpions first, then live ones with the stingers removed, and finally intact prey. "
        "In Grade One, we bolt food to the floor like a feed tube so clumsy grabs can't knock it away while eating is discovered. "
        "In Grades Two and Three, the coach gently removes the held object the moment a goal is met so premature dropping isn't rewarded. "
        "And following humane animal training, pain comes strictly from bumping outer walls—mistakes and timeouts carry zero pain, because fear shuts down exploration.",
    ),
    (
        "seg09_coach_montessori",
        "From Montessori education, we borrowed isolation of difficulty. "
        "Instead of throwing five mysteries at a blind learner at once, Demo four point four isolates one skill per grade: "
        "sorting food from objects, holding steadily, carrying toward a doorway scent, dropping inside a burrow, leaving voluntarily for multi-trip relays, "
        "and finally waiting on an empty neutral pad for an unseen larger payout—each layer resting on habits that already feel automatic.",
    ),
    (
        "seg10_coach_curve",
        "From cognitive science and ecology, we tuned pace and motivation—and we caught a real flaw in our earlier versions. "
        "Earlier curricula used a logarithmic curve that jumped steeply at the start and flattened out at the end—the exact inverse of good coaching. "
        "Demo four point four fixes that with a convex exponential curve: tiny, gentle steps at the start so early reflexes consolidate with seventy-five to eighty-five percent success, accelerating steeper once the creature is fluent, mixed with easy refreshers and stretch zingers. "
        "And ecology reminds us that curiosity burns real calories: keeping reserves healthy funds experimentation.",
    ),

    # --- CHAPTER 4: LIVE DEMO 04.4 — FORAGING, HOLDING, CARRYING ---
    (
        "seg11_g1_forage",
        "Let's watch this unfold inside Demo four point four—all real, unmodified simulation footage from one continuous lifetime on version three point two. "
        "On day zero, the creature twitches blindly. Within minutes of Grade One's gentle exponential ramp, its fast body loop maps the two wheels and bilateral nostrils, "
        "steering smoothly up scent gradients and cleanly separating two actions: biting anchored amber food to eat, and gripping violet objects to pick them up.",
    ),
    (
        "seg12_g2_g3",
        "Grade Two isolates grip endurance—holding an object steadily for up to four seconds without letting go, tracked by the glowing ring until the coach removes it. "
        "Grade Three adds a doorway scent in the upper corner. Carrying slows the creature down, yet it blends both skills seamlessly: keeping its jaw closed while steering straight into the target zone.",
    ),

    # --- CHAPTER 5: BREAKING THE TWO-STEP WALL (v2.0 vs v3.2) ---
    (
        "seg13_wall_setup",
        "Grade Four exposed the two-step wall. Single-trip drops into a shrinking burrow worked reliably. "
        "But asking for a continuous two-object relay—drop object one, voluntarily leave the rewarding burrow empty-handed, and fetch object two with zero resets or outside lures—"
        "broke every earlier subcortical version. On the right, running on the exact same seed, version two point zero lingers near the burrow that just paid it, stalling across all six benchmark seeds.",
    ),
    (
        "seg14_coaching_vs_cortex",
        "Notably, clever coaching alone could bridge part of that gap: inserting Grade four point five to temporarily pay food outside the burrow taught even reactive brains to exit and relay. "
        "Yet stripping that human bridge back away revealed the real ceiling: pure habits struggle whenever step one pays zero reward solely to unlock step two.",
    ),
    (
        "seg15_v31_breakthrough",
        "On the left, our cortico-spinal architecture tackles that exact unbridged test with zero Grade four point five scaffolding. "
        "Learning cause and effect from unrewarded moves and rehearsing two steps ahead—atop its sixty-hertz spinal reflexes—it drops object one, turns straight back out, retrieves object two, and nails continuous relays autonomously.",
    ),

    # --- CHAPTER 6: GENUINE UNSEEN-REWARD DELAYED GRATIFICATION ---
    (
        "seg16_marshmallow_intro",
        "That brings us to our biggest scientific correction: testing genuine delayed gratification. "
        "In our earlier version, stacking three meals behind a transparent barrier created a stronger smell—so even a mindless scent-following reflex cheated at one hundred percent without ever truly waiting! "
        "Demo four point four eliminates that shortcut completely. Inside the wait pad, zero food exists. Only the single nearby snack emits food odor, and grabbing it triggers an empty recovery gap. "
        "A mindless scent-follower now scores zero out of one hundred and twenty—literally zero percent.",
    ),
    (
        "seg17_marshmallow_live",
        "To solve this honestly, we first coach the neutral pad alone—just like clicker training—before reintroducing the closer one-meal temptation. "
        "Watch this real unmodified run on version three point two. Nobody programmed the word wait or gave it a timer. "
        "Yet it walks right past the closer scented snack, settles calmly onto the empty neutral pad, silences its own spinal tremor as the ring fills with nothing inside—and the moment patience pays off, three fresh meals appear.",
    ),
    (
        "seg18_marshmallow_why",
        "Why did version three point one collapse to under one percent by week four while version three point two climbs over fifty percent across all six seeds? "
        "Because three point two pairs a nineteen-second differential memory horizon with real bodily serotonin. "
        "Look at the exact same frozen brain on the exact same starting layout: well-fed with high serotonin on the left, it calmly waits on the empty pad for three meals; hungry with low serotonin on the right, it darts straight for the single snack right now.",
    ),

    # --- CLOSING: HONEST BOUNDARIES & OPEN INVITATION ---
    (
        "seg19_honest",
        "Just as important are the frontiers still open. "
        "While all six version three point two seeds clear the unseen wait pad—and reach up to eight-second waits and zero-shot twelve-second probes—full twelve-second mastery within thirty-two days still remains open. "
        "Uncoached winter caching across day-long seasons also remains unsolved, and our arenas use clean two-D sensors rather than raw video. "
        "Finally, while the entire body, reflex, and habit chassis learns locally, that sixty-three-thousand-parameter cortex still uses backpropagation—which we plan to replace next with biologically local, analog-friendly learning.",
    ),
    (
        "seg20_outro",
        "Still, catching our own experimental flaws, making delayed gratification genuinely un-cheatable, and watching real anticipation emerge from body state and memory shows why open, falsifiable lab notebooks matter. "
        "Every live browser simulation, anti-cheat audit, and design note is open online—so you can run it, test it, and challenge it yourself.",
    ),
]


async def synth_one(text: str, out_mp3: Path) -> None:
    for attempt in range(5):
        try:
            comm = edge_tts.Communicate(text, voice=VOICE, rate=RATE)
            await comm.save(str(out_mp3))
            if out_mp3.exists() and out_mp3.stat().st_size > 2000:
                return
        except Exception as e:
            print(f"  retry {attempt + 1} for {out_mp3.name}: {e}", flush=True)
        await asyncio.sleep(2.0 + attempt * 1.5)
    raise RuntimeError(f"Failed to synthesize {out_mp3.name} after 5 attempts")


def measure_duration(mp3_path: Path) -> float:
    with av.open(str(mp3_path)) as c:
        st = c.streams.audio[0]
        total = sum(f.samples for f in c.decode(audio=0))
        return total / float(st.rate)


async def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/dexterity_vo")
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"voice": VOICE, "rate": RATE, "segments": []}
    total_dur = 0.0
    for sid, text in SEGMENTS:
        mp3 = out_dir / f"{sid}.mp3"
        if not (mp3.exists() and mp3.stat().st_size > 2000):
            print(f"Synthesizing {sid}...", flush=True)
            await synth_one(text, mp3)
            await asyncio.sleep(0.8)  # polite pacing
        dur = measure_duration(mp3)
        total_dur += dur
        manifest["segments"].append(
            {"id": sid, "file": str(mp3), "duration": round(dur, 3), "text": text}
        )
        print(f"  {sid}: {dur:.2f} s", flush=True)
    manifest["total_speech_sec"] = round(total_dur, 3)
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(
        f"All {len(SEGMENTS)} segments ready ({total_dur:.1f} s total speech) -> {out_dir / 'manifest.json'}",
        flush=True,
    )


if __name__ == "__main__":
    asyncio.run(main())
