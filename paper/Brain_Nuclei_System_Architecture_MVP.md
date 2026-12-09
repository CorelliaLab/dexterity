# Brain Architecture as a Control & Learning System: Complete Nuclei Atlas, Macro Information-Flow Maps, Evolutionary Cross-Reference, and the Irreducible Active-Learning MVP

> **Companion Neuroscience Architecture Monograph** to [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md) and [`Systems_Biology_Active_Learning_Atlas.md`](./Systems_Biology_Active_Learning_Atlas.md).  
> **Epistemic Hygiene Note:** This document separates **(i) established neuroanatomy & systems neuroscience** (nuclei, neurotransmitters, tract directions, and landmark computational frameworks), **(ii) evolutionary & algorithmic overlays** (mapping engineering techniques and biological tiers onto mammalian circuits), and **(iii) the proposed 6-Block Active-Learning MVP** (a minimal falsifiable synthesis).

---

## Why Neuroanatomy Feels Overwhelming—And the Key That Unlocks It

Neuroscience textbooks usually teach brain nuclei by **3D embryological geography** (telencephalon, diencephalon, mesencephalon, pons, medulla), producing an intimidating wall of Latin names. When viewed instead as a **nested closed-loop control and continual learning machine**, the mammalian brain's ~70+ major nuclei snap cleanly into **9 functional divisions** participating in just **5 recurring circuit loops**:

1. **Fast Reflex & Biomechanical Execution** (Spinal Cord, Brainstem Motor, Superior Colliculus)
2. **Online Supervised Forward Physics** (Cerebellum + Pontine Nuclei + Inferior Olive)
3. **Homeostatic Survival, Interoception & Neuromodulatory Meta-Control** (NTS/PBN, Hypothalamus, PAG, Amygdala, Habenula/RMTg, VTA/SNc, LC, NBM, Raphe)
4. **Reinforcement-Gated Action Selection** (Basal Ganglia Direct / Indirect / Hyperdirect Switch)
5. **Episodic Indexing, Replay & Slow Generative Compression** (Hippocampal–Entorhinal Loop + Transthalamic Routing + Neocortex)

---

## Part 1 — Master Catalog of Major Brain Nuclei & Functional Hubs (72 Structures)

Each table below groups nuclei by functional division, listing their primary neurotransmitter(s) (`Glu` = excitatory glutamate, `GABA` = inhibitory, `DA` = dopamine, `NE` = norepinephrine, `ACh` = acetylcholine, `5-HT` = serotonin, `HA` = histamine), dominant input/output wiring, and system-level computational role.

### 1.1 Spinal Cord & Brainstem Motor / Reflex Executors *(100–500 Hz)*

| Nucleus / Structure | Abbr. | Primary Transmitter(s) | Major Inputs → Major Outputs | Core Functional Role |
| :--- | :---: | :---: | :--- | :--- |
| **Spinal Central Pattern Generators & Motoneurons** | `SC-CPG` | `Glu` / `GABA` / `Gly` / `ACh` | Proprioceptors, `MLR`, `RF`, `M1` → Skeletal muscles | Endogenous rhythmic locomotor oscillators (walking, scratching) and sub-10 ms stretch/withdrawal reflexes. |
| **Mesencephalic Locomotor Region** | `MLR` (`CnF`/`PPN`) | `Glu` / `ACh` | `GPi/SNr`, Hypothalamus, `PAG` → Medullary `RF` → `SC-CPG` | Starts, stops, and scales locomotor speed/gait (walk → trot → gallop) via scalar tonic drive to spinal CPGs. |
| **Pontine & Medullary Reticular Formation** | `PRF` / `MRF` | `Glu` / `GABA` / `Gly` | `MLR`, `VN`, `SC`, `M1`, `FN` → Spinal cord (reticulospinal) | Core postural tone, bilateral limb coordination, startle reflexes, and gaze-orientation execution. |
| **Vestibular Nuclei** | `VN` | `Glu` / `GABA` | Inner ear semicircular canals/otoliths, `FN` → Eye muscles, Spinal cord, `VL` | High-rate inertial measurement unit (IMU) stabilizing gaze (VOR) and upright posture against gravity. |
| **Red Nucleus** | `RN` | `Glu` | `M1`, Interposed Cerebellar Nucleus (`IN`) → Spinal cord, `IO` | Limb trajectory fine-tuning (magnocellular) and cerebro-cerebellar error-loop relay to Inferior Olive (parvocellular). |
| **Cranial Nerve Motor Nuclei** | `CN-M` | `ACh` | `SC`, `RF`, `M1`, `PAG` → Eyes, jaw, face, tongue, throat | Executes active sensing (saccades, sniffing, whisking), feeding, and vocalization. |

### 1.2 Brainstem Interoceptive, Sensory-Orienting & Survival Core

| Nucleus / Structure | Abbr. | Primary Transmitter(s) | Major Inputs → Major Outputs | Core Functional Role |
| :--- | :---: | :---: | :--- | :--- |
| **Nucleus of the Solitary Tract** | `NTS` | `Glu` / `GABA` | Vagus nerve (gut, heart, lungs), taste buds → `PBN`, `RVLM`, Hypothalamus, `VTA` | Primary visceral & metabolic input hub; senses blood pressure, satiety, gut chemistry, and taste. |
| **Area Postrema** | `AP` | Peptides / `Glu` | Bloodstream toxins/hormones (no BBB) → `NTS`, `PBN` | Chemoreceptor toxin/metabolic detector triggering nausea, conditioned taste aversion, and emesis. |
| **Parabrachial Nucleus** | `PBN` | `Glu` / `CGRP` | `NTS`, spinal pain/temp tracts → `CeA`, `BNST`, Hypothalamus, `VPMpc`/Insula | Master alarm relay for pain, heat/cold, malaise, and visceral threat ("danger & interoceptive salience hub"). |
| **Periaqueductal Gray** | `PAG` | `Glu` / `GABA` / Opioids | `CeA`, `VMH`, `mPFC`, `SC`, spinal pain → `RF`, `RVLM`, `MLR` | Executes survival action programs by column: dorsal `PAG` = flee/fight; ventrolateral `PAG` = freeze/analgesia. |
| **Rostral Ventrolateral Medulla** | `RVLM` | `Glu` / Epinephrine | `NTS`, `PVN`, `PAG` → Sympathetic spinal preganglionics | Primary autonomic cardiovascular/vasomotor driver setting heart rate and blood-pressure arousal. |
| **Superior Colliculus (Optic Tectum)** | `SC` | `Glu` / `GABA` | Retina, `V1`, `FEF`, `IC`, `SNr` → `PRF`, `MLR`, `Pulvinar`, `SNc` | Fast multimodal spatial map steering orienting saccades, prey approach, and looming-threat escape without cortex. |
| **Inferior Colliculus** | `IC` | `Glu` / `GABA` | Cochlear/olivary brainstem nuclei → `MGN`, `SC` | Early spatial auditory localization and acoustic startle integration. |

### 1.3 Global Neuromodulatory & Anti-Reward Core *(Layer 1 Broadcast Rails)*

| Nucleus / Structure | Abbr. | Primary Transmitter(s) | Major Inputs → Major Outputs | Core Functional Role |
| :--- | :---: | :---: | :--- | :--- |
| **Ventral Tegmental Area** | `VTA` | **`DA`** + local `GABA` / `Glu` | `LH`, `NAc`, `VP`, `PPTg`, `RMTg` (inhib) → `NAc`, `PFC`, `BLA`, `HPC` | Broadcasts signed Reward Prediction Error ($\delta_t$) and motivational vigor; local `VTA-GABA` neurons compute expected value subtraction. |
| **Substantia Nigra pars compacta** | `SNc` | **`DA`** | Striosomes, `SC`, `PPN`, `RMTg` (inhib) → Dorsal Striatum (`D1`/`D2`) | Broadcasts action-outcome RPE and novelty salience to dorsal striatum, gating 3-factor motor/habit learning and vigor. |
| **Lateral Habenula** | `LHb` | `Glu` | `GPi` (border), `LH`, `VP`, `mPFC` → `RMTg`, `DRN`, `VTA` | **Anti-reward / disappointment center:** fires strongly on unexpected punishment or reward omission to suppress `DA` and drive avoidance. |
| **Rostromedial Tegmental Nucleus** | `RMTg` | `GABA` | `LHb` (`+`), `PAG` → `VTA` (`-`), `SNc` (`-`) | Inhibitory relay ("tail of the VTA") translating `LHb` disappointment spikes into crisp phasic pauses in dopamine neurons. |
| **Locus Coeruleus** | `LC` | **`NE`** (Norepinephrine) | `PBN`, `PVN`, `ACC`, `OFC`, `PAG` → Entire cortex, `HPC`, `BLA`, `CB`, Thalamus | Broadcasts **unexpected uncertainty / surprise**: tonic `NE` drives broad exploration (U-curve); phasic `NE` locks focus and network reset. |
| **Dorsal & Median Raphe Nuclei** | `DRN` / `MRN` | **`5-HT`** (Serotonin) | `LHb`, `mPFC`, `LH`, `PAG` → Cortex, Striatum, `BLA`, `HPC`, Hypothalamus | Modulates **temporal patience ($\gamma$)**, behavioral inhibition under threat, aversive resilience, and mood/value-state baseline. |
| **Nucleus Basalis of Meynert** | `NBM` | **`ACh`** | `BLA`, `NAc`, `OFC`, `LC`, `VTA` → Entire Neocortex, `BLA`, `TRN` | Broadcasts **expected uncertainty / sensory precision ($\alpha$)**: amplifies bottom-up sensory gain and unlocks cortical synaptic plasticity. |
| **Medial Septum & Diagonal Band** | `MS/DBB` | **`ACh`** / `GABA` | `HPC`, Hypothalamus, `MRN` → `HPC` (`CA1/CA3/DG`), `EC` | Pacemaker for hippocampal theta oscillations (4–10 Hz) and `ACh` toggling between online encoding (high ACh) and replay (low ACh). |
| **Pedunculopontine & Laterodorsal Tegmental Nuclei** | `PPN` / `LDT` | **`ACh`** / `Glu` / `GABA` | `GPi/SNr`, `mPFC`, `SC` → Thalamus, `SNc/VTA`, `MLR` | Wakefulness/REM switching, thalamic arousal, and fast sensory-triggered excitation of `SNc/VTA` dopamine neurons. |
| **Tuberomammillary Nucleus** | `TMN` | **`HA`** (Histamine) | `LH` (Orexin), `VLPO` (inhib) → Whole forebrain | Stabilizes alert wakefulness and general cortical arousal; suppressed during sleep by hypothalamic `VLPO`. |

