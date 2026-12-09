# Self-Maintenance, Risk Sensing, and Offline Renewal: The Immune, Autonomic, and Circadian–Sleep Architecture — Completing the Full-Organism Active-Learning MVP

> **Capstone Systems Physiology & Architecture Monograph** completing the 4-part theoretical foundation in [`CorelliaLab/dexterity`](../README.md):
> 1. [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md) — Core critique, PRC impedance-bounded memory, and the 4-layer homeostatic graph;
> 2. [`Systems_Biology_Active_Learning_Atlas.md`](./Systems_Biology_Active_Learning_Atlas.md) — 72 techniques, active-learner primitives, 10-tier biological ladder, and the 4-stage credit-assignment engine;
> 3. [`Brain_Nuclei_System_Architecture_MVP.md`](./Brain_Nuclei_System_Architecture_MVP.md) — 72 mammalian brain nuclei, macro/canonical circuit maps, and the 6-block neural MVP;
> 4. [`Endocrine_Digestive_System_Architecture_MVP.md`](./Endocrine_Digestive_System_Architecture_MVP.md) — 54 endocrine/digestive organs & hormones, gland-mass & rheostatic setpoint memory, and `Block 0`;
> 5. **This Monograph** — The final bodily pillar (**Immune**, **Autonomic Cardiac–Respiratory**, and **Circadian–Sleep Consolidation**) and the **Unified Full-Organism Architecture**.
>
> **Epistemic Hygiene Note:** This document separates **(i) established neuroimmunology, autonomic interoception, and sleep physiology**, **(ii) evolutionary and engineering continual-learning mappings**, and **(iii) minimal formal maintenance equations and falsifiable benchmarks** for the complete organism MVP.

---

## Why Plasticity Needs Garbage Collection, Integrity Defense, and Risk Telemetry

Even with a brain (`Blocks 1–6`) and a slow metabolic–endocrine substrate (`Block 0`), a continually plastic embodied agent still faces **three lethal failure modes** observed in both living animals and lifelong machine learning:

1. **Plasticity Saturation & Noise Accumulation (Loss of Plasticity):** Continuous online potentiation saturates weights, degrades signal-to-noise ratio, and burns escalating energy—the exact phenomenon recently formalized in deep continual learning by Dohare, Sutton et al. (*Nature*, 2024). Biology's answer is **mandatory offline sleep renormalization (`SHY`)**, **microglial complement synaptic pruning (`C1q/C3`)**, and **glymphatic waste clearance**!
2. **Internal Faults, Damage & Boundary Breaches:** External sensors tell an agent about obstacles, not whether its own chassis, actuators, or internal signals are damaged, degraded, or hijacked. Biology solves this with **immune self-vs.-non-self anomaly detection**, **cytokine-driven sickness behavior** (forcing a low-risk self-repair safe mode), and **insular immune memory engrams**.
3. **Unmeasured Effort & Real-Time Risk Load:** While the gut reports *reward and caloric ground truth*, real-world action selection also requires knowing *how hard the body is straining right now*. Biology wires **cardiac beat-by-beat baroreceptor pressure** and **respiratory pacemaker rhythms (`preBötC → LC`)** directly into the insula, amygdala, and locus coeruleus to calibrate physical risk and arousal online.

---

## Part 1 — Master Catalog of Immune, Autonomic & Sleep-Consolidation Components (42 Core Structures & Signals)

### 1.1 The Neuro-Immune Axis & Glial Maintenance Engine

| Structure / Cell / Signal | Primary Mediators | Timescale | Inputs → Outputs | Cognitive, Plasticity & Control Role |
| :--- | :--- | :---: | :--- | :--- |
| **Innate Pattern-Recognition Receptors (`TLRs`/`NLRs`)** | `NF-κB`, `IL-1β`, `TNF-α`, `IL-6` | Minutes–Hours | Pathogen motifs (`PAMPs`) & tissue-damage alarms (`DAMPs`, Matzinger Danger Theory) → Macrophages, Mast Cells | Fast first-line **hardware-damage & anomaly detector** triggering local repair and systemic cytokine alarms. |
| **Pro-Inflammatory Cytokine Broadcast** | `IL-1β`, `TNF-α`, `IL-6`, Prostaglandin `PGE2` | Hours–Days | Injured/infected tissue → Vagal afferents (`NTS`), Area Postrema, Hypothalamic `POA`/`PVN`, `VTA`/`NAc` | Drives **Sickness Behavior (Dantzer et al., 2008):** raises temperature setpoint (fever rheostasis), slashes exploratory vigor/dopamine, increases sleep pressure, and prioritizes self-repair. |
| **Adaptive `B-Cells` & `T-Cells` (Lymphocytes)** | Antibodies, `TCR`, Clonal Memory Cells | Days (acquisition) → **Decades** (memory) | Antigen-presenting dendritic cells → Clonal expansion + Negative Selection (Thymus) → Long-lived memory pools | **Somatic Evolutionary Anomaly Memory:** learns arbitrary novel pathogen signatures online via somatic mutation/selection and remembers them for decades without brain synapses. |
| **Vagal Inflammatory Reflex (Cholinergic Anti-Inflammatory Path)** | Efferent Vagus `ACh` → Splenic `NE` → T-cell `ACh` → `α7nAChR` | Seconds–Minutes | `NTS` senses peripheral cytokines → `DMV` Vagus → Celiac Ganglion → Spleen macrophages (`-` `TNF-α`) | **Closed-Loop Neural Brake on Immunity (Tracey, 2002):** prevents runaway autoimmune/cytokine storms via direct fast neural negative feedback. |
| **Insular Cortex Immune Engrams ("Immunoception")** | `InsCtx` neuronal ensembles → Autonomic/Vagal/Sympathetic efferents | Days–Months | Peripheral inflammatory states → `NTS`/`PBN` → `InsCtx` storage → Top-down immune re-activation | **Bidirectional Brain–Immune Memory (Koren & Rolls, 2021):** insular cortex physically encodes specific peripheral inflammatory states and can retrieve/re-trigger them from context! |
| **Microglia (Brain Resident Macrophages)** | Complement **`C1q`/`C3`**, `CR3`, `CX3CR1`, `BDNF`, `TNF-α` | Hours–Weeks | Low-activity / weak synapses tagged with `C1q`/`C3` (vs. active `CD47` "don't eat me" tags) → Phagocytic engulfment | **Active Synaptic Garbage Collector (Schafer/Stevens, 2012; Wang et al., 2020):** physically prunes weak, obsolete, or noisy synapses—mediating healthy forgetting and reclaiming plasticity capacity! |
| **Astrocytes (Metabolic & Glymphatic Glia)** | **`AQP4`** water channels, **Adenosine (`ATP` breakdown)**, Lactate, Glutamate uptake | Milliseconds–Hours | High neural firing → `ATP` → extracellular **Adenosine** (sleep pressure) + `AQP4` sleep CSF channels | Links neural energy burn directly to **Process S sleep fatigue**; buffers neurotransmitters awake and opens **glymphatic plumbing** during sleep. |
| **Meningeal Lymphatics & Glymphatic System** | CSF–ISF convective flush (`AQP4` + slow ~50 s arterial vasomotion) | Hours (peaking in Deep `NREM`) | Low `NE` tone + ~0.02 Hz `LC-NE` vasomotion pulses (Hauglund et al., 2025) → Flushes `Aβ`, tau, lactate to cervical lymph nodes | **Physical Hardware Flush (Xie & Nedergaard, 2013):** expands cortical interstitial space by ~60% during deep sleep to clear toxic metabolic byproducts of waking plasticity. |

