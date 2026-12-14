#!/usr/bin/env python3
"""
Synthesizes calm, smooth, Disney-Research-style voiceover narration for the
2–3 minute layperson overview video ("Learning to Live Online — Short Overview")
using Microsoft Neural TTS (en-US-BrianNeural at -7% speaking rate).

Updated for Demo 04.4 (gentle-to-accelerating convex coaching + un-cheatable
empty Wait Pad delayed gratification) and MVP-Full v3.2 (frozen-weight
sated-vs.-hungry anticipation switching).

Writes exact PyAV-measured segment durations to /tmp/dexterity_vo_short/manifest.json.
"""
import asyncio
import json
import sys
from pathlib import Path

import av
import edge_tts

VOICE = "en-US-BrianNeural"
RATE = "-7%"

SEGMENTS = [
    (
        "s01_hook",
        "Most AI learns like cramming for an exam—and then its brain is frozen forever. "
        "What if a machine learned more like a living creature instead, starting completely blind and growing through one unbroken life?",
    ),
    (
        "s02_alive",
        "Instead of giving this little creature a score to chase, we gave it real stakes. "
        "Simply staying alive burns energy, bumping walls hurts, and getting tired means it has to sleep to clear out clutter. "
        "Learning isn't a separate phase—it happens simply so it can survive.",
    ),
    (
        "s03_coach",
        "On day one, it doesn't know which wheel turns left or what food is, and we never open its brain to add rules. "
        "Instead, we coach it the way wild animals teach their young—starting gently so early habits settle in, then stepping up the challenge faster as it grows fluent. "
        "Food starts bolted to the floor, mistakes carry zero pain, and staying well-fed gives it the energy to explore.",
    ),
    (
        "s04_stack",
        "Watch how skills stack naturally. "
        "First it separates eating food from picking up objects. "
        "Next it learns to hold steady for four full seconds without letting go. "
        "Then it blends both—carrying an object smoothly across the room to a corner doorway.",
    ),
    (
        "s05_wall",
        "Then came a surprise. Asking it to drop one object, walk away empty-handed, and fetch a second one broke our earlier, simpler brains. "
        "On the right, a brain built only on reflexes and habits keeps lingering near the spot that just paid it. "
        "On the left, adding a small planning layer that learns from mistakes and looks two moves ahead lets it turn straight back out and complete continuous relays on its own.",
    ),
    (
        "s06_patience",
        "All of those habits build toward a harder test of delayed gratification. "
        "Here, an open snack sits right nearby—the only food you can smell in the room. "
        "Across the floor is a completely empty wait pad. Zero food sits inside it. "
        "Yet the creature walks straight past the closer snack, settles calmly onto the empty pad, and holds still for seconds with nothing in return—until three fresh meals appear.",
    ),
    (
        "s07_meaning",
        "That patience isn't a hard-coded rule—it comes from learning to anticipate what happens next, shaped by how the body actually feels. "
        "Look at the exact same frozen brain on the exact same test: well-fed on the left, it calmly waits for three; hungry on the right, it darts straight for the single snack right now.",
    ),
    (
        "s08_outro",
        "It is still an early step in a quiet two-D world, with plenty of open questions left. "
        "Every live simulation and lab note is open online, if you'd like to watch it learn for yourself.",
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
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/dexterity_vo_short")
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"voice": VOICE, "rate": RATE, "segments": []}
    total_dur = 0.0
    for sid, text in SEGMENTS:
        mp3 = out_dir / f"{sid}.mp3"
        if not (mp3.exists() and mp3.stat().st_size > 2000):
            print(f"Synthesizing {sid}...", flush=True)
            await synth_one(text, mp3)
            await asyncio.sleep(0.7)
        dur = measure_duration(mp3)
        total_dur += dur
        manifest["segments"].append(
            {"id": sid, "file": str(mp3), "duration": round(dur, 3), "text": text}
        )
        print(f"  {sid}: {dur:.2f} s", flush=True)
    manifest["total_speech_sec"] = round(total_dur, 3)
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(
        f"All {len(SEGMENTS)} short segments ready ({total_dur:.1f} s total speech) -> {out_dir / 'manifest.json'}",
        flush=True,
    )


if __name__ == "__main__":
    asyncio.run(main())