### 1.4 The Cerebellar Forward-Model Complex *(Supervised Physics Calibration)*

| Nucleus / Structure | Abbr. | Primary Transmitter(s) | Major Inputs → Major Outputs | Core Functional Role |
| :--- | :---: | :---: | :--- | :--- |
| **Pontine Nuclei** | `PN` | `Glu` | Entire Neocortex (`L5` efference copy) → Cerebellar Granule Cells (mossy fibers) | Packages high-bandwidth cortical motor commands and context into mossy-fiber efference copies for the cerebellum. |
| **Inferior Olivary Nucleus** | `IO` | `Glu` | Spinal sensory error, `RN`, `SC`, `DCN` (inhib) → Purkinje Cells (climbing fibers) | Generates sparse, potent **sensory prediction-error teaching spikes** ("climbing fiber complex spikes") driving cerebellar learning. |
| **Cerebellar Granule Layer** | `Cb-GrC` | `Glu` | `PN` (mossy fibers), spinal proprioception, `VN` → Purkinje Cells (parallel fibers) | Massive **sparse combinatorial expansion layer** (~50 billion neurons in humans!) separating overlapping sensorimotor states. |
| **Cerebellar Purkinje Cells** | `Cb-PC` | `GABA` | `Cb-GrC` (~100k inputs each) + 1 `IO` climbing fiber → Deep Cerebellar Nuclei | Adaptive supervised readout sculptors: adjust parallel-fiber weights from `IO` errors to predict exact timing & sensory outcomes. |
| **Dentate Nucleus** | `DN` | `Glu` / `GABA` | Lateral cerebellar hemisphere (`Cb-PC`) → `VL` Thalamus → `M1`/`PMC`/`dlPFC`, `IO` | Lateral cerebellar output hub supporting fine limb coordination, internal forward simulation, and cognitive timing. |
| **Interposed Nuclei (Globose/Emboliform)** | `IN` | `Glu` | Intermediate cerebellum (`Cb-PC`) → `RN`, `VL` Thalamus → `M1`, `IO` | Online real-time correction of ongoing limb trajectory and mechanical perturbation errors. |
| **Fastigial Nucleus** | `FN` | `Glu` | Vermis (`Cb-PC`) → `VN`, `RF`, `PAG`, `VL` | Core balance, eye-head coordination, posture stabilization, and visceral/autonomic predictive adjustments. |

### 1.5 The Hypothalamic Homeostatic & Behavioral Control Column *(Layer 1 Core)*

| Nucleus / Structure | Abbr. | Primary Transmitter(s) | Major Inputs → Major Outputs | Core Functional Role |
| :--- | :---: | :---: | :--- | :--- |
| **Arcuate Nucleus** | `ARC` | `AgRP/NPY` (`-`), `POMC` (`+`) | Blood hormones (ghrelin, leptin, insulin, glucose), `NTS` → `PVN`, `LH`, `PBN` | Primary metabolic fuel gauge: `AgRP` neurons encode negative-valence hunger urgency; `POMC` neurons encode satiety. |
| **Lateral Hypothalamus** | `LH` | Orexin (`+`), `MCH`, `GABA`/`Glu` | `ARC`, `NAc`, `BLA`, `OFC` → `VTA`, `LC`, `TMN`, `LHb`, `PAG`, `MLR` | Motivational arousal & foraging engine: links energy deficit to behavioral vigor, wakefulness, and `VTA` reward sensitivity. |
| **Ventromedial Hypothalamus** | `VMH` | `Glu` / Peptides | `ARC`, Amygdala, `BNST` → `PAG`, `PVN`, Brainstem | Defensive threat, territorial aggression, energy-expenditure balance, and predator-escape coordination. |
| **Paraventricular Nucleus of Hypothalamus** | `PVN` | `CRH`, Oxytocin, Vasopressin, `Glu` | `ARC`, `NTS`, `BNST`, `SCN` → Pituitary (HPA stress axis), `RVLM`, `LC`, `NTS` | Master neuroendocrine & autonomic stress controller; regulates cortisol release, fluid balance, and sympathetic tone. |
| **Preoptic Area (incl. `VLPO` & `MnPO`)** | `POA` | `GABA` / Galanin | Thermoreceptors, osmoreceptors, `SCN` → `TMN`, `LC`, `DRN`, `LH`, `PAG` | Thermoregulation, thirst homeostasis, parental/reproductive drives, and **sleep-switch inhibition** (`VLPO` turns off wake nuclei). |
| **Suprachiasmatic Nucleus** | `SCN` | `GABA` / Peptides | Intrinsically photosensitive retinal ganglion cells → `PVN`, `POA`, `DMH` | Master 24-hour circadian oscillator synchronizing sleep/consolidation cycles, hormones, and foraging windows with daylight. |
| **Mammillary Bodies** | `MB` | `Glu` | `HPC` (Subiculum via fornix), Tegmental nuclei → `ATN` (mammillothalamic tract) | Relays hippocampal spatial/head-direction and episodic sequences into the Papez consolidation loop (`MB → ATN → Cingulate`). |

### 1.6 The Thalamus — Relays, Transthalamic Routers & Inhibitory Gate

| Nucleus / Structure | Abbr. | Primary Transmitter(s) | Major Inputs → Major Outputs | Core Functional Role |
| :--- | :---: | :---: | :--- | :--- |
| **Lateral Geniculate Nucleus** | `LGN` | `Glu` | Retina (driver), `V1` L6 (modulator), `TRN` → `V1` | First-order visual relay gating retinal streams by arousal and attentional precision. |
| **Medial Geniculate Nucleus** | `MGN` | `Glu` | `IC` (driver), `A1` L6, `TRN` → `A1`, `BLA` (fast fear shortcut!) | First-order auditory relay; ventral division feeds cortex while medial division feeds `BLA` directly for fast threat conditioning. |
| **Ventral Posterolateral / Posteromedial** | `VPL` / `VPM` | `Glu` | Body/face somatosensory & taste (`PBN/NTS` via `VPMpc`) → `S1`, Insula | First-order touch, proprioception, pain, and interoceptive/gustatory relay. |
| **Ventral Anterior & Ventral Lateral** | `VA` / `VL` | `Glu` | `GPi/SNr` (into `VA`), `DN/IN` Cerebellum (into `VL`) → `M1`, `PMC`, `SMA` | Motor-loop closure hubs: `VA` relays Basal Ganglia action disinhibition; `VL` relays Cerebellar forward-model corrections. |
| **Mediodorsal Nucleus** | `MD` | `Glu` | `PFC` L5, `BLA`, `VP`, `SNr` → `dlPFC`, `OFC`, `ACC` | Higher-order executive router maintaining prefrontal working-memory attractor loops and context-dependent rule switching. |
| **Pulvinar** | `Pul` | `Glu` | `SC`, Visual/Parietal cortex L5 → Visual, Parietal & Frontal cortices | Largest higher-order thalamic hub; synchronizes visual-attentional cortical areas and filters salient targets from distractors. |
| **Posterior Medial Complex** | `POm` | `Glu` | `S1` L5, spinal trigeminal, `ZI` (inhib) → `S1`, `S2`, `M1` | Higher-order somatosensory transthalamic router gated by subcortical `ZI` inhibition during active touch/whisking. |
| **Anterior Thalamic Nuclei** | `ATN` | `Glu` | `MB`, `SUB` → Cingulate / Retrosplenial cortex, `EC` | Core head-direction and episodic-memory relay closing the Papez loop between hippocampus and cortex. |
| **Intralaminar Nuclei (incl. `CM-Pf`)** | `ILN` (`CM-Pf`) | `Glu` | `SC`, `PPN`, `RF`, `DN` (cerebellum) → Striatum (`TANs` & MSNs), Cortex | Broadcasts sharp sensory-salience interrupts and cerebellar updates directly into the Basal Ganglia to trigger behavioral switching. |
| **Paraventricular Thalamus** | `PVT` | `Glu` | Hypothalamus (`LH/ARC`), `PBN`, `mPFC` → `NAc`, `BLA`, `CeA`, `BNST` | Translates internal homeostatic/stress states into motivational salience gating across reward (`NAc`) and threat (`CeA`) circuits. |
| **Thalamic Reticular Nucleus** | `TRN` | **`GABA`** | Collaterals from all Thalamocortical & `L6` Corticothalamic axons, `NBM`, `BF` → **Only Thalamus** | **The Brain's Attention & Impedance Gate:** selectively inhibits irrelevant thalamic channels while opening attended sensory/cognitive channels. |
| **Zona Incerta** | `ZI` | **`GABA`** | `M1`, `SC`, `GPi`, `PBN` → Higher-order thalamus (`POm`), `SC`, `PAG`, `MLR` | Rapid subcortical disinhibitory brake gating active sensing, predatory hunting, and transthalamic cortical flow. |

### 1.7 The Basal Ganglia — Disinhibitory Action Selection & 3-Factor RL Switch *(5–15 Hz)*