### 1.2 The Autonomic–Cardiac–Respiratory Interoceptive Axis *(Risk, Effort & Arousal Telemetry)*

| Structure / Pathway | Primary Signal(s) | Timescale | Inputs → Outputs | Cognitive & Behavioral Role |
| :--- | :--- | :---: | :--- | :--- |
| **Sympathetic Nervous System (`RVLM` → Chain Ganglia)** | `NE` (postganglionic), Adrenal `Epi` | Seconds–Minutes | `PVN`, `PAG`, `CeA`, `ACC` → Heart (`+` HR/force), Vessels, Airways, Liver, Sweat, Spleen | Rapid **energy-mobilization & high-gain expenditure** rail preparing body for acute physical effort, fight, or flight. |
| **Parasympathetic Cardiac Brake (`Nucleus Ambiguus` → Vagus)** | `ACh` (muscarinic `M2`) | **Beat-to-beat (~200 ms)** | `NTS`, `mPFC`/`ACC`/`Insula`, Respiratory sinus arrhythmia → Sinoatrial node (`-` HR) | Fast inhibitory brake creating **Heart-Rate Variability (`HRV`)**: high tonic vagal flexibility predicts superior prefrontal inhibitory control and rapid strategy switching (Thayer & Lane, 2000). |
| **Arterial Baroreceptors (Carotid Sinus & Aortic Arch)** | Phasic stretch bursts locked to **cardiac systole** | ~100–300 ms per heartbeat | Systolic blood pressure pulse → Vagus/Glossopharyngeal → `NTS` → `PBN` / `BLA` / Insula | **Beat-by-Beat Threat & Risk Gating (Garfinkel & Critchley, 2014):** systolic baroreceptor bursts amplify fear/threat detection and modulate pain and cortical excitability on every heartbeat. |
| **Cardiogenic Posterior Insula Circuit** | Bottom-up cardiac rhythm / tachycardia signal | Seconds | Heart rate acceleration → Vagal/spinal cardiac afferents → `NTS` → **Posterior Insular Cortex** → `BLA`/`ACC` | **Causal Bodily Risk Signal (Hsueh & Deisseroth, 2023):** optically accelerating the heart *causally creates anxiety and risk avoidance* specifically in risky contexts—proving body state co-authors emotion! |
| **preBötzinger Complex (`preBötC` — `Cdh9/Dbx1` Subset)** | Inspiratory rhythm + direct `Glu` arousal projection | ~0.2–5 s (breath cycle) | `CO2`/pH chemoreceptors (`RTN`), `PAG`, Cortex → Diaphragm **AND ~175 neurons straight to `Locus Coeruleus` (`NE`)!** | **Breathing-to-Arousal Master Switch (Yackle & Krasnow, 2017):** rapid/irregular breathing directly excites `LC` (`NE`) into vigilance/panic; slow controlled breathing quiets `LC` into calm exploration. |
| **Respiratory–Limbic Phase Entrainment** | Nasal airflow mechanosensation (`OB` → `PC`/`BLA`/`HPC`) | ~0.2–4 Hz | Nasal inhalation → Olfactory Bulb → Piriform, Amygdala, Entorhinal, Hippocampus | Synchronizes sensory sampling, emotional recognition, and hippocampal memory encoding/retrieval specifically to the inspiratory breath phase (Zelano et al., 2016). |
| **Peripheral Thermoreceptors & Fever Rheostat (`POA`/`MnPO`)** | `PGE2` (cytokine-induced) → `POA` warm-sensitive neurons | Minutes–Days | Skin/core temp + immune `PGE2` → Brown fat thermogenesis, shivering, vasoconstriction, behavior | Shifts defended temperature setpoint *upward* during infection (rheostatic fever) to accelerate immune kinetics while inhibiting pathogens. |

### 1.3 Circadian Clock, Sleep Flip-Flop Switch & Offline Consolidation Machinery