| Nucleus / Structure | Abbr. | Primary Transmitter(s) | Major Inputs → Major Outputs | Core Functional Role |
| :--- | :---: | :---: | :--- | :--- |
| **Dorsal Striatum (Caudate & Putamen)** | `DS` (`D1`/`D2`) | `GABA` + local `ACh` (`TANs`) | Entire Cortex, `CM-Pf`, `SNc` (`DA`) → `GPi/SNr` (Direct `D1`), `GPe` (Indirect `D2`) | **3-Factor RL Action Evaluator:** Dorsomedial (Caudate) learns flexible goal-directed actions; Dorsolateral (Putamen) consolidates fast motor habits. |
| **Ventral Striatum (Nucleus Accumbens)** | `NAc` | `GABA` | `vmPFC`, `OFC`, `BLA`, `HPC`, `PVT`, `VTA` (`DA`) → `VP`, `LH`, `VTA` | **Limbic-to-Motor Value Interface (Critic/Motivator):** translates predicted outcome value and homeostatic need into approach vigor and effort. |
| **Globus Pallidus externa** | `GPe` | `GABA` | `DS` (`D2`), `STN` → `STN`, `GPi/SNr`, Striatum (arkypallidal feedback) | Central coordinator of the Indirect (`No-Go`) pathway; adjusts competition threshold and broadcasts action-cancellation signals back to striatum. |
| **Subthalamic Nucleus** | `STN` | **`Glu`** | Frontal Cortex (`M1/SMA/IFG/ACC`), `GPe` → `GPi/SNr`, `GPe` | **Hyperdirect Emergency Brake ("Hold Your Horses"):** rapidly excites `GPi/SNr` during conflict or surprise to pause impulsive actions while evidence accumulates. |
| **Globus Pallidus interna** | `GPi` | **`GABA`** (tonic) | `DS` (`D1`), `GPe`, `STN` → `VA/VL` Thalamus, `PPN/MLR`, `LHb` (border cells) | Primary somatic output gate of Basal Ganglia: holds competing motor programs under tonic inhibition and **disinhibits** only the winning action. |
| **Substantia Nigra pars reticulata** | `SNr` | **`GABA`** (tonic) | `DS` (`D1`), `GPe`, `STN` → `SC` (eye/orienting), `VA/MD` Thalamus, `PPN/MLR` | Sister output gate to `GPi`; specifically gates eye movements (`SC`), head orienting, and prefrontal working-memory updates (`MD`). |
| **Ventral Pallidum** | `VP` | `GABA` / `Glu` | `NAc`, `BLA`, `LH` → `MD` Thalamus, `LHb`, `VTA`, `MLR` | Output gate of the limbic/motivational Basal Ganglia loop; encodes hedonic "liking/value state" and drives `LHb` negative-value signals. |

### 1.8 Limbic / Allocortical Value, Context & Episodic Memory Core

| Nucleus / Structure | Abbr. | Primary Transmitter(s) | Major Inputs → Major Outputs | Core Functional Role |
| :--- | :---: | :---: | :--- | :--- |
| **Basolateral Amygdala** | `BLA` | `Glu` (cortex-like) | Sensory cortices, `MGN`, `OFC/mPFC`, `HPC`, `VTA/LC` → `CeA`, `NAc`, `OFC`, `HPC` | Rapid associative binder linking neutral sensory cues to emotional/biological valence (threat or reward); boosts memory consolidation in `HPC`. |
| **Central Amygdala** | `CeA` | `GABA` (striatum-like) | `BLA`, `PBN`, Insula, `PVT` → `PAG`, `LH`, `PVN`, `NTS`, `LC`, `NBM` | Fast defensive/appetitive output switch triggering freezing, autonomic spikes, cortisol, and `LC/NBM` hyper-vigilance. |
| **Bed Nucleus of the Stria Terminalis** | `BNST` | `GABA` / `CRH` | `BLA`, `HPC`, `mPFC`, `PBN` → `PVN`, `LH`, `PAG`, `VTA`, `DRN` | Extended amygdala hub mediating **sustained anticipatory anxiety** under ambiguous or distant threat (slow counterpart to phasic `CeA` fear). |
| **Entorhinal Cortex (Medial & Lateral)** | `EC` (`MEC`/`LEC`) | `Glu` | Multimodal Neocortex, `BLA`, `ATN` ↔ `DG`, `CA3`, `CA1`, `SUB` | Spatial (`MEC` grid cells) and object/temporal (`LEC`) coordinate gateway packaging neocortical states for hippocampal indexing. |
| **Dentate Gyrus** | `DG` | `Glu` | `EC` (L2), `MS` (`ACh`) → `CA3` (mossy fibers) | **Pattern Separator:** ultra-sparse expansion (like `Cb-GrC` and insect `KCs`) orthogonalizing similar experiences to prevent episodic interference. |
| **Hippocampal `CA3`** | `CA3` | `Glu` | `DG`, `EC` (L2), dense `CA3→CA3` recurrence → `CA1` (Schaffer collaterals) | **Recurrent Auto-Associative Attractor (Modern Hopfield Network):** stores one-shot episodic indices and performs pattern completion + replay initiation. |
| **Hippocampal `CA1`** | `CA1` | `Glu` | `CA3` (proximal) + `EC` L3 (distal) + `VTA/LC` → `SUB`, deep `EC`, `mPFC`, `NAc` | **Mismatch Comparator & BTSP Binding Engine:** compares `CA3` memory predictions against live `EC` reality; binds sequences via seconds-scale BTSP & silent traces. |
| **Subiculum** | `SUB` | `Glu` | `CA1`, `EC` → `MB` (fornix), `NAc`, `mPFC`, `EC`, Hypothalamus | Major hippocampal output amplifier distributing compressed episodic predictions and spatial context to cortex, striatum, and Papez loop. |
| **Olfactory Bulb & Piriform Cortex** | `OB` / `PC` | `Glu` / `GABA` | Olfactory epithelium → `PC`, `BLA`, `EC`, `OFC`, `LH` | Evolutionarily oldest chemical sensory system; bypasses thalamus to route odors directly into valence (`BLA`), memory (`EC`), and value (`OFC`). |
| **Claustrum** | `CLA` | `Glu` | Bidirectional dense links with nearly *all* Neocortical areas → Cortex (inhibitory interneurons) | Thin subcortical sheet hypothesized to synchronize cross-modal cortical salience, attentional switching, and slow-wave sleep coordination. |

### 1.9 Neocortical Executive, Interoceptive & Sensorimotor Hubs *(Slow Compression & Covert Simulation)*

| Structure / Hub | Abbr. | Primary Transmitter(s) | Major Inputs → Major Outputs | Core Functional Role |
| :--- | :---: | :---: | :--- | :--- |
| **Primary Sensory Cortices** | `V1`/`A1`/`S1` | `Glu` / `GABA` | `LGN`/`MGN`/`VPL-VPM` ↔ Higher sensory, `Pul`/`POm`, `SC`, `DS` | Hierarchical predictive-coding feature extractors reconstructing polarized ecological regularities across modalities. |
| **Posterior Parietal Cortex** | `PPC` | `Glu` / `GABA` | `V1`/`S1`/`VN`, `Pul` ↔ `PMC`, `dlPFC`, `HPC/EC`, `DS` | Egocentric-to-allocentric coordinate transforms specifying live parallel **spatial affordances** (reach/grasp/navigate targets). |
| **Anterior Insular Cortex** | `AIC` | `Glu` / `GABA` | `VPMpc` (`PBN/NTS`), `BLA`, `ACC` ↔ `ACC`, `OFC`, `CeA`, `NAc` | **Primary Interoceptive Cortex:** integrates bodily signals (pain, hunger, heart rate, gut) with top-down predictions to construct conscious feeling states. |
| **Anterior Cingulate Cortex** | `ACC` (`dACC`) | `Glu` / `GABA` | `AIC`, `OFC`, `dlPFC`, `BLA`, `ATN`, `VTA` → `LC`, `PAG`, `DS`, `STN`, `PMC` | **Conflict, Effort & Allostatic Value Monitor:** tracks prediction error, physical/cognitive effort cost, and pain—driving `LC` exploration and strategy switching. |
| **Orbitofrontal & Ventromedial PFC** | `OFC` / `vmPFC` | `Glu` / `GABA` | Sensory, `OB/PC`, `BLA`, `AIC`, `HPC`, `MD` → `NAc`, `BLA`, `LH`, `VTA`, `DRN` | Computes dynamic, satiety-sensitive **current outcome value** (task-state map) and inhibits obsolete habits when reward contingencies invert. |
| **Dorsolateral Prefrontal Cortex** | `dlPFC` | `Glu` / `GABA` | `PPC`, `ACC`, `OFC`, `MD`, `HPC` ↔ `MD`, `Caudate`, `PMC`, `STN`, `TRN` | Active working-memory maintenance, abstract rule/goal biasing, and top-down **covert simulation / planning** before motor commitment. |
| **Premotor & Supplementary Motor Areas** | `PMC` / `SMA` | `Glu` / `GABA` | `PPC`, `dlPFC`, `ACC`, `VA/VL` → `M1`, `DS`, `STN`, `PN`, Spinal cord | Affordance competition arena (`PMC` = externally cued actions; `SMA` = internally timed learned sequences) before final motor execution. |
| **Primary Motor Cortex** | `M1` | `Glu` / `GABA` | `PMC/SMA`, `S1`, `VL` → Spinal cord (`SC-CPG`), `PN`, `RN`, `DS`, `STN` | High-precision descending motor-setpoint and fine-dexterity controller broadcasting continuous efference copies (`L5`) to cerebellum and striatum. |

---

## Part 2 — Macro-Scale System Maps of the Brain (Information Flow)

### 2.1 The Grand Unified Whole-Brain Information-Flow Architecture

Rather than a flat tangle of wires, read this system map as **five interlocking feedback loops operating across nested timescales**—from sub-10 ms spinal mechanics at the bottom to slow neocortical consolidation and covert planning at the top.

```mermaid
flowchart TD
    subgraph WORLD["PHYSICAL WORLD & SHARED EMBODIED CHASSIS"]
        BODY["Muscles, Soft Mechanics, Viscera, Exteroceptors & Interoceptors"]
    end

    subgraph EXEC["1. CAUDAL EXECUTOR (100-500 Hz | Spinal & Brainstem Reflexes)"]
        CPG["Spinal CPGs & Motoneurons"]
        BMOT["Brainstem Motor: MLR, RF, VN, RN, SC (Orienting/Escape)"]
        PAG["PAG Survival Columns (Freeze / Flee / Fight)"]
    end

    subgraph CB["2. CEREBELLAR FORWARD MODEL (~50-200 Hz | Supervised Calibration)"]
        PN["Pontine Nuclei (Efference Copy)"]
        CBCTX["Cerebellar Cortex: Granule Expansion -> Purkinje Readout"]
        IO["Inferior Olive (Sensory Prediction Error)"]
        DCN["Deep Cerebellar Nuclei (DN / IN / FN)"]
    end

    subgraph HOMEO["3. HOMEOSTATIC & NEUROMODULATORY CORE (Continuous + Slow Allostasis)"]
        VISC["Interoceptive Alarm: NTS, Area Postrema, Parabrachial (PBN)"]
        HYPO["Hypothalamus: ARC (Fuel), LH (Forage), VMH (Defense), PVN (Stress), POA/SCN"]
        AMYG["Amygdala Value & Threat: BLA -> CeA / BNST"]
        ANTI["Anti-Reward Brake: Lateral Habenula (LHb) -> RMTg (GABA)"]
        MOD["Global Neuromodulators: VTA/SNc (DA), LC (NE), NBM/MS (ACh), DRN (5-HT)"]
    end

    subgraph BG["4. BASAL GANGLIA SELECTION SWITCH (5-15 Hz | 3-Factor RL)"]
        STR["Striatum: Dorsal (Caudate/Putamen D1/D2) & Ventral (NAc)"]
        GPE_STN["Indirect & Hyperdirect Brakes: GPe & STN (No-Go / Emergency Stop)"]
        OUT_BG["Tonic Inhibitory Gate: GPi / SNr / VP (Disinhibits Winner)"]
    end

    subgraph THAL["5. THALAMIC ROUTING BUS & PRECISION GATE"]
        FO["First-Order Relays: LGN, MGN, VPL/VPM"]
        HO["Higher-Order & Motor/Limbic Relays: VA/VL, MD, Pulvinar, ATN, CM-Pf, PVT"]
        TRN["Inhibitory Precision Shell: TRN & Zona Incerta (GABA)"]
    end

    subgraph MEM["6. EPISODIC INDEXING & REPLAY (Seconds -> Sleep)"]
        EC["Entorhinal Cortex (MEC Grid / LEC Context)"]
        HPC["Hippocampus: DG (Sparse) -> CA3 (Hopfield) -> CA1 (BTSP/Mismatch) -> SUB"]
        PAPEZ["Papez Relay: Mammillary Bodies (MB)"]
    end

    subgraph CTX["7. NEOCORTEX (Slow Predictive Compression & Covert Simulation)"]
        SENS_C["Sensory & Affordance Cortex: V1/A1/S1 -> PPC"]
        INTERO_C["Allostatic & Value Cortex: Insula (AIC), ACC, OFC / vmPFC"]
        EXEC_C["Executive & Motor Cortex: dlPFC -> PMC/SMA -> M1"]
    end

    %% Sensory & Interoceptive Inflow
    BODY -- "Exteroception (Vision, Sound, Touch)" --> FO
    BODY -- "Fast Orienting / Proprioception" --> BMOT
    BODY -- "Sensory Error & Proprioception" --> IO
    BODY -- "Viscera, Pain, Blood Fuel" --> VISC

    %% Homeostatic & Neuromodulatory Core
    VISC --> HYPO
    VISC --> AMYG
    VISC -- "Pain/Visceral Interoception" --> FO
    HYPO --> PAG
    HYPO -- "Metabolic Drive & Self-Tuition" --> MOD
    HYPO --> AMYG
    AMYG -- "Fast Threat / Autonomic Trigger" --> PAG
    AMYG --> HYPO
    AMYG -- "Learned Cue Valence" --> STR
    AMYG --> INTERO_C
    OUT_BG -- "Value-State / Omission" --> ANTI
    HYPO --> ANTI
    ANTI -- "Inhibits DA / Modulates 5-HT" --> MOD

    %% Global Broadcasts
    MOD -- "DA (RPE) gates D1/D2 3-Factor RL" --> STR
    MOD -- "NE (Surprise) / ACh (Precision) / 5-HT (Horizon)" --> CTX
    MOD -- "DA / NE / ACh (Tagging & Theta/Replay)" --> HPC
    MOD -- "Arousal & Gate Modulation" --> TRN

    %% Thalamic Relay & Gating
    FO --> SENS_C
    FO -- "Fast Auditory Threat" --> AMYG
    TRN -- "GABAergic Attention & Channel Gate" --> FO
    TRN -- "GABAergic Transthalamic Gate" --> HO
    HO <--> CTX
    HO -- "Salience Interrupt (CM-Pf) & Homeostasis (PVT)" --> STR

    %% Cortical Flow
    SENS_C -- "Parallel Affordances" --> EXEC_C
    SENS_C --> INTERO_C
    SENS_C --> EC
    INTERO_C -- "Allostatic Goals, Effort & Value" --> EXEC_C
    INTERO_C -- "Conflict / Uncertainty Drive" --> MOD
    INTERO_C -- "Top-Down Appraisal" --> AMYG
    INTERO_C --> HYPO
    EXEC_C -- "Layer 5 Transthalamic Driver" --> HO
    EXEC_C -- "Layer 6 Modulator" --> TRN

    %% Basal Ganglia Action Selection Loop
    SENS_C --> STR
    INTERO_C --> STR
    EXEC_C -- "Candidate Actions" --> STR
    EXEC_C -- "Conflict -> Hyperdirect Stop" --> GPE_STN
    STR -- "Direct Go (-)" --> OUT_BG
    STR -- "Indirect No-Go (-)" --> GPE_STN
    GPE_STN -- "Brake (+)" --> OUT_BG
    OUT_BG -- "Disinhibits Winning Cortical Loop (-)" --> HO
    OUT_BG -- "Disinhibits Brainstem Action (-)" --> BMOT

    %% Cerebellar Loop
    EXEC_C -- "Efference Copy (L5)" --> PN
    PN --> CBCTX
    IO -- "Climbing-Fiber Teaching Error" --> CBCTX
    CBCTX -- "Predictive Correction (-)" --> DCN
    DCN -- "Forward-Model Refinement" --> HO
    DCN -- "Fast Posture/Trajectory Trim" --> BMOT

    %% Hippocampal Episodic & Replay Loop
    INTERO_C <--> EC
    EXEC_C <--> EC
    EC --> HPC
    HPC -- "Awake SWR Burst Replay & Sleep Consolidation" --> EC
    HPC --> PAPEZ
    PAPEZ --> HO
    HPC -- "Contextual Gate" --> STR
    HPC --> AMYG

    %% Descending Motor Execution
    EXEC_C -- "Motor Setpoints" --> CPG
    EXEC_C --> BMOT
    PAG --> BMOT
    BMOT --> CPG
    CPG -- "Forces & Active Sensing" --> BODY
```

---

### 2.2 Five Zoomed-In Canonical Loops *(Exact Signs & Mechanism)*

To make the macro map crystal clear for engineering translation, here are the **5 core sub-circuits** isolated with explicit excitatory (`+`) and inhibitory (`-`) logic.

#### Circuit A — Basal Ganglia Disinhibitory Switch + Anti-Reward TD Circuit
*How the brain selects one winner among competing parallel actions without hard-coded priority rules, and computes signed temporal-difference error $\delta_t$* (Redgrave et al., 1999; Hikosaka et al., 2008; Grillner & Robertson, 2016):

```mermaid
flowchart LR
    CTX["Cortex & Limbic Inputs (Competing Action Proposals)"] -- "+ Glu" --> D1["Striatum D1-MSN (Direct Go)"]
    CTX -- "+ Glu" --> D2["Striatum D2-MSN (Indirect No-Go)"]
    CTX -- "+ Glu (Fast Conflict)" --> STN["STN (Hyperdirect Global Stop)"]

    D1 -- "- GABA (Disinhibits Winner)" --> GPI["GPi / SNr (Tonically Active GABA Brake)"]
    D2 -- "- GABA" --> GPE["GPe (GABA)"]
    GPE -- "- GABA" --> STN
    STN -- "+ Glu (Boosts Brake)" --> GPI

    GPI -- "- Tonic GABA (Released ONLY for Winner)" --> THAL["VA/VL/MD Thalamus & SC/MLR"]
    THAL -- "+ Glu (Executes Action / Updates WM)" --> CTX

    VTA_G["VTA Local GABA (Expected Value V_t)"] -- "- Subtracts Prediction" --> DA["VTA / SNc Dopamine (Signed TD Error delta_t)"]
    REW["Hypothalamus / PPN / SC (Actual Outcome r_t)"] -- "+ Actual Salience" --> DA
    LHB["Lateral Habenula (Omission / Punishment)"] -- "+ Glu" --> RMTG["RMTg (GABA)"]
    RMTG -- "- Pauses DA (Negative RPE)" --> DA

    DA -- "+ Excites D1 (LTP on Go)" --> D1
    DA -- "- Inhibits D2 (LTD on No-Go)" --> D2
```

#### Circuit B — Cerebro–Cerebellar Efference-Copy Forward Model Loop
*How the brain calibrates body kinematics and physical timing online using supervised prediction errors* (Doya, 1999; Ito, 2008):