| Structure / Mechanism | Primary Signal(s) / Rhythm | Timescale | Inputs → Outputs | Cognitive, Memory & Plasticity Role |
| :--- | :--- | :---: | :--- | :--- |
| **Suprachiasmatic Nucleus (`SCN`, Process `C`)** | Transcriptional `CLOCK/BMAL1–PER/CRY` loop (~24 hr) | Circadian (24 hr) | Retinal `ipRGCs` (blue daylight) → `DMH`, `PVN`, Pineal (`Melatonin`), `VLPO`/`LH` | Synchronizes wake/foraging activity, body temperature, hormone peaks, and offline sleep consolidation to environmental day/night predictability. |
| **Extracellular Adenosine Accumulator (Process `S`)** | **`Adenosine`** (`A1`/`A2A` receptors) | Hours (accumulates awake, clears asleep) | Cumulative waking synaptic `ATP` consumption (astrocytes + neurons) → Inhibits Basal Forebrain wake cells & disinhibits `VLPO` | **Plasticity-Saturation & Fatigue Integrator (Borbély, 1982):** tracks cumulative waking metabolic/synaptic debt to force offline maintenance before saturation collapses learning. |
| **Sleep–Wake Flip-Flop Switch (`VLPO/MnPO` $\leftrightarrow$ `TMN/LC/DRN`)** | Mutual `GABA`/Galanin vs. Monoamine inhibition, stabilized by **`LH Orexin`** | Seconds (crisp state snap) | Process `S` (Adenosine) + Process `C` (`SCN`) + Cytokines (`IL-1β`) → Sharp global state transition | **Bistable Hysteretic State Switch (Saper et al., 2005):** prevents dangerous half-asleep / half-awake thrashing; `Orexin` latches wakefulness firmly until sleep debt + circadian phase flip it cleanly. |
| **NREM Cortical Slow Oscillations (`SO`, `<1 Hz`)** | Synchronized cortical `UP` (depolarized) & `DOWN` (silent) states | ~0.5–1.5 s waves across hours | Deep `NREM` low `ACh`, low `NE`, low `5-HT` → Orchestrates whole-cortex offline coordination | Master slow metronome pacing both **systems consolidation** (grouping spindles & ripples into `UP` states) and **global synaptic down-selection**. |
| **Thalamocortical Sleep Spindles (`12–15 Hz`)** | **`TRN` GABA bursts** ↔ Thalamocortical relay loops | 0.5–2 s bursts nested in `SO UP` states | `TRN` pacemaker gated by cortical `SO` → Neocortical dendrites (`Ca2+` plasticity influx) + sensory gating | Simultaneously **blocks external sensory noise** (raising sensory impedance!) and opens dendritic $\text{Ca}^{2+}$ plasticity windows in cortex during replay! |
| **Hippocampal Sharp-Wave Ripples (`SWR`, `150–250 Hz`)** | Ultra-fast time-compressed (`10–20×`) `CA3 → CA1` sequence bursts | 50–150 ms bursts locked to spindle troughs | Low `ACh` releases `CA3` recurrent excitation → Drives `CA1 → EC → Neocortex` + `NAc`/`VTA` | **Offline Experience Replay (Wilson & McNaughton, 1994; Rasch & Born, 2013):** replays high-salience/tagged waking trajectories 10–20× faster during `SO` + spindle windows to distill episodic memory into slow neocortex! |
| **Synaptic Homeostasis Down-Selection (`SHY`)** | Activity-dependent `AMPA` receptor endocytosis / spine shrinkage | Hours (across `NREM`) | Net waking potentiation + `NREM` slow-wave spontaneous sampling → Global proportional downscaling (~18–20% spine area) | **Restores Plasticity & Sharpens SNR (Tononi & Cirelli, 2014):** shrinks weak noisy synapses toward zero while preserving strong, repeatedly replayed or core circuits—preventing weight saturation! |
| **REM Sleep Generator (`SLD` / `PPT` / `LDT` Pons)** | **High `ACh`**, **Zero `NE` & Zero `5-HT`**, Medullary `Gly` motor atonia | ~15–30 min cycles (late sleep) | `REM-on` (`SLD`/`PPT`) vs. `REM-off` (`vlPAG`/`LPT`) flip-flop → Cortex/HPC/BLA active + Spinal motoneurons paralyzed! | **Covert Dream Simulation & Emotional Decoupling:** disconnects physical muscles while running wild associative cortical/hippocampal recombinations in a **zero-norepinephrine ("safe, low-stress")** chemical bath—stripping raw panic from trauma memories and discovering abstract generalizations! |

---

## Part 2 — Macro-Scale System Maps & Canonical Maintenance Loops

### 2.1 Grand Unified Immune–Autonomic–Sleep–Brain System Map

```mermaid
flowchart TD
    subgraph WORLD["PHYSICAL BODY & ENVIRONMENT"]
        PATH["Pathogens, Tissue Injury & Actuator Wear"]
        RISK_E["External Threats, Effort Demand & Daylight Cycle"]
    end

    subgraph IMM["1. IMMUNE & GLIAL MAINTENANCE AXIS (min -> decades)"]
        INN["Innate Alarms (TLRs/Macrophages: IL-1b, TNF-a, IL-6, PGE2)"]
        ADAPT["Adaptive Clonal Memory (B/T-Cells: Negative Selection, Decades)"]
        MICRO_G["Microglia (C1q/C3 Complement Pruning of Weak Synapses)"]
        GLYMPH["Astrocytes (AQP4 Glymphatic Waste Flush + Adenosine Build-Up)"]
    end

    subgraph AUTO["2. AUTONOMIC CARDIAC-RESPIRATORY RISK AXIS (ms -> min)"]
        HEART["Heart & Baroreceptors (Beat-by-Beat Systole / HRV Telemetry)"]
        BREATH["preBotzinger Complex (Cdh9/Dbx1 Breathing Pacemaker)"]
        SYMP["Sympathetic RVLM (Mobilization) & Vagal Brake (NA/DMV)"]
    end

    subgraph SLEEP["3. CIRCADIAN & SLEEP CONSOLIDATION ENGINE (hr -> 24h)"]
        SCN_C["SCN Circadian Clock (Process C) + Melatonin"]
        SWITCH["Bistable Flip-Flop Switch: VLPO (Sleep) <-> Orexin/MA (Wake)"]
        NREM["NREM Deep Sleep: SO (<1 Hz) + TRN Spindles + HPC SWR Replay + SHY Downscaling"]
        REM["REM Sleep: High ACh, Zero NE/5-HT, Motor Atonia -> Covert Dream Recombination"]
    end

    subgraph BRAIN["4. NEURAL + ENDOCRINE STACK (Previous Monographs)"]
        NTS_I["NTS / PBN -> Posterior & Anterior Insula (Immunoception & Cardiac Risk)"]
        HYPO_S["Hypothalamus (POA Fever / PVN Stress / ARC Fuel) & Neuromodulators (LC NE, VTA DA, NBM ACh)"]
        MEM_S["Hippocampus (Episodic Tags), Basal Ganglia (Skills) & Neocortex (Slow Priors)"]
    end

    %% Immune & Integrity Loop
    PATH --> INN
    PATH --> ADAPT
    INN -- "Cytokines via Vagus & CVO (Sickness Safe Mode)" --> NTS_I
    INN -- "PGE2 Fever Rheostasis & Sleep Pressure" --> HYPO_S
    NTS_I -- "Insular Immune Engrams (Koren & Rolls)" --> SYMP
    SYMP -- "Inflammatory Reflex (Vagus -> Spleen ACh -> a7nAChR Inhibits TNF-a)" --> INN
    MICRO_G -- "Prunes Low-Utility / Tagged Synapses (Restores Plasticity)" --> MEM_S

    %% Autonomic Cardiac-Respiratory Loop
    RISK_E -- "Daylight" --> SCN_C
    RISK_E -- "Effort / Threat Demand" --> MEM_S
    HEART -- "Systolic Baroreceptor Risk Signal -> Posterior Insula" --> NTS_I
    NTS_I -- "Cardiogenic Anxiety / Effort Calibration (Hsueh & Deisseroth)" --> MEM_S
    BREATH -- "Direct ~175-Neuron Arousal Drive (Yackle & Krasnow)" --> HYPO_S
    BREATH -- "Inspiratory Phase Entrainment" --> MEM_S
    HYPO_S --> SYMP
    MEM_S -- "Top-Down Prefrontal Vagal Flexibility (HRV)" --> SYMP
    SYMP --> HEART

    %% Sleep & Consolidation Loop
    MEM_S -- "Waking Synaptic Burn -> Adenosine (Process S)" --> GLYMPH
    GLYMPH -- "High Adenosine Disinhibits VLPO" --> SWITCH
    SCN_C -- "Circadian Gate (Process C)" --> SWITCH
    INN -- "Cytokine Fatigue Boosts Sleep" --> SWITCH
    SWITCH -- "Wake Latch (Orexin / LC / TMN Active)" --> HYPO_S
    SWITCH -- "Sleep Latch (Low NE -> Interstitial Space +60%)" --> NREM
    NREM -- "Slow 50s LC-NE Vasomotion Pumps CSF Waste Out" --> GLYMPH
    NREM -- "Triple-Locked SWR Replay + SHY Downscaling + Microglial Pruning" --> MEM_S
    NREM --> REM
    REM -- "Zero-NE Covert Recombination & Emotional De-Potentiation" --> MEM_S
    REM -- "Motor Atonia Gate (Blocks Overt Torque)" --> SYMP
```

---

### 2.2 Four Canonical Maintenance, Risk & Renewal Loops

#### Loop A — Bidirectional Neuro-Immune Reflex, Sickness Behavior & Insular Immune Engrams
*How peripheral injury/infection forces an adaptive behavioral safe mode while the brain prevents runaway inflammation and even stores immune states as retrievable engrams* (Tracey, 2002; Dantzer et al., 2008; Koren & Rolls, 2021):

```mermaid
flowchart LR
    DMG["Pathogen / Tissue Damage (PAMPs / DAMPs)"] --> CYTO["Macrophage Cytokines (IL-1b, TNF-a, IL-6, PGE2)"]
    CYTO -- "Vagal Afferents + Circumventricular Organs" --> NTS["NTS / PBN -> Hypothalamus (POA/PVN)"]
    NTS -- "Sickness Safe Mode: Fever + Low DA Vigor + High Sleep" --> SICK["Energy Reallocated from Foraging to Repair"]
    NTS --> INS["Insular Cortex Immune Engram (Stores Specific Inflammatory Signature)"]
    INS -- "Top-Down Retrieval / Modulation" --> DMV["DMV Vagus -> Splenic Nerve -> T-Cell ACh"]
    DMV -- "a7nAChR Brake (Inflammatory Reflex: Suppresses Excess TNF-a)" --> CYTO
```

#### Loop B — Cardiac–Respiratory Risk & Arousal Interoception Loop
*How real-time heart rate (`HR`/`HRV`) and breathing rhythm (`preBötC`) act as continuous bottom-up risk and arousal telemetry* (Thayer & Lane, 2000; Garfinkel & Critchley, 2014; Yackle & Krasnow, 2017; Hsueh & Deisseroth, 2023):

```mermaid
flowchart LR
    STR["Effort / Threat Mobilization"] --> HRT["Heart Rate Acceleration & Systolic Pulse"]
    HRT -- "Baroreceptors / Vagal Afferents" --> PINS["Posterior Insular Cortex (Cardiogenic Risk Integrator)"]
    PINS -- "Only Amplifies Anxiety in Risky Contexts!" --> AMY["BLA & ACC (Risk-Averse Action Bias)"]
    BR["preBotzinger Pacemaker (Fast vs Slow Breathing)"] -- "~175 Cdh9/Dbx1 Neurons (+)" --> LC["Locus Coeruleus (NE Arousal / Exploration)"]
    AMY -- "Top-Down Prefrontal Vagal Control (HRV)" --> VAG_B["Nucleus Ambiguus Vagal Brake (- HR)"]
    VAG_B --> HRT
```

#### Loop C — Two-Process Flip-Flop Sleep Switch (`Process S` $\times$ `Process C`)
*How cumulative waking synaptic/metabolic debt (`Adenosine`) interacts with the circadian clock (`SCN`) to flip a bistable switch without mid-task dithering* (Borbély, 1982; Saper et al., 2005):

```mermaid
flowchart TD
    WAKE_B["Waking Plasticity & ATP Burn"] --> ADEN["Process S: Extracellular Adenosine Accumulates"]
    SUN["Daylight / Night Cycle"] --> SCN["Process C: SCN Circadian Oscillator + Melatonin"]
    ADEN -- "Disinhibits Sleep (+)" --> VLPO["VLPO / MnPO (GABA / Galanin Sleep Core)"]
    SCN --> VLPO
    SCN --> ORX["LH Orexin (Wake Stabilizer)"]
    VLPO -- "- Mutual Inhibition" --> MA["Wake Monoamines: TMN (HA), LC (NE), DRN (5-HT)"]
    MA -- "- Mutual Inhibition" --> VLPO
    ORX -- "+ Latches Wake Against Accidental Naps" --> MA
    VLPO -- "When Sleep Wins -> Triggers NREM/REM" --> OFF["Offline Maintenance & Consolidation Mode"]
```

#### Loop D — The 3-Phase Offline Renewal Cycle (`NREM` Replay + `SHY` + Pruning + Glymphatic $\to$ `REM`)
*Why continual learners require periodic offline disconnection to prevent plasticity collapse, clear noise, and run safe zero-stress covert simulation* (Tononi & Cirelli, 2014; Rasch & Born, 2013; Xie/Nedergaard, 2013; Wang et al., 2020; Hauglund et al., 2025):