```mermaid
flowchart LR
    M1["Motor / Premotor / PFC (Layer 5 Command Copy)"] -- "+ Mossy Input" --> PN["Pontine Nuclei"]
    BODY_S["Proprioception & Vestibular State"] -- "+ State Context" --> GRC["Granule Cells (~50B Sparse Expansion)"]
    PN -- "+ Mossy Fibers" --> GRC
    GRC -- "+ Parallel Fibers (Plastic Weights)" --> PC["Purkinje Cells (Predictive Readout)"]

    IO["Inferior Olive (Actual vs Predicted Sensory Error)"] -- "+ Climbing Fiber (Complex Spike Teacher)" --> PC
    PC -- "- Inhibitory Sculpting" --> DCN["Deep Cerebellar Nuclei (DN / IN / FN)"]
    PN -- "+ Baseline Drive" --> DCN
    DCN -- "- Cancels Predicted Error" --> IO
    DCN -- "+ Online Calibration" --> VL["VL Thalamus & Brainstem (RN/VN)"]
    VL -- "+ Corrected Setpoint / Timing" --> M1
```

#### Circuit C — Homeostatic, Allostatic & Neuromodulatory Core
*How metabolic precariousness + slow memory produce low-dimensional affective broadcast rails (`DA`, `NE`, `ACh`, `5-HT`) and survival reflexes* (Swanson, 2000; Barrett & Simmons, 2015; Doya, 2002):

```mermaid
flowchart TD
    GUT["Body Fuel, Blood Osmolality, Pain & Viscera"] --> NTS["NTS / Area Postrema / Parabrachial (PBN)"]
    NTS --> ARC["Hypothalamus ARC (AgRP Hunger vs POMC Satiety) & PVN (Stress)"]
    NTS --> CEA["Central Amygdala (CeA) & BNST"]
    NTS --> INS["Anterior Insula (Interoceptive Map) -> ACC (Effort / Conflict)"]

    ARC --> LH["Lateral Hypothalamus (Orexin Foraging Drive) & VMH (Defense)"]
    LH --> PAG["PAG Survival Columns (Freeze / Flee / Fight)"]
    CEA --> PAG

    INS <--> OFC["OFC / vmPFC (Current Satiety-Sensitive Value)"]
    OFC <--> BLA["Basolateral Amygdala (Cue-Valence Memory)"]
    BLA --> CEA

    LH --> DA["VTA / SNc (DA: TD Error & Vigor)"]
    INS --> LC["Locus Coeruleus (NE: Surprise / Exploration)"]
    BLA --> NBM["NBM / MS (ACh: Precision & Plasticity Gate)"]
    OFC --> DRN["Raphe Nuclei (5-HT: Patience / Discount Horizon)"]
    LH --> LHB["LHb -> RMTg (Disappointment Brake)"]
    LHB -- "Suppresses DA / Biases 5-HT" --> DA
    LHB --> DRN
```

#### Circuit D — Hippocampal–Entorhinal Episodic Indexing, BTSP & Replay Loop
*How the brain binds one-shot sequences across seconds (`BTSP`), holds silent minutes-long eligibility tags, and replays winning trajectories during awake rest and sleep* (Bittner et al., 2017; Brzosko et al., 2022; Buzsáki, 2019):

```mermaid
flowchart LR
    NEO["Neocortical Sensory / Executive States"] <--> EC["Entorhinal Cortex (MEC Space + LEC Events)"]
    EC -- "L2 Perforant Path" --> DG["Dentate Gyrus (Sparse Pattern Separation)"]
    DG -- "Mossy Fibers" --> CA3["CA3 (Recurrent Modern-Hopfield Attractor)"]
    CA3 -- "Schaffer Collaterals (Proximal)" --> CA1["CA1 (Mismatch Comparator + BTSP Write-In)"]
    EC -- "L3 Direct Path (Distal Plateau Trigger)" --> CA1
    CA1 --> SUB["Subiculum (Output Amplifier)"]
    SUB -- "Deep EC Back-Projection (Awake SWR & Sleep Replay)" --> EC
    SUB -- "Fornix" --> MB["Mammillary Bodies -> ATN -> Cingulate/PFC (Papez Loop)"]
    MOD_H["MS (ACh Theta) + VTA (DA) + LC (NE)"] -- "Gates Encoding vs Replay & Silent-Tag Capture" --> CA1
```

#### Circuit E — Transthalamic Routing & TRN/ZI Precision Gate
*Why cortical areas talk to each other through higher-order thalamus rather than only directly—giving subcortical survival and attention circuits a master routing switch* (Sherman & Guillery, 2006, 2013):

```mermaid
flowchart LR
    PER["Subcortical Periphery (Retina / Cochlea / Skin)"] -- "Driver" --> FO["First-Order Thalamus (LGN / MGN / VPL)"]
    FO -- "Driver" --> C1["Lower Cortical Area (e.g., V1 / S1)"]
    C1 -- "Layer 5 Driver (Efference Copy of Cortical Output)" --> HO["Higher-Order Thalamus (Pulvinar / POm / MD)"]
    HO -- "Driver (Gated Cortico-Cortical Routing)" --> C2["Higher Cortical Area (e.g., PPC / PFC)"]
    C1 -. "Layer 6 Modulator" .-> FO
    C2 -. "Layer 6 Modulator" .-> HO
    C2 -- "Top-Down Attention Bias" --> TRN["Thalamic Reticular Nucleus (TRN) & Zona Incerta (GABA)"]
    SUB_G["Basal Ganglia (GPi/SNr), NBM (ACh), LC (NE)"] --> TRN
    TRN -- "- Selective Channel Inhibition / Precision Gate" --> FO
    TRN -- "- Selective Transthalamic Gating" --> HO
```

---

## Part 3 — Cross-Referencing with Systems Biology & Existing Grand-Synthesis Research

### 3.1 The Researchers Who Mapped the Brain's Macro-Architecture Across Evolution & Computation

Several landmark research programs have attempted this exact bridge—connecting evolutionary systems biology to a top-level wiring plan of brain nuclei:

| Researcher(s) & Key Work | Core System-Level Blueprint | What It Explains About How the Brain Computes |
| :--- | :--- | :--- |
| **Paul Cisek** (2019, *Attention, Perception, & Psychophysics*; 2022, *Phil. Trans. R. Soc. B*) — ***Phylogenetic Refinement*** | Traces vertebrate brain nuclei step-by-step from unicellular chemotaxis $\to$ bilaterian nutrient/escape loops $\to$ chordate hypothalamus + tectum $\to$ vertebrate basal ganglia + pallium $\to$ mammalian neocortex. Explicitly refutes Paul MacLean's literal "Triune Brain" (stacked reptile/mammal layers); instead, ancestral loops *subdivide and specialize* like branching phylogenetic control systems. | Proves the brain is **not** a "perception $\to$ cognition $\to$ action" pipeline—it is a parallel stack of *affordance-driven closed-loop feedback controllers* refined over 500 million years. |
| **Larry W. Swanson** (*Brain Architecture*, 2000/2012) & **Swanson, Hahn & Sporns** (*PNAS*, 2024, 2025) — ***Four-Systems & Tripartite Connectome Plan*** | Mapped every macroscopic mammalian brain nucleus into **4 interacting systems** (*Sensory*, *Motor*, *Cognitive*, *Behavioral State*) and recently validated via graph theory on full mammalian connectomes a **Tripartite Architecture**: a symmetric pair of Rostral Controller modules (forebrain + midbrain) governing a single Caudal Executor module (hindbrain + spinal cord). | Gives the cleanest high-level engineering flatmap of the entire CNS—confirming that "cognition" and "behavioral state" are tightly braided inside the rostral controller above an autonomous caudal executor. |
| **Sten Grillner & Brita Robertson** (2016, *Current Biology*) — ***The 500-Million-Year Lamprey Blueprint*** | Demonstrated that the jawless lamprey (which split from our lineage ~560 Mya) **already possesses** the complete vertebrate micro-blueprint: Direct (`D1`) & Indirect (`D2`) Basal Ganglia, `SNc` dopamine, `LHb`, Hypothalamus, Optic Tectum (`SC`), motor Pallium (proto-cortex), and spinal CPGs. | Identifies the exact **evolutionary MVP** of vertebrate intelligent control: everything added by mammals was built by duplicating and expanding these conserved modular loops (*exaptation*). |
| **Kenji Doya** (1999, 2000, 2002, *Neural Networks*) — ***Tri-Algorithm Brain & Neuromodulator Meta-Learning*** | Mapped the brain's three great macro-structures to three orthogonal learning paradigms: **Cerebellum = Supervised Learning**, **Basal Ganglia = Reinforcement Learning**, **Cortex = Unsupervised Representation Learning**—and mapped the 4 neuromodulators to RL meta-parameters: **`DA` = TD error ($\delta$)**, **`5-HT` = discount horizon ($\gamma$)**, **`NE` = exploration temperature ($\beta$)**, **`ACh` = learning rate / precision ($\alpha$)**. | Explains *why* the brain refuses to use one uniform network—each learning problem (physics calibration vs. delayed reward vs. statistical compression) demands a distinct physical circuit topology. |
| **Peter Redgrave, Tony Prescott & Kevin Gurney** (1999, *Neuroscience*) — ***The Basal Ganglia Selection Switch*** | Framed the vertebrate Basal Ganglia as a centralized conflict-resolution switch solving the "selection problem" when parallel sensorimotor systems (tectum, amygdala, hypothalamus, cortex) compete for one shared body. | Explains why vertebrates evolved tonic GABAergic inhibition (`GPi/SNr`) + selective disinhibition rather than brittle hard-coded Brooks subsumption priorities. |
| **Okihide Hikosaka & Masayuki Matsumoto** (2007–2009) + **Thomas Jhou** (2009) — ***The `LHb → RMTg ⊣ DA` Anti-Reward Loop*** | Discovered how unexpected punishment or missing reward activates the Lateral Habenula (`LHb`), driving GABAergic `RMTg` neurons to slam the brakes on `VTA/SNc` dopamine—complementing `VTA` GABA predictive subtraction (Cohen et al., 2012). | Exposes the exact biological circuit computing **signed negative prediction error** and driving frustrative behavioral abandonment (corresponding directly to Layer 1's W-curve valley). |
| **David Leopold & Bruno Averbeck** (2022, *Phil. Trans. R. Soc. B*) — ***Self-Tuition*** | Proposed that ancient hypothalamic/brainstem circuits act as an internal "tutor" whose homeostatic drives continuously bias what the neocortex and basal ganglia attend to and learn throughout life. | Bridges autopoietic homeostasis directly to cortical representation learning—explaining how a brain trains itself without external labels. |
| **Murray Sherman & R. W. Guillery** (2006, 2013) — ***Transthalamic Driver/Modulator Architecture*** | Showed that cortical areas communicate not only directly, but *through higher-order thalamic relays* driven by Layer 5 efference copies and gated by `TRN` and subcortical inhibition (`ZI`/`GPi`). | Explains how every cortical sensory message carries an embedded **motor/action context** and how subcortical salience can dynamically re-route cortical communication. |
| **Randall O'Reilly & Michael Frank** (*PBWM*, 2006) & **Chris Eliasmith** (*Spaun*, *Science* 2012) | Built working multi-nuclei neural models where Basal Ganglia `Go/No-Go` disinhibition selectively gates not only physical limbs, but also **what gets latched into or cleared from Prefrontal Working Memory**. | Demonstrates that "working memory" and "motor action selection" run on the **exact same Basal Ganglia gating hardware**. |

---

### 3.2 Direct Cross-Reference: Systems Biology Ladder (Tiers 1–9) $\longleftrightarrow$ Mammalian Brain Nuclei

Aligning the evolutionary tiers from [`Systems_Biology_Active_Learning_Atlas.md`](./Systems_Biology_Active_Learning_Atlas.md) against the mammalian nuclei of Part 1 reveals a striking architectural principle: **mammalian brains never discarded single-cell or invertebrate control motifs—they instantiated them as dedicated macroscopic nuclei.**

| Systems Biology Tier & Motif | Mammalian Brain Nucleus Homolog / Functional Equivalent | How the Mammalian Brain Preserves & Scales the Motif |
| :--- | :--- | :--- |
| **Tier 1–2 (*E. coli*):** Metabolic precariousness + `CheR/CheB` integral-feedback baseline subtraction | **Hypothalamus (`ARC`/`PVN`/`POA`) + `NTS` + Sensory Adaptation + `VTA-GABA` subtraction** | `ARC` (`AgRP`/`POMC`) monitors fuel deficit; `VTA-GABA` subtracts predicted reward so `DA` reports pure surprise ($\delta_t$), just as `CheR/CheB` subtracts background concentration so *E. coli* tracks $dC/dt$. |
| **Tier 3 (*Amoeba* & *Stentor*):** Endogenous `Ras/Actin` oscillator + `LEGI` lateral inhibition + 4-stage avoidance escalation | **Spinal/Brainstem CPGs + `SC` spatial competition + `PAG` defensive columns** | Locomotion still starts from endogenous oscillators (`SC-CPG` driven by `MLR`); `SC` runs `LEGI`-like local excitation + surround inhibition for target lock; `PAG` escalates `freeze → flee → fight` as threat integrates. |
| **Tier 4 (*Physarum*):** Morphological physical reservoir & shear-gated flow memory | **Compliant Musculoskeletal Body + Spinal Reflexes + Slow Structural Remodeling** | Passive tendon elasticity and spinal stretch reflexes absorb sub-10 ms perturbations physically before brain loops react; long-term structural spine/axonal remodeling mirrors tube-diameter memory. |
| **Tier 5 (*C. elegans*):** Gut insulin (`INS-1`) flipping sensory neuron valence (`approach ↔ avoid`) | **Hypothalamus (`ARC`/`LH`) $\to$ `PVT` / `OFC` / `BLA` / `NAc` metabolic gating** | Satiety and hunger hormones (`ghrelin`, `leptin`, `insulin`) gate `VTA`, `PVT`, `BLA`, and `OFC` so the *exact same* food cue shifts from high approach vigor when hungry to indifference/avoidance when sated. |
| **Tier 6 (*Aplysia*):** Presynaptic $\text{Ca}^{2+}/\text{CaM} \times \text{5-HT}$ coincidence (`AC-AplA`) + anti-drift (`AC-AplC`) + `CREB` ratchet | **Striatal `D1/D2` MSNs (`AC5` anti-drift!) + `BLA` associative synapses** | Mammalian striatum expresses the direct ortholog of `AC-AplC` (**`AC5`**) alongside `D1/D2` receptors to enforce tight dopamine-gated 3-factor credit assignment without unrewarded Hebbian drift. |
| **Tier 7 (*Drosophila*):** Parallel Innate (`LH`) vs. Plastic (`MB`) + Sparse `KC` expansion + Compartmentalized `DAN` + `MBON → DAN` TD loop | **Subcortical Reflex (`SC`/`PAG`) vs. Cortex/BG + Cerebellar `GrC` & Hippocampal `DG` + Striato-Nigro-Striatal Spirals + `VP/GPi → LHb → RMTg ⊣ VTA`** | Evolution re-invented sparse expansion (`GrC`, `DG`, `PC`) and recurrent value feedback (`NAc/VP → LHb/VTA`) to separate patterns cleanly and bootstrap multi-step TD credit across delayed cues. |
| **Tier 8 (*Octopus*):** 8 semi-autonomous co-attached peripheral arm controllers + central Vertical Lobe LTP | **Spinal Limb Microcircuits (`SC-CPG`) + Cerebellar Microzones + Hippocampal `CA3/CA1` LTP** | Each limb runs autonomous closed-loop kinematics while central forebrain memory sets low-dimensional targets, learning rates, and global strategies. |

---

## Part 4 — Overlaying the 72 Engineering Techniques onto the Brain Graph

Projecting the engineering techniques from [`Systems_Biology_Active_Learning_Atlas.md`](./Systems_Biology_Active_Learning_Atlas.md) directly onto the mammalian nuclei map immediately reveals **a clean computational order hidden inside the anatomy**—and shows exactly where modern AI methods sit relative to the whole system.

### 4.1 Subsystem-by-Subsystem Technique Overlay Table

| Brain Macro-Subsystem | Core Nuclei | Biological Learning Rule | Exact Engineering Techniques from Part 1 That Realize It | Where Modern AI (VLM / VLA / LBM / JEPA) Fits |
| :--- | :--- | :--- | :--- | :--- |
| **1. Peripheral Execution & Body** | `SC-CPG`, `VN`, `RF`, `MLR`, `SC`, Muscles | Fast mechanical compliance + reflex adaptation | **Morphological Computation**, **Soft PRC**, **Impedance Control**, **Feldman $\lambda$-Equilibrium Point**, **CPGs**, **Braitenberg Taxis**, **Visuomotor/Tactile Servoing**, **Whole-Body QP Control** | *Almost absent in VLMs/VLAs* (only touched by low-level sim-to-real RL / RMA / WBC). |
| **2. Forward Physics Calibrator** | `PN`, `Cb-GrC`, `Cb-PC`, `DCN`, `IO` | Supervised sensory-prediction-error correction | **Efference Copy**, **Online System ID / RLS**, **Kalman Filtering (EKF/UKF)**, **Adaptive Control (MRAC)**, **Sparse Random Expansion**, **Perceptual Control Theory (PCT)** | **RMA** (fast extrinsic ID) and action-conditioned **JEPA** predictors touch this—but remain frozen offline. |
| **3. Homeostatic Survival & Affect Core** | `NTS`, `AP`, `PBN`, `ARC`, `LH`, `VMH`, `PVN`, `POA`, `PAG`, `BLA/CeA/BNST`, `AIC` | Intrinsic viability error + interoceptive allostasis | **Autopoiesis**, **Viability Theory**, **Homeostatic RL (Keramati & Gutkin)**, **Ashby Ultrastability**, **Control Barrier Functions (CBFs)**, **Interoceptive Allostasis**, **Somatic Markers** | **Completely missing** from frontier VLMs, VLAs, LBMs, and JEPA! |
| **4. Neuromodulatory Meta-Controller** | `VTA/SNc`, `LHb/RMTg`, `LC`, `NBM/MS`, `PPN`, `DRN` | Signed TD subtraction + uncertainty/precision broadcasting | **Doya Meta-RL Parameters ($\delta, \beta, \alpha, \gamma$)**, **Precision Weighting**, **Integral Baseline Subtraction**, **Plastic S / Inv-U / U / W Gain Curves**, **Artificial Curiosity / Learning Progress** | **Completely missing** from frozen foundation models (partially emulated only via static sampling temperature). |
| **5. Action-Selection & Habit Switch** | `DS` (`D1/D2`), `NAc`, `GPe`, `STN`, `GPi/SNr`, `VP` | 3-factor dopamine-gated RL + disinhibitory competition | **Affordance Competition**, **3-Factor Plasticity (`e-prop` / R-STDP)**, **TD($\lambda$) Eligibility Traces**, **Options / Unlabeled Skill Prototypes (OaK)**, **DMPs**, **Homeostatic Synaptic Scaling** | **Diffusion Policy / ACT / LBM** can act as an *initial motor chord prior* here—if kept plastic underneath! |
| **6. Transthalamic Routing & Attention Bus** | `LGN/MGN/VPL`, `VA/VL`, `MD`, `Pul`, `POm`, `CM-Pf`, `PVT`, `TRN`, `ZI` | Driver vs. modulator routing + selective GABAergic gating | **Impedance-Mismatch Boundary Gates** (from [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md)), **Dynamic Precision Gating**, **Selective State-Space Gating (Mamba)**, **Active Sensing** | Analogous to **Cross-Attention Routing** and **Mamba selective gating**, but physically wired to subcortical survival states. |
| **7. Episodic Index & Replay Engine** | `EC`, `DG`, `CA3`, `CA1`, `SUB`, `MB`, `ATN` | One-shot `BTSP` + silent synaptic tagging + SWR replay | **Modern Hopfield Networks (`CA3`)**, **BTSP One-Shot Binding (`CA1`)**, **Synaptic Tagging & Capture (STC)**, **Complementary Learning Systems (CLS)**, **Experience Replay**, **Titans / TTT Surprise-Gated Online Memory** | **Titans / TTT** and **RAG / Episodic Memory** approximate pieces of this, but lack reward-triggered awake burst consolidation. |
| **8. Slow Generative Cortex & Covert Planner** | `V1/A1/S1`, `PPC`, `ACC`, `OFC`, `dlPFC`, `PMC/SMA`, `M1` | Slow predictive coding + offline sleep consolidation | **Predictive Coding**, **JEPA / PMAX**, **Thousand Brains / Monty Reference Frames**, **Active Inference (Expected Free Energy)**, **Covert Rollout (MPC / Dreamer)**, **Cascade Consolidation**, **Continual Backprop** | **THIS is where VLMs, VLAs, JEPA/PMAX, and LLM Planners actually belong**—slow, asynchronous, semantic/predictive priors sitting *above* plastic loops 1–7! |

---

### 4.2 Annotated Technique-Overlay Architecture Diagram

Look how cleanly the entire chaotic mass of 72 brain nuclei organizes into **8 clean computational blocks** once we overlay the engineering techniques:

```mermaid
flowchart TD
    B8["NEOCORTEX: Predictive Coding + JEPA/PMAX Latents + Covert MPC / Async VLM Priors"]
    B7["HIPPOCAMPUS (DG/CA3/CA1): Sparse Expansion + Modern Hopfield + BTSP + Silent-Tag Awake Replay"]
    B6["THALAMUS & TRN/ZI: Impedance-Bounded Precision Gate + Transthalamic Routing Bus"]
    B5["BASAL GANGLIA (D1/D2/STN/GPi): Affordance Competition + 3-Factor e-prop + Options / Unlabeled Skills"]
    B4["NEUROMODULATORS (VTA/LHb/LC/NBM/DRN): Signed TD + Plastic S/Inv-U/U/W Curves + Doya Meta-RL"]
    B3["HYPOTHALAMUS / NTS / AMYGDALA / PAG: Homeostatic RL + Interoceptive Allostasis + CBF Survival Shield"]
    B2["CEREBELLUM (PN/GrC/PC/DCN/IO): Efference-Copy Online RLS Forward Model + Supervised Error Calibration"]
    B1["SPINAL CPGs & BODY: Endogenous Oscillators + Morphological Soft PRC + Feldman Lambda Setpoints"]

    B8 <--> B6
    B8 <--> B7
    B7 -- "Replay & Contextual Bias" --> B5
    B7 -- "Consolidation Replay" --> B8
    B8 -- "Candidate Actions & Conflict" --> B5
    B6 <--> B5
    B5 -- "Disinhibitory Setpoints" --> B6
    B5 -- "Action Release" --> B1
    B8 -- "Efference Copy" --> B2
    B2 -- "Physics Calibration" --> B6
    B2 -- "Fast Trim" --> B1
    B3 -- "Metabolic Stakes & Self-Tuition" --> B4
    B3 -- "Emergency CBF Reflex (PAG)" --> B1
    B3 -- "Interoception" --> B8
    B4 -- "DA / NE / ACh / 5-HT Plasticity & Gain Rails" --> B5
    B4 --> B7
    B4 --> B8
    B4 --> B6
    B1 -- "Sensory Prediction Error" --> B2
    B1 -- "Pain / Fuel / Exteroception" --> B3
    B1 -- "Polarized Sensory Stream" --> B6
```

> [!IMPORTANT]
> **The Big Structural Revelation:** The brain does **not** solve intelligence with one giant end-to-end differentiable stack. Instead, it separates **four orthogonal learning problems** that interfere catastrophically if mixed in one weight matrix:
> 1. **Fast Physics & Body Kinematics** (`Cerebellum` = supervised efference-copy forward models),
> 2. **Reward-Gated Action Selection & Habit Compression** (`Basal Ganglia` = 3-factor disinhibitory RL),
> 3. **One-Shot Episodic Memory & Delayed-Credit Replay** (`Hippocampus` = sparse Hopfield + BTSP + silent-tag replay), and
> 4. **Slow Statistical World Regularity & Covert Simulation** (`Neocortex` = predictive compression + offline consolidation)—
> all steered by **one autonomous Homeostatic-Neuromodulatory Tutor** (`Hypothalamus + Brainstem Amines`) so the organism never needs an external reward engineer or prompt!

---

## Part 5 — The Irreducible Active-Learning MVP (The "Lamprey + Hippocampal-Lite" Recipe)

If we strip away primate-specific cortical expansion, redundant sensory relays, and language—keeping **only** the minimal set of interacting blocks required for a genuinely autonomous, continually plastic, zero-oracle embodied agent capable of **self-calibration, homeostatic survival, online habit formation, and delayed-gratification credit assignment**—the entire brain simplifies to **6 irreducible blocks** (5 mandatory core blocks + 1 optional asynchronous cortex).

### 5.1 The 6-Block Irreducible Active-Learning MVP

```mermaid
flowchart TD
    ENV["SHARED EMBODIED CHASSIS + CHAOTIC WORLD PHYSICS"]

    M1["BLOCK 1: Co-Attached Local Forward Loops (100+ Hz | Spinal CPG + Cerebellum) -- Endogenous Oscillator + Integral Baseline Subtractor + Efference-Copy RLS Forward Model + Setpoint Tracker"]
    M2["BLOCK 2: Homeostatic & Anti-Reward Core (Continuous | Hypothalamus + PAG + LHb/RMTg) -- Drifting Viability h_t + Pain CBF Reflex + Signed TD Error (Actual Delta D - Bootstrapped V_t)"]
    M3["BLOCK 3: 4-Rail Neuromodulatory Broadcast Bus (Continuous + Slow Meta-Plasticity | VTA, LC, NBM, DRN) -- Plastic S / Inv-U / U / W Curves outputting DA (delta), NE (explore), ACh (precision/alpha), 5-HT (horizon/gamma)"]
    M4["BLOCK 4: Sparse Disinhibitory Skill Selector (5-15 Hz | Granule/KC + Basal Ganglia D1/D2/STN/GPi) -- Sparse Expansion -> Competing Unlabeled Skill Slots (#01..#N) + Anti-Drift 3-Factor Eligibility + Turrigiano Scaling"]
    M5["BLOCK 5: Silent-Tag Episodic Buffer & Awake Burst Replay (1-5 Hz + Reward Bursts | Hippocampus CA3/CA1) -- Compact Modern-Hopfield Trajectory Buffer + Minutes-Long Silent Tags -> Retroactive Credit on Breakthrough"]
    M6["BLOCK 6 (OPTIONAL): Async Covert Simulator & Semantic Advisor (0.2-2 Hz | Neocortex / VLM / JEPA) -- Wake-on-Surprise Goal Bias + Covert Motor-Gated Rollouts + Offline Sleep Priors"]

    ENV -- "Polarized Sensors & Proprioception" --> M1
    ENV -- "Viability Drift, Hunger, Pain & Surprise" --> M2
    M1 -- "Local Efference-Copy Surprise e_i" --> M2
    M2 -- "Signed Homeostatic RPE & Urgency" --> M3
    M2 -- "Emergency Viability Override (CBF)" --> M1

    M3 -- "Gain & Exploration Noise (NE / S-Curve)" --> M1
    M3 -- "DA, NE, ACh, 5-HT Plasticity & Selection Gates" --> M4
    M3 -- "DA Breakthrough Trigger & ACh Encode/Replay Toggle" --> M5
    M3 -- "Wake-on-Surprise Interrupt (High NE)" --> M6

    M1 -- "Differentiated Sensory Change & State z_t" --> M4
    M4 -- "Latent Sensory Setpoints g_i (Winning Disinhibited Chord)" --> M1
    M4 -- "Learned Value Expectation V(z_t) (MBON->DAN Bootstrapping)" --> M2
    M4 -- "Active Skill & Context Trace" --> M5
    M5 -- "Awake Reverse-Burst Replay (Converts Silent Tags to LTM)" --> M4
    M5 -- "Contextual Recall Bias" --> M4
    M6 -. "Slow Goal Bias & Covert Probes" .-> M4
    M6 -. "Offline Sleep Consolidation" .-> M5
    M1 -- "Continuous Actuation" --> ENV
```

### 5.2 Exact Minimal Specification of Each MVP Block

1. **Block 1 — Co-Attached Local Forward Loops (`Spinal CPG + Cerebellum`, 100+ Hz):**
   - *Minimal Math:* One lightweight independent controller per physical appendage (e.g., Left Wheel, Right Wheel, Eye Turret). Each runs:
     - **Endogenous exploratory rhythm** scaled by `NE` (guarantees active excitation from $t=0$);
     - **Integral baseline adaptation** ($\dot{b}_i = (s_i - b_i)/\tau_{\text{adapt}}$) so downstream layers see relative change $\Delta s_i = s_i - b_i$;
     - **Online RLS efference-copy forward model** ($\hat{s}_i(t+\Delta t) = f_{\theta_i}(s_i, u_i)$) updated strictly from local prediction error $e_i$;
     - **Setpoint servo** adjusting $u_i$ to minimize $\|f_{\theta_i}(s_i, u_i) - g_i\|^2$ for target setpoint $g_i$ from Block 4.
2. **Block 2 — Homeostatic & Anti-Reward Core (`Hypothalamus + PAG + LHb/RMTg`, Continuous):**
   - *Minimal Math:* Tracks essential viability vector $h(t)$ (e.g., energy, structural integrity, sustained frustration) with distance-to-viability $D(h_t)$. Computes **signed homeostatic TD error** by subtracting Block 4's learned value prediction $V(z_t)$ from actual viability improvement + next expectation:
     $$\delta_t = \big(D(h_t) - D(h_{t+1})\big) + \gamma(\text{5-HT})\, V(z_{t+1}) - V(z_t)$$
     Explicitly splits positive breakthroughs (`VTA`) from negative omissions/punishments (`LHb → RMTg`) and runs a hardwired **CBF pain/damage recoil shield** (`PAG`) directly to Block 1.
3. **Block 3 — 4-Rail Neuromodulatory Broadcast Bus (`VTA/SNc, LC, NBM, DRN`, Continuous + Slow Meta-Plasticity):**
   - *Minimal Math:* Passes $h(t)$, local forward surprise $\|e_i\|$, and $\delta_t$ through low-dimensional slowly plastic nonlinear curves (`S`, `Inverted-U`, `U`, `W`) outputting exactly **4 global scalars**:
     - `DA` ($\delta_t$): signed 3-factor plasticity & Go/No-Go bias;
     - `NE` (U-curve): exploration noise & hyperdirect habit interruption (`STN`);
     - `ACh` (Inverted-U): precision gain, learning rate $\alpha$, and encoding-vs-replay toggle;
     - `5-HT` (W-curve): temporal discount horizon $\gamma$ & delayed-gratification epistemic detour weighting.
4. **Block 4 — Sparse Disinhibitory Skill Selector (`Granule/KC + Basal Ganglia D1/D2/STN/GPi`, 5–15 Hz):**
   - *Minimal Math:* Projects polarized state $z_t$ through a **fixed sparse random expansion** ($\phi(z_t)$, top-$k$ winner-take-all) into $N$ unlabeled skill channels (`#01..#N`), each owning a **`Go` weight ($w_k^{+}$)**, a **`No-Go` weight ($w_k^{-}$)**, and a motor setpoint chord $g^{(k)}$.
   - Selection is **disinhibitory winner-take-most** modulated by `STN` surprise braking (`NE`).
   - Plasticity uses **anti-drift 3-factor eligibility traces** (the *Aplysia* `AC-AplA` minus `AC-AplC` / striatal `AC5` motif: zero weight update unless $|\delta_t| > \epsilon_{\text{gate}}$) stabilized by **Turrigiano homeostatic multiplicative scaling** ($\sum_j w_{kj} \approx \text{const}$) so coupled loops cannot diverge or collapse.
5. **Block 5 — Silent-Tag Episodic Buffer & Awake Burst Replay (`Hippocampus CA3/CA1`, 1–5 Hz + Breakthrough Bursts):**
   - *Minimal Math:* The single biggest upgrade over pure 3-factor RL! Maintains a tiny ring/Hopfield buffer ($K \approx 32\text{–}64$ recent compressed state-skill tuples) stamped with **slowly decaying silent eligibility tags** ($\tau_{\text{tag}} \approx 30\text{–}120\text{ s}$).
   - During routine motion, tagging is cheap and writes *nothing* permanent. The moment Block 2 emits a major viability breakthrough (large $+\delta_t$, e.g., escaping a wall trap to reach food) or acute trauma ($-\delta_t$), Block 5 fires a **50 ms awake reverse-burst replay** through Block 4's active tags—propagating credit backward across the entire 20-second detour sequence in one burst!
6. **Block 6 *(Optional)* — Asynchronous Covert Simulator & Semantic Cortex (`Neocortex / VLM / JEPA`, 0.2–2 Hz):**
   - Blocks 1–5 must **survive and learn completely standalone** with Block 6 unplugged. When attached, Block 6 never emits torques—it injects slow goal biases into Block 4/3, runs **covert motor-gated rollouts** through Block 1/4 forward models scored by Block 2's affective curves, and compresses Block 5's episodic buffer during idle/sleep phases.

---

### 5.3 Incremental Build & Falsification Ladder (`MVP-0` $\to$ `MVP-5`)

This incremental ladder enables engineering and A/B-verifying the architecture **one biological leap at a time** (e.g., directly inside [`dexterity`](../README.md) with zero behavioral `if/else` wrappers):

| Milestone | Blocks Active | Biological Benchmark Equivalent | What New Behavior Must Emerge (Zero-Oracle Test) |
| :--- | :--- | :--- | :--- |
| **`MVP-0`** | Block 1 only | **Tier 2–3** (*E. coli* / *Amoeba* sensorimotor) | Blank-slate appendages self-calibrate kinematics from `0.0`, detect wall collisions via surprise $\lVert e_i \rVert$, and recover online after mid-run polarity reversal. |
| **`MVP-1`** | Blocks 1 + 2 + 3 | **Tier 3–5** (*Stentor* / *C. elegans*) | Unprompted foraging driven by metabolic drift, pain avoidance, and nonlinear arousal/scan escalation when lost or trapped. |
| **`MVP-2`** | + Block 4 (`D1/D2` + Sparse Expansion + Anti-Drift) | **Tier 6–7** (*Aplysia* / *Drosophila* / *Lamprey*) | Online acquisition of unlabeled sensorimotor skill chords (`#01..#N`), habit consolidation, and zero runaway drift during long unrewarded runs. |
| **`MVP-3`** | + `MBON → DAN` Value Bootstrapping (`Block 4 → Block 2`) | **Tier 7–8** (Insect / *Octopus* multi-step TD) | Second-order cue chaining: intermediate corridor openings and landmarks acquire surrogate reward value before food contact. |
| **`MVP-4`** | + Block 5 (Silent Tags + Awake Reverse-Burst Replay) | **Tier 9** (Rodent Hippocampal–Striatal Loop) | **Decisive Wall-Trap Breakthrough:** learns multi-step 15–30 s delayed-gratification detours cleanly from sparse breakthroughs without hand-coded detour states. |
| **`MVP-5`** | + Block 6 (Covert Rollout + Async VLM/JEPA) | **Tier 9+** (Primate Prefrontal Executive) | Zero-shot semantic goal biasing and covert trial-and-error pruning before physical risk, while retaining 100% survival when Block 6 is disconnected. |

---

## Primary References (Verifiable Sources)

- **Barrett, L. F., & Simmons, W. K.** (2015). Interoceptive predictions in the brain. *Nature Reviews Neuroscience*, 16(7), 419–429.
- **Bittner, K. C., Milstein, A. D., Grienberger, C., Romani, S., & Magee, J. C.** (2017). Behavioral time scale synaptic plasticity underlies CA1 place fields. *Science*, 357(6355), 1033–1036.
- **Brzosko, Z., Zannone, S., Schultz, W., Clopath, C., & Paulsen, O.** (2022). Postsynaptic burst reactivation of hippocampal neurons enables associative plasticity of temporally discontiguous inputs. *eLife*, 11, e81071.
- **Buzsáki, G.** (2019). *The Brain from Inside Out*. Oxford University Press.
- **Cisek, P.** (2019). Resynthesizing behavior through phylogenetic refinement. *Attention, Perception, & Psychophysics*, 81, 2265–2287.
- **Cisek, P.** (2022). Evolution of behavioural control from chordates to primates. *Phil. Trans. R. Soc. B*, 377(1844), 20200522.
- **Cohen, J. Y., Haesler, S., Vong, L., Lowell, B. B., & Uchida, N.** (2012). Neuron-type-specific signals for reward and punishment in the ventral tegmental area. *Nature*, 482, 85–88.
- **Doya, K.** (1999). What are the computations of the cerebellum, the basal ganglia and the cerebral cortex? *Neural Networks*, 12(7–8), 961–974.
- **Doya, K.** (2002). Metalearning and neuromodulation. *Neural Networks*, 15(4–6), 495–506.
- **Eliasmith, C., Stewart, T. C., Choo, X., et al.** (2012). A large-scale model of the functioning brain (*Spaun*). *Science*, 338(6111), 1202–1205.
- **Grillner, S., & Robertson, B.** (2016). The basal ganglia over 500 million years. *Current Biology*, 26(20), R1088–R1100.
- **Hikosaka, O., Sesack, S. R., Lecourtier, L., & Shepard, P. D.** (2008). Habenula: crossroad between the basal ganglia and the limbic system. *Journal of Neuroscience*, 28(46), 11825–11829.
- **Hoshi, E., Tremblay, L., Féger, J., Carras, P. L., & Strick, P. L.** (2005). The cerebellum communicates with the basal ganglia. *Nature Neuroscience*, 8(11), 1491–1493.
- **Jhou, T. C., Fields, H. L., Baxter, M. G., Saper, C. B., & Holland, P. C.** (2009). The rostromedial tegmental nucleus (RMTg), a GABAergic afferent to midbrain dopamine neurons, encodes aversive stimuli and inhibits motor responses. *Neuron*, 61(5), 786–800.
- **Leopold, D. A., & Averbeck, B. B.** (2022). Self-tuition as an essential design feature of the brain. *Phil. Trans. R. Soc. B*, 377(1844), 20200530.
- **Matsumoto, M., & Hikosaka, O.** (2007). Lateral habenula as a source of negative reward signals in dopamine neurons. *Nature*, 447, 1111–1115.
- **O'Reilly, R. C., & Frank, M. J.** (2006). Making working memory work: a computational model of learning in the prefrontal cortex and basal ganglia (*PBWM*). *Neural Computation*, 18(2), 283–328.
- **Redgrave, P., Prescott, T. J., & Gurney, K.** (1999). The basal ganglia: a vertebrate solution to the selection problem? *Neuroscience*, 89(4), 1009–1023.
- **Sherman, S. M., & Guillery, R. W.** (2006, 2013). *Exploring the Thalamus and Its Role in Cortical Function* / *Functional Connections of Cortical Areas*. MIT Press.
- **Sterling, P., & Laughlin, S.** (2015). *Principles of Neural Design*. MIT Press.
- **Swanson, L. W.** (2000, 2012). *Brain Architecture: Understanding the Basic Plan*. Oxford University Press.
- **Swanson, L. W., Hahn, J. D., & Sporns, O.** (2024, 2025). Neural network architecture of a mammalian brain / The intrinsic neuronal network of the central nervous system (*Tripartite Architecture*). *PNAS*, 121 / 122.
- **Wilson, S. P., & Prescott, T. J.** (2022). Scaffolding layered control architectures through constraint closure: insights into brain evolution and development. *Phil. Trans. R. Soc. B*, 377(1844), 20200519.