```mermaid
flowchart LR
    W["Wake Encoding (High ACh + Active Plasticity -> Saturated Synapses + Metabolic Waste)"] --> NR["NREM Phase: Low ACh + Slow Oscillations (<1 Hz) + TRN Sensory Gate"]
    NR --> REP["Triple-Locked SWR (200 Hz) + Spindle (14 Hz) Replay -> Distills Episodic Buffer to Slow Cortex"]
    NR --> SHY["SHY Global Multiplicative Downscaling + Microglial C1q/C3 Pruning of Weak Noisy Synapses"]
    NR --> GLY["Glymphatic Flush (Low NE + 50s Vasomotion -> +60% Space Clears Waste & Resets Adenosine)"]
    REP --> RM["REM Phase: High ACh + ZERO NE/5-HT + Spinal Motor Atonia"]
    SHY --> RM
    RM --> DRM["Safe Covert Dream Recombination + Trauma Stress De-Potentiation"]
    DRM -- "Fresh Plastic Capacity, High SNR & Consolidated Priors" --> W
```

---

## Part 3 — Evolutionary Cross-Reference & Engineering Technique Overlay

### 3.1 Evolutionary Conservation Across the Systems Biology Ladder

Every tier of life exhibits precursors of these three maintenance pillars—proving they are not primate luxuries, but **fundamental thermodynamic requirements of persistent adaptive systems**:

| Systems Biology Tier | Immune / Integrity Maintenance | Autonomic / Effort Sensing | Quiescence / Sleep & Plasticity Reset |
| :--- | :--- | :--- | :--- |
| **Tier 2 (*E. coli*)** | **`CRISPR-Cas`** heritable adaptive phage memory + SOS DNA repair | Proton-motive force / `ATP:ADP` strain sensing | Stationary-phase dormancy & ribosome hibernation |
| **Tier 5 (*C. elegans*)** | Innate `p38 MAPK` pathogen defense & learned pathogen odor avoidance | Pharyngeal pumping & oxygen/CO2 avoidance | **Lethargus & stress-induced sleep** (`ALA`/`RIS` GABAergic neurons—direct functional analog of `VLPO`!) |
| **Tier 7 (*Drosophila*)** | `Toll` / `IMD` antimicrobial cascades + phagocytic hemocytes | Octopamine flight-effort mobilization | **True circadian sleep** with `SHY`-style synaptic downscaling & memory consolidation |
| **Tier 9 (Mammals)** | Innate + Clonal `B/T` immunity + **Microglial `C1q/C3` pruning** + Vagal inflammatory reflex + **Insular immune engrams** | Sympathetic vs. Vagal `HRV` + **Cardiogenic Posterior Insula** + **`preBötC → LC`** breathing gate | **Two-process `VLPO` flip-flop**, **NREM `SO–Spindle–SWR` replay**, **`SHY` downscaling**, **Glymphatic flush**, & **Zero-NE `REM` dream simulation** |

### 3.2 Engineering Technique Overlay: Solving Continual Learning's Final Bottlenecks

Overlaying our engineering pool from [`Systems_Biology_Active_Learning_Atlas.md`](./Systems_Biology_Active_Learning_Atlas.md) onto this pillar reveals an astonishing match—biology solved **Loss of Plasticity**, **Hardware Fault Safe-Mode**, and **Safe Covert Exploration** long before machine learning named them:

| Biological Mechanism | Direct ML / Continual Learning / Control Equivalent | Specific Bottleneck It Solves |
| :--- | :--- | :--- |
| **Microglial Complement Pruning (`C1q/C3` vs. `CD47`)** | **Continual Backprop / Utility-Based Weight & Unit Recycling** (Dohare, Sutton et al., *Nature* 2024) | Reclaims dead, saturated, or low-utility skill slots and synapses so learning never stalls over lifetime operation. |
| **NREM `SHY` Multiplicative Downscaling** | **Periodic Offline Weight Decay / Spectral Renormalization** (preserving relative ratios while trimming weak noise) | Prevents weight explosion, lowers metabolic/compute cost, and sharpens skill selectivity (SNR) without erasing core habits. |
| **NREM `SO` + Spindle + `SWR` Replay** | **Complementary Learning Systems (`CLS`) Prioritized Offline Consolidation** (McClelland et al., 1995; Lin, 1992) | Transfers fragile episodic trajectories from `Block 5` into compact, interference-free `Block 4/6` long-term parameters while `TRN` blocks incoming noise. |
| **REM Sleep (High `ACh`, Zero `NE/5-HT`, Motor Atonia)** | **Motor-Gated Offline Dream Rollout / Generative Recombination & De-Stressing** (World Models / Dreamer + Buzsáki covert action) | Explores novel cross-skill recombinations safely with actuators disconnected, and decouples high-arousal panic from useful spatial/procedural knowledge! |
| **Adenosine (`Process S`) + `VLPO` Flip-Flop Switch** | **Plasticity-Saturation Debt Integrator + Hysteretic Online/Offline Mode Latch** | Decides *autonomously* when online updates have accumulated enough noise/debt to switch cleanly into an offline consolidation/pruning cycle. |
| **Cytokine Sickness Behavior (`IL-1β`/`TNF-α`)** | **Internal Fault / Integrity-Breach Safe-Mode Regime Switch** | Detects sustained internal hardware error, sensor corruption, or energy-leak faults; automatically slashes risk/speed and prioritizes safe recovery over exploration. |
| **Adaptive Immune Negative & Clonal Selection** | **Artificial Immune Systems (`AIS`) Self-vs.-Non-Self Anomaly Detection** (Forrest et al., 1994; de Castro & Timmis, 2002) | Separates self-consistent efference-copy body dynamics ("self") from external tampering, actuator breakage, or adversarial sensor drift ("non-self"). |
| **Cardiogenic Posterior Insula + `preBötC → LC`** | **Actuator Effort / Thermal / Torque-Strain Interoceptive Risk Telemetry** | Feeds real-time physical strain and switching flexibility (`HRV`-like control margin) directly into risk appraisal so an overtaxed chassis naturally becomes cautious in risky contexts! |

---

## Part 4 — Completing the Full Organism: The Master Unified Architecture (`MVP-Full`)

Across our four monographs, we began with **72 engineering techniques**, **10 evolutionary tiers**, **72 mammalian brain nuclei**, **54 endocrine/digestive organs**, and **42 immune/autonomic/sleep mechanisms**.

When every redundancy is stripped away while keeping **every non-negotiable evolutionary invariant**, the entire living autonomous organism collapses cleanly into **7 Irreducible Core Blocks + 1 Optional Asynchronous Cortex**—with **every single block directly realizable in lightweight continuous-time code or mixed-signal analog hardware**.

### 4.1 The Complete Full-Organism Architecture Diagram (`MVP-Full`)

```mermaid
flowchart TD
    ENV["CHAOTIC PHYSICAL WORLD & SHARED EMBODIED CHASSIS"]

    subgraph BODY_SLOW["SLOW-BODY SUBSTRATES (hr -> lifetime | Zero Synaptic Forgetting)"]
        B0A["BLOCK 0A: Endocrine-Metabolic Body -- 2-Tier Energy Vault (E_fast + E_slow Leptin) + Grounded Intake Verifier (Neuropod) + Virtual Gland Masses (M_stress, M_scarcity) + Rheostatic Setpoints h* + Cephalic Pulse"]
        B0B["BLOCK 0B: Immune, Autonomic & Sleep Maintenance -- Self/Non-Self Fault Monitor (Sickness Safe-Mode) + Actuator Strain Risk Telemetry (Cardiac/preBotC) + Adenosine Plasticity-Debt Flip-Flop -> NREM (SWR Replay + SHY Downscaling + Microglial Pruning) & REM (Zero-NE Covert Dream)"]
    end

    subgraph CORE_FAST["FAST-TO-MEDIUM PLASTIC NEURAL CORE (100+ Hz -> minutes | Self-Sufficient Offline)"]
        B1["BLOCK 1: Co-Attached Local Forward Loops (100+ Hz | Spinal CPG + Cerebellum) -- Endogenous Oscillator + Integral Sensor Adaptation + Local Efference-Copy RLS + Setpoint Tracker"]
        B2["BLOCK 2: Homeostatic, Priority & Anti-Reward Core (Continuous | Hypothalamus + AgRP/PBN + LHb/RMTg) -- Reserve-Weighted Drive Arbitration + Acute Pain CBF Shield + Signed Homeostatic TD Error"]
        B3["BLOCK 3: 4-Rail Neuromodulatory Broadcast Bus (Continuous | VTA, LC, NBM, DRN) -- Plastic S / Inv-U / U / W Curves modulated by Gland Masses & Ultradian Waves -> DA, NE, ACh, 5-HT"]
        B4["BLOCK 4: Sparse Disinhibitory Skill Selector (5-15 Hz | Granule/KC + Basal Ganglia D1/D2/STN/GPi) -- Sparse Expansion -> Unlabeled Skill Slots (#01..#N) + Anti-Drift 3-Factor Eligibility + Turrigiano Scaling"]
        B5["BLOCK 5: Silent-Tag Episodic Buffer & Awake Burst Replay (1-5 Hz + Bursts | Hippocampus CA3/CA1) -- Compact Modern-Hopfield Trajectory Buffer + Minutes-Long Silent Tags -> Retroactive Credit on True Breakthrough"]
    end

    B6["BLOCK 6 (OPTIONAL): Async Covert Simulator & Foundation Cortex (0.2-2 Hz | Neocortex / VLM / JEPA / LBM Prior) -- Wake-on-Surprise Goal Bias + Covert Motor-Gated Rollouts + Offline Sleep Priors"]

    %% World Interfaces
    ENV -- "Real Absorbed Fuel & Action Burn" --> B0A
    ENV -- "Hardware Damage, Anomalies & Actuator Strain" --> B0B
    ENV -- "Polarized Sensors & Proprioception" --> B1
    ENV -- "Acute Pain & Sensory Cues" --> B2

    %% Slow-Body -> Brain Coupling
    B0A -- "True Caloric Credit, Leptin Reserve & Ghrelin Urgency" --> B2
    B0A -- "Gland-Mass Gain, Ultradian Waves & Rheostatic Setpoints" --> B3
    B0A -- "Global Metabolic Speed Budget (Thyroid)" --> B1
    B0B -- "Sickness Safe-Mode & Cardiac Strain Risk Appraisal" --> B2
    B0B -- "Breathing/Strain Arousal Bias (NE) & Sleep/Wake Latch" --> B3
    B0B -- "NREM SHY Downscaling, Microglial Slot Pruning & Motor Atonia" --> B4
    B0B -- "NREM SWR Consolidation & REM Dream Trigger" --> B5

    %% Brain -> Slow-Body Coupling
    B1 -- "Local Surprise e_i (Self vs Non-Self Residual)" --> B0B
    B2 -- "Chronic Stress/Scarcity Load -> Slow Gland Growth" --> B0A
    B2 -- "Inflammatory Brake & Autonomic Mobilization" --> B0B
    B4 -- "Waking Plasticity Burn -> Adenosine Debt (Process S)" --> B0B
    B4 -- "Trained Cephalic Anticipatory Pulse" --> B0A

    %% Core Neural Loops
    B1 -- "Local Surprise e_i" --> B2
    B1 -- "Differentiated State z_t" --> B4
    B2 -- "Signed Homeostatic RPE & Arbitrated Urgency" --> B3
    B2 -- "Acute Pain CBF Recoil" --> B1
    B3 -- "Gain & Exploration" --> B1
    B3 -- "DA / NE / ACh / 5-HT Gates" --> B4
    B3 -- "Breakthrough Trigger & Encode/Replay Toggle" --> B5
    B3 -- "Wake-on-Surprise Interrupt" --> B6
    B4 -- "Winning Disinhibited Setpoints g_i" --> B1
    B4 -- "Learned Value V(z_t) (MBON->DAN TD Bootstrapping)" --> B2
    B4 -- "Active Context & Skill Trace" --> B5
    B5 -- "Awake Reverse-Burst Replay (Delayed Credit)" --> B4
    B6 -. "Slow Goal Bias & Covert Probes" .-> B4
    B6 -. "Offline Sleep Consolidation Priors" .-> B5
    B1 -- "Continuous Actuation" --> ENV
```

---

### 4.2 Minimal Formal Equations for `Block 0B` *(4 Lightweight Maintenance Equations)*

Adding `Block 0B` on top of `Block 0A`'s 6 scalar ODEs requires just **4 minimal maintenance rules**:

1. **Plasticity-Saturation Debt (`Process S` Adenosine) & Bistable Sleep Flip-Flop:**
   $$\dot{S}(t) = \begin{cases} c_{\text{plast}} \sum_k |\Delta w_k(t)| + c_{\text{burn}} \lVert \mathbf{u}(t) \rVert^2 & \text{if Awake} \\ -r_{\text{clear}}\, S(t) & \text{if Asleep (Glymphatic Flush)} \end{cases}$$
   A hysteretic Schmitt trigger (flip-flop latch) flips `Awake → Sleep` when $S(t) + C_{\text{circ}}(t) > \theta_{\text{sleep}}$ (and acute danger $= 0$), and flips `Sleep → Awake` once $S(t) < \theta_{\text{wake}}$ (or acute pain/threat spikes!).
2. **NREM `SHY` Downscaling + Microglial Low-Utility Slot Pruning:**
   During `NREM` offline cycles (motor torque gated to `0`), replay top-salience tagged trajectories from `Block 5` into `Block 4`, then apply multiplicative downscaling and complement pruning:
   $$w_{kj} \leftarrow (1 - \lambda_{\text{SHY}})\, w_{kj}, \qquad \text{recycle skill slot } k \text{ if utility } U_k < \theta_{\text{C1q}}$$
   This keeps total synaptic norm bounded, sharpens signal-to-noise ratios, and guarantees fresh empty skill slots (`#01..#N`) remain available forever!
3. **Self-vs.-Non-Self Anomaly & Sickness Safe-Mode Switch:**
   Tracks sustained residual mismatch between `Block 1`'s efference-copy predictions and body physics ($\bar{e}_{\text{body}}(t)$) or internal energy-leak rate:
   $$I_{\text{sick}}(t) = \sigma\!\big((\bar{e}_{\text{body}}(t) - \theta_{\text{self}})/\sigma_I\big)$$
   High $I_{\text{sick}}$ shifts `Block 2/3` into **Sickness Safe Mode**: lowers target motor speed, dampens risky exploration, boosts sleep pressure $S(t)$, and prioritizes local `Block 1` body-model recalibration until self-consistency is restored.
4. **Effort / Strain Cardiac Risk Telemetry:**
   Tracks a fast-decaying actuator strain integrator $\dot{R}_{\text{strain}} = \big(\lVert \mathbf{u}(t) \rVert^2 - R_{\text{strain}}\big)/\tau_{\text{cardiac}}$ fed into `Block 2`: high bodily strain selectively amplifies risk aversion *only* when external threat/uncertainty is also present (matching Hsueh & Deisseroth, 2023).

---

## Part 5 — Where We Stand Now: The Complete 4-Paper Map & Implementation Roadmap

With all four architectural pillars documented and cross-referenced in `paper/`, we now have a **complete, zero-handwaving theoretical blueprint** of living continual agency—from millisecond physical contact to lifelong rheostatic memory and offline sleep renewal:

| Paper in `paper/` | Core Scope | Key Architectural Output |
| :--- | :--- | :--- |
| **1.** [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md) | Critique of frozen VLM/VLA/LBM/JEPA + PRC impedance memory + Anti-cheat falsification protocol | **4-Layer Nested Homeostatic Graph** + 4 Anti-Cheat Gates |
| **2.** [`Systems_Biology_Active_Learning_Atlas.md`](./Systems_Biology_Active_Learning_Atlas.md) | 72 cross-disciplinary techniques + 10 biological tiers (Virus → Mammal) + Amoeba/Physarum/Insect/Octopus | **5 Universal Invariants** + **4-Stage Physical Credit Assignment Engine** |
| **3.** [`Brain_Nuclei_System_Architecture_MVP.md`](./Brain_Nuclei_System_Architecture_MVP.md) | 72 mammalian brain nuclei + Macro & 5 canonical loops + Cisek/Swanson/Grillner/Doya/Hikosaka synthesis | **6-Block Irreducible Neural MVP** (`MVP-0` → `MVP-5`) |
| **4.** [`Endocrine_Digestive_System_Architecture_MVP.md`](./Endocrine_Digestive_System_Architecture_MVP.md) | 54 endocrine/digestive organs & hormones across 9 orders of magnitude of time + Alon/Lightman/Bohórquez/Betley | **`Block 0A` Slow Metabolic–Endocrine Body** (6 ODEs: 2-tier energy, neuropods, gland-mass, rheostasis) |
| **5.** [`Immune_Autonomic_Sleep_Architecture_MVP.md`](./Immune_Autonomic_Sleep_Architecture_MVP.md) | 42 immune, glial, cardiac-respiratory & sleep mechanisms + Tononi/Nedergaard/Stevens/Deisseroth/Rolls | **`Block 0B` Maintenance & Offline Renewal Engine** (4 rules) → **Complete `MVP-Full` (7+1 Blocks)** |

### Unified Experimental Build Ladder (From Theory to Falsifiable Code)

Every single block in `MVP-Full` can now be engineered and A/B-tested cleanly one stage at a time under strict zero-oracle static guards:

| Implementation Stage | Active Blocks | Primary Falsification Benchmark |
| :--- | :--- | :--- |
| **Stage A (Baseline — Already Built in [`sim.js`](../sim.js))** | `Block 1` (3 co-attached wheels/eye) + basic `Block 2/3` (`S/Inv-U/U/W`) + basic `Block 4` (24 nameless skills) | 6-seed Stage 1–5 Mouse-in-a-Maze + Wall-Trap A/B test (`2.0×` Plastic vs. Fixed W-curve). |
| **Stage B — Long-Horizon Credit Upgrade (`MVP-3/4`)** | Add **Sparse Expansion**, **`MBON → DAN` Value Bootstrapping**, **Dual-Channel Anti-Drift (`AC5`)**, and **`Block 5` Silent Tags + Awake Reverse-Burst Replay** | Delayed-Gratification Wall Trap: test whether silent-tag burst replay solves 15–30 s detours with dramatically higher skill recall and zero runaway drift. |
| **Stage C — Slow-Body Endocrine & Ground-Truth Upgrade (`Block 0A`)** | Add **2-Tier Energy Vault ($E_f, E_s$)**, **Neuropod Calorie Verifier**, **Virtual Gland Masses ($M_{\text{stress}}, M_{\text{scarcity}}$)**, **Rheostatic Setpoints ($h^*$)**, and **`AgRP → PBN` Pain-vs.-Hunger Arbitration** | 3 new perturbations: *Artificial Sweetener Trap*, *Famine-to-Plenty Multi-Episode Carryover*, and *Hunger-vs.-Pain Risk Corridor*. |
| **Stage D — Maintenance, Fault Safe-Mode & Sleep Renewal (`Block 0B`)** | Add **`Process S` Adenosine Flip-Flop**, **NREM `SWR` Replay + `SHY` Downscaling + Microglial Slot Recycling**, **Sickness Safe-Mode**, and **Cardiac Effort-Strain Risk** | **Lifelong Continual Endurance Test (50+ Non-Stationary Stages + Mid-Run Polarity/Sensor Faults):** verify sleep/pruning defeats Loss of Plasticity while awake-only controls saturate and collapse! |
| **Stage E — Covert Simulation & Optional Foundation Cortex (`Block 6`)** | Attach optional async VLM/JEPA advisor operating strictly via **motor-gated covert probes** + offline sleep priors | Verify semantic speedup when connected and **100% uninterrupted survival** when `Block 6` is unplugged mid-run. |

---

## Primary References (Verifiable Sources)

- **Borbély, A. A.** (1982). A two process model of sleep regulation. *Human Neurobiology*, 1(3), 195–204.
- **Buzsáki, G.** (2015). Hippocampal sharp wave-ripple: a cognitive biomarker for episodic memory and planning. *Hippocampus*, 25(10), 1073–1188.
- **Dantzer, R., O'Connor, J. C., Freund, G. G., Johnson, R. W., & Kelley, K. W.** (2008). From inflammation to sickness and depression: when the immune system subjugates the brain. *Nature Reviews Neuroscience*, 9(1), 46–56.
- **de Castro, L. N., & Timmis, J.** (2002). *Artificial Immune Systems: A New Computational Intelligence Approach*. Springer.
- **Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R., & Sutton, R. S.** (2024). Loss of plasticity in deep continual learning. *Nature*, 632, 768–774.
- **Forrest, S., Perelson, A. S., Allen, L., & Cherukuri, R.** (1994). Self-nonself discrimination in a computer. *Proceedings of IEEE Symposium on Research in Security and Privacy*, 202–212.
- **Garfinkel, S. N., Minati, L., Gray, M. A., Seth, A. K., Dolan, R. J., & Critchley, H. D.** (2014). Fear from the heart: sensitivity to fear stimuli depends on individual heartbeats. *Journal of Neuroscience*, 34(19), 6573–6582.
- **Hauglund, N. L., Andersen, M., Tokarska, K., Radovanovic, T., Kjaerby, C., Sørensen, F. L., Bojarowska, Z., Untiet, V., Ballestero, S. B., Kolmos, M. G., Weikop, P., Hirase, H., & Nedergaard, M.** (2025). Norepinephrine-mediated slow vasomotion drives glymphatic clearance during sleep. *Cell*, 188(3), 606–622.e17.
- **Hsueh, B., Chen, R., Jo, Y., Tang, D., Raffiee, M., Kim, Y. S., Inoue, M., Randles, S., Ramakrishnan, C., Patel, S., Kim, D. K., Liu, T. X., Kim, S. H., Tan, L., Mortazavi, L., Cordero, A., Shi, J., Zhao, M., Ho, T. T., Crow, A., Yoo, A. W., Raja, C., Evans, K., Bernstein, D., Zeineh, M., Goubran, M., & Deisseroth, K.** (2023). Cardiogenic control of affective behavioural state. *Nature*, 615, 292–299.
- **Koren, T., Yifa, R., Amer, M., Krot, M., Boshnak, N., Ben-Shaanan, T. L., Azulay-Debby, H., Zalayat, I., Avishai, E., Hajjo, H., Schiller, M., Haykin, H., Korin, B., Farfara, D., Hakim, F., Kobiler, O., Rosenblum, K., & Rolls, A.** (2021). Insular cortex neurons encode and retrieve specific immune responses. *Cell*, 184(24), 5902–5915.e17.
- **Matzinger, P.** (1994). Tolerance, danger, and the extended family. *Annual Review of Immunology*, 12, 991–1045.
- **Rasch, B., & Born, J.** (2013). About sleep's role in memory. *Physiological Reviews*, 93(2), 681–766.
- **Saper, C. B., Scammell, T. E., & Lu, J.** (2005). Hypothalamic regulation of sleep and circadian rhythms. *Nature*, 437, 1257–1263.
- **Schafer, D. P., Lehrman, E. K., Kautzman, A. G., Koyama, R., Mardinly, A. R., Yamasaki, R., Ransohoff, R. M., Greenberg, M. E., Barres, B. A., & Stevens, B.** (2012). Microglia sculpt postnatal neural circuits in an activity and complement-dependent manner. *Neuron*, 74(4), 691–705.
- **Thayer, J. F., & Lane, R. D.** (2000). A model of neurovisceral integration in emotion regulation and dysregulation. *Journal of Affective Disorders*, 61(3), 201–216.
- **Tononi, G., & Cirelli, C.** (2014). Sleep and the price of plasticity: from synaptic and cellular homeostasis to memory consolidation and integration. *Neuron*, 81(1), 12–34.
- **Tracey, K. J.** (2002). The inflammatory reflex. *Nature*, 420, 853–859.
- **Wang, C., Yue, H., Hu, Z., Shen, Y., Ma, J., Li, J., Wang, X.-D., Wang, L., Sun, B., Shi, P., Wang, L., & Gu, Y.** (2020). Microglia mediate forgetting via complement-dependent synaptic elimination. *Science*, 367(6478), 688–694.
- **Wilson, M. A., & McNaughton, B. L.** (1994). Reactivation of hippocampal ensemble memories during sleep. *Science*, 265(5172), 676–679.
- **Xie, L., Kang, H., Xu, Q., Chen, M. J., Liao, Y., Thiyagarajan, M., O'Donnell, J., Christensen, D. J., Nicholson, C., Iliff, J. J., Takano, T., Deane, R., & Nedergaard, M.** (2013). Sleep drives metabolite clearance from the adult brain. *Science*, 342(6156), 373–377.
- **Yackle, K., Schwarz, L. A., Kam, K., Sorokin, J. M., Huguenard, J. R., Feldman, J. L., Luo, L., & Krasnow, M. A.** (2017). Breathing control center neurons that promote arousal in mice. *Science*, 355(6332), 1411–1415.
- **Zelano, C., Jiang, H., Zhou, G., Arora, N., Schuele, S., Rosenow, J., & Gottfried, J. A.** (2016). Nasal respiration entrains human limbic oscillations and modulates cognitive function. *Journal of Neuroscience*, 36(49), 12448–12467.
