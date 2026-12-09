# The Slow-Timescale Body Computer: Endocrine, Digestive, and Metabolic Architecture, Hormonal Memory & Setpoint Dynamics, and the Unified Neuro-Endocrine-Metabolic MVP

> **Companion Systems Physiology & Architecture Monograph** to [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md), [`Systems_Biology_Active_Learning_Atlas.md`](./Systems_Biology_Active_Learning_Atlas.md), and [`Brain_Nuclei_System_Architecture_MVP.md`](./Brain_Nuclei_System_Architecture_MVP.md).  
> **Epistemic Hygiene Note:** This document rigorously separates **(i) established systems endocrinology, enteric neurobiology, and metabolic physiology** (verified primary sources), **(ii) evolutionary and engineering control overlays**, and **(iii) formalized architectural hypotheses & ODE extensions** for building a unified Neuro-Endocrine-Metabolic Active-Learning MVP.

---

## Why a Brain Alone Is Incomplete: The Missing 6 Orders of Magnitude of Time

The brain's electrical circuits excel across **milliseconds to minutes**—fast reflexes, efference copy, 3-factor action selection, and short-term episodic bursts. Yet biological survival unfolds across **hours, days, seasons, and entire lifetimes**: droughts, winters, prolonged predator pressure, recurring meal cycles, and shifting caloric niches.

Keeping neural firing active for weeks to remember "winter is harsh" would be metabolically ruinous and vulnerable to synaptic interference. Evolution solved this by embedding the nervous system inside a **second, chemical-metabolic computer—the combined Endocrine and Digestive System**—operating across **six additional orders of magnitude of time**:

1. **Millisecond–Second Ground Truth (`Neuropod → Vagus → Dopamine`):** The gut verifies *actual caloric/chemical value* after ingestion and wires it directly into midbrain dopamine credit assignment—preventing sensory "reward hacking."
2. **Minute–Hour Hormonal Waves (`Insulin`, `Ghrelin`, `CCK`, `GLP-1`, Ultradian `Cortisol`):** Broadcast slow-decaying chemical states and frequency-modulated pulses that prevent receptor saturation and coordinate whole-body action readiness.
3. **Day–Month Energy Vaults & Gland-Mass Memory (`Liver`, `Adipose Leptin`, `Pituitary/Adrenal/β-Cell Biomass`):** Store environmental averages directly in **tissue mass and fuel reserves**, implementing multi-week integral feedback (*dynamical compensation*) without spending a single synapse.
4. **Year–Lifetime Setpoint Programming (`Rheostasis` & `Epigenetic Receptor Calibration`):** Permanently or semi-permanently shift homeostatic setpoints so early ecological experience encodes durable, zero-shot behavioral priors across the entire organism.

---

## Part 1 — Master Catalog of Endocrine, Digestive & Metabolic Components (54 Core Structures & Signals)

### 1.1 Master Neuroendocrine Relays *(Brain-to-Bloodstream Broadcast Interfaces)*

| Organ / Cell Population | Primary Signal(s) | Decay / Action Timescale | Primary Inputs → Targets | Cognitive & Control Role |
| :--- | :--- | :---: | :--- | :--- |
| **Hypothalamic Parvocellular Neurons (`PVN`/`ARC`/`POA`)** | `CRH`, `TRH`, `GnRH`, `GHRH`, `Somatostatin`, `DA` | Seconds–Minutes | `NTS`, `PBN`, `BLA`, `HPC`, `PFC`, blood fuel → Anterior Pituitary (portal blood) | Master neural-to-endocrine transducer converting neural threat, stress, and fuel states into pituitary command signals. |
| **Hypothalamic Magnocellular Neurons (`PVN`/`SON`)** | `Oxytocin` (`OXT`), `Arginine Vasopressin` (`AVP`/`ADH`) | Minutes–Hours | Osmoreceptors, social/tactile cues, `BLA` → Posterior Pituitary → Blood + Brain (`CeA`/`NAc`/`BNST`) | Dual peripheral-central broadcast: `AVP` defends fluid/blood pressure & social vigilance; `OXT` gates social bonding, trust, and fear attenuation. |
| **Anterior Pituitary — Corticotrophs** | `ACTH` | ~10–20 min hormone; **weeks** cell mass | `CRH` (`+`), `AVP` (`+`), `Cortisol` (`-`) → Adrenal Cortex (`+` growth & secretion) | Intermediate amplifier and **weeks-scale memory buffer** (Karin et al., 2020): corticotroph cell mass expands under chronic stress. |
| **Anterior Pituitary — Thyrotrophs** | `TSH` | ~1 hr hormone; **weeks** gland mass | `TRH` (`+`), `T3/T4` (`-`), `Leptin` (`+`) → Thyroid Gland | Sets whole-body basal metabolic burn rate ("CPU clock speed / power budget") in response to long-term energy reserves and cold. |
| **Anterior Pituitary — Somatotrophs** | Growth Hormone (`GH`) | Pulsatile (2–4 hr waves) | `GHRH` (`+`), `Ghrelin` (`+`), `Somatostatin` (`-`) → Liver (`IGF-1`), Muscle, Fat | Pulsatile anabolic growth, tissue repair, and fasting lipolysis (mobilizes fat during sleep and starvation). |
| **Anterior Pituitary — Gonadotrophs & Lactotrophs** | `LH`, `FSH`, `Prolactin` (`PRL`) | Pulsatile (60–90 min) to Days/Seasons | Pulsatile `GnRH`, `Kisspeptin`, `DA` (`-` on PRL), `Leptin` → Gonads, Mammary/Brain | Frequency-decoded reproductive & parental regime switches—shut down automatically when `Leptin` signals famine. |
| **Pineal Gland** | `Melatonin` | Circadian (24 hr) & Seasonal (photoperiod) | `SCN` (via `PVN` → sympathetic SCG) → `SCN`, Brain, Viscera | Transduces dark-phase duration into a global humoral night/season clock gating sleep consolidation and seasonal rheostasis. |

### 1.2 Classical Peripheral Endocrine Glands *(Slow Broadcasts, Pulsatile Waves & Gland-Mass Memory)*

| Gland / Tissue | Primary Hormone(s) | Decay / Action Timescale | Major Triggers → Brain & Body Targets | Cognitive & Behavioral Role |
| :--- | :--- | :---: | :--- | :--- |
| **Adrenal Medulla (Chromaffin Cells)** | `Epinephrine` (Adrenaline), `Norepinephrine` | ~1–3 min (rapid fight-or-flight) | Sympathetic preganglionics (`RVLM`/`PAG`/`CeA`) → Heart, Liver, Muscle, Vagus → `BLA`/`LC` | Instantaneous fuel mobilization (glycogenolysis), cardiovascular surge, and **vagal-`LC`-`BLA` memory stamping** of emotionally critical events! |
| **Adrenal Cortex — Zona Fasciculata** | **`Cortisol`** (Corticosterone in rodents) | ~60–90 min ultradian pulses; **weeks** gland mass | `ACTH` (`+` secretion & gland growth) → Whole body + Brain (`MR` high-affinity & `GR` low-affinity in `HPC`/`PFC`/`BLA`) | Mobilizes energy, gates **ultradian chromatin/plasticity pulsing** (Lightman, 2010), enhances threat memory consolidation, and suppresses low-priority repair during crisis. |
| **Adrenal Cortex — Zona Glomerulosa** | `Aldosterone` | Hours | Renin–Angiotensin (`Kidney`), low `Na+` → Kidney, `NTS`, `Subfornical Organ` | Defends sodium/blood-volume homeostasis and drives specific **salt-appetite foraging motivation** in the brain. |
| **Thyroid Gland** | `T4` (Thyroxine), `T3` (Triiodothyronine) | **`T4` ~7 days** half-life; `T3` ~1 day; weeks gland mass | `TSH` (`+`), cold, `Leptin` → Virtually every cell + Brain mitochondria & synapses | **Ultra-slow metabolic throttle:** scales whole-body energy consumption, neural firing excitability, mood vigor, and developmental plasticity. |
| **Parathyroid Glands** | `PTH` | Minutes (hormone); weeks (gland mass) | Blood ionized $\text{Ca}^{2+}$ → Bone, Kidney, Gut (via Vitamin D) | Protects extracellular $\text{Ca}^{2+}$ precision (essential for all neural synaptic transmission and muscle contraction) via dynamical compensation. |
| **Gonads (Testes / Ovaries)** | `Testosterone`, `Estradiol` (`E2`), `Progesterone` | Hours–Days–Months (infradian cycles) | `LH`/`FSH` → `VMH`, `POA`, `BLA`, `HPC`, `PFC`, Muscle | Modulates risk tolerance, competitive vigor, spatial/synaptic spine density (`E2` boosts hippocampal LTP), and long-horizon reproductive priorities. |

### 1.3 Digestive Tract, Neuropod Sensors & Enteric Nervous System *("The Second Brain")*

| Structure / Cell Type | Primary Signal(s) | Timescale | Inputs → Outputs | Cognitive & Control Role |
| :--- | :--- | :---: | :--- | :--- |
| **Enteric Nervous System — Myenteric Plexus** | `ACh`, `NO`, `VIP`, `5-HT`, `Substance P` | Milliseconds–Minutes (autonomous CPGs) | Gut stretch/chemo receptors, Vagus (`DMV`), Sympathetic → Longitudinal & circular smooth muscle | Autonomous ~200–500M-neuron local brain driving peristalsis, segmentation, and fasting **Migrating Motor Complex (MMC)** without CNS micromanagement. |
| **Enteric Nervous System — Submucosal Plexus** | `ACh`, `VIP`, `5-HT` | Seconds–Minutes | Luminal chemistry/osmolarity → Gut mucosa, blood flow, epithelial secretion | Local closed-loop regulator of digestive enzyme/acid secretion, mucosal immunity, and nutrient absorption rate. |
| **Interstitial Cells of Cajal (`ICCs`)** | Electrical slow waves (~3–12 cycles/min) | Seconds | Autonomous pacemaker coupled to smooth muscle & ENS | Endogenous electrical CPG pacemakers of the GI tract (exact gut analog of spinal/cardiac oscillators!). |
| **Stomach X/A-Like Cells** | **`Ghrelin`** | Minutes–Hours (**trainable anticipatory waves!**) | Empty stomach, sympathetic/vagal **conditioned meal timing** → `ARC` (`AgRP` `+`), `VTA` (`DA` `+`), `HPC` (`+` LTP) | **Hunger & Exploration Wave:** drives foraging urgency, boosts `VTA` reward sensitivity, enhances hippocampal spatial learning, and fires *anticipatory* learned meal waves (Drazen et al., 2006). |
| **Gut Neuropod Cells (Synaptic EECs)** | **Synaptic `Glutamate`** + `ATP` + `CCK` / `GLP-1` / `PYY` | **Milliseconds** (synaptic) + **Minutes–Hours** (hormonal) | Real luminal sugars (`SGLT1`), fats, amino acids → **Vagal Nodose Ganglia → `NTS` → `PBN` → `SNc`!** | **Bimodal Ground-Truth Credit Sensor (Kaelberer et al., 2018; Han et al., 2018):** distinguishes real calories from artificial sweeteners in milliseconds and drives subconscious striatal dopamine reinforcement! |
| **Duodenal I-Cells** | **`CCK`** (Cholecystokinin) | ~5–30 min | Luminal fats & proteins → Vagal afferents (`NTS`), Gallbladder, Pancreas | Rapid meal-termination ("short-term satiation") brake slowing gastric emptying and silencing `AgRP` hunger drive. |
| **Ileal & Colonic L-Cells** | **`GLP-1`**, **`PYY`**, `Oxyntomodulin` | ~15 min–Hours | Distal luminal nutrients & microbial SCFAs → Vagal afferents, `NTS`/`AP`, Pancreas (`+` insulin), `VTA`/`NAc` (`-` craving) | **"Ileal Brake" & Deep Satiety Modulator:** suppresses compulsive reward-seeking (`VTA`/`NAc`), boosts glucose-dependent insulin, and improves hippocampal plasticity. |
| **Duodenal K-Cells & S-Cells** | **`GIP`**, **`Secretin`** | Minutes | Luminal glucose/fat/acid → Pancreatic $\beta$-cells (`GIP`), Pancreatic ducts, `NTS` | Incretin feedforward priming: signals the pancreas to release insulin *before* blood glucose spikes ("gut-to-pancreas anticipatory loop"). |
| **Enterochromaffin Cells (`EC`)** | **Peripheral `5-HT` (~90–95% of body total!)** | Milliseconds–Minutes | Mechanical stretch, irritants, microbial metabolites → Intrinsic ENS + Vagal/Spinal afferents (`5-HT3` receptors) | Gut irritant/toxin alarm and motility driver; signals nausea, visceral discomfort, and gut-state valence to `NTS` and spinal pain circuits. |
| **Vagus Nerve (Cranial Nerve X — 80% Afferent!)** | `Glu` / `ACh` | Milliseconds–Seconds | Gut neuropods, stretch, portal glucose, heart, lungs ↔ `NTS` (afferent) & `DMV` (efferent) | **High-Speed Viscera–Brain Bus:** right vagus drives gut-reward `SNc` dopamine; efferent `DMV` triggers **cephalic-phase anticipatory insulin & acid release**! |

### 1.4 Energy Storage, Buffering & Metabolic Release Organs *(The 3-Tier Battery)*

| Organ / Compartment | Storage Medium / Signal(s) | Buffer Horizon | Inputs → Outputs | Cognitive & Control Role |
| :--- | :--- | :---: | :--- | :--- |
| **Bloodstream Glucose Pool** | Dissolved `Glucose` (~4–5 g total in adult blood!) | **Minutes** (tiny capacitor—fatal if depleted) | Gut absorption, Liver output, Muscle/Brain consumption → Brain (consumes ~20% of resting energy!), Pancreas, `ARC`/`NTS` | Fast-drifting essential variable ($h_{\text{gluc}}$) requiring tight ~5 mM defense via rapid insulin/glucagon & behavioral foraging. |
| **Pancreatic Islets — $\beta$-Cells & $\alpha$-Cells** | **`Insulin`** (`β`), **`Glucagon`** (`α`), `Amylin`, `Somatostatin` | Minutes (hormone); **Weeks–Months** ($\beta$-cell mass) | Blood glucose, `GIP`/`GLP-1`, Vagal **cephalic conditioning** → Liver, Muscle, Fat, `ARC` (`-` `AgRP`), `VTA`, `HPC` | **Fuel-Traffic Controller & Dynamical Compensator:** `Insulin` stores surplus & signals satiety/memory support in brain; `Glucagon` releases liver reserves; $\beta$-cell mass adapts over weeks to compensate for insulin resistance (Karin et al., 2016). |
| **Liver (Hepatic Portal Hub)** | **Glycogen** (~100 g), **Ketones (`β-HB`)**, `FGF21`, `IGF-1` | **Hours to ~1–2 Days** (medium capacitor) | Portal-vein nutrients (first-pass filter!), `Insulin`/`Glucagon`, `Cortisol`, `Epi` → Blood glucose/ketones, Vagal portal sensors | Buffers meals between feedings; upon glycogen exhaustion switches body & brain to **ketone fuel (`β-HB`)** and secretes **`FGF21`** (fasting stress/exploration hormone acting on brain!). |
| **White Adipose Tissue (`WAT`)** | **Triglycerides** (~100,000+ kcal!) + **`Leptin`**, `Adiponectin` | **Weeks to Months** (ultra-slow integrator!) | Chronic net caloric balance, `Insulin`, Sympathetic `NE` → `ARC` (`-` `AgRP`, `+` `POMC`), `VTA`, `HPC`, `TSH`/`GnRH` | **The Body's Long-Term Ecological Memory Bank:** `Leptin` broadcasts a slow scalar proportional to multi-week fat reserves. Falling `Leptin` = famine alarm: boosts risk-taking & `AgRP` urgency, cuts thyroid burn rate, and suspends reproduction! |
| **Skeletal Muscle** | Local `Glycogen` (~400 g), **`Myokines`** (`IL-6`, `Irisin`, `Lactate`) | Hours–Days | Motor exertion, `Insulin`, `Epi` → Bloodstream → Brain (`BDNF` up-regulation, `HPC` neurogenesis) | Links physical foraging effort directly to neuroplasticity: exercise-derived `Lactate` and `Irisin` enhance hippocampal `BDNF` and synaptic learning! |

### 1.5 Symbiotic Microbiota & Neuro-Immune Boundary *(Ultra-Slow Ecological & Threat Context)*

| Component | Primary Signal(s) | Timescale | Inputs → Outputs | Cognitive & Control Role |
| :--- | :--- | :---: | :--- | :--- |
| **Gut Microbiome Ecosystem** | **SCFAs (`Butyrate`, `Propionate`, `Acetate`)**, Tryptophan/Indoles, `GABA`, Secondary Bile Acids | **Days to Years** (ecological composition memory) | Diet composition, host stress (`Cortisol`/`NE`), antibiotics → Enterochromaffin `5-HT`, `L-cells` (`GLP-1`/`PYY`), Vagus, Microglia, BBB, `HPA` axis | **Symbiotic Ultra-Slow Ecological Filter (Cryan et al., 2019):** remembers dietary niche across weeks–years; `Butyrate` acts as an epigenetic `HDAC` inhibitor modulating gene transcription and neuroinflammation. |
| **Gut-Associated Lymphoid Tissue (`GALT`) & Macrophages** | Pro-inflammatory Cytokines (`IL-1β`, `TNF-α`, `IL-6`) | Hours–Weeks | Pathogens, tissue injury, gut permeability → Vagal afferents + Circumventricular organs → `NTS`, `PVN`, `ARC`, `VTA` | Triggers **"Sickness Behavior" Regime Switch:** slashes foraging/exploration vigor, induces fever (rheostatic temperature setpoint shift!), fatigue, social withdrawal, and anhedonia to conserve energy for immune defense. |

### 1.6 The 9-Order-of-Magnitude Timescale Spectrum of Body-to-Brain Signaling

| Timescale Band | Physical / Chemical Substrate | Representative Signals | Computational Meaning |
| :--- | :--- | :--- | :--- |
| **1–100 ms** | Direct neural / neuropod synapse | Gut `Neuropod Glu → Vagus → SNc`, Baroreceptors | Real-time ground-truth verification & immediate credit assignment |
| **1–10 min** | Fast catecholamine & incretin bursts | `Epinephrine`, `CCK`, `Cephalic Insulin`, `Secretin` | Acute crisis mobilization, anticipatory meal prep, memory stamping |
| **15 min – 3 hr** | Prandial hormones & ultradian waves | `Ghrelin`, `GLP-1`, `PYY`, `Insulin`, **Ultradian `Cortisol` Pulses** | Meal pacing, satiety persistence, frequency-coded transcription windows |
| **6 – 48 hr** | Medium fuel buffer & circadian clock | **Liver Glycogen**, `Ketones (β-HB)`, `FGF21`, `Melatonin`, Cytokines | Daily foraging schedules, fasting metabolic shift, sleep/sickness regimes |
| **Weeks – Months** | **Slow fuel vault & Gland Cell Mass** | **Adipose `Leptin`**, `Thyroid T4`, **Pituitary/Adrenal/$\beta$-cell Biomass**, Microbiome | **Multi-week integral memory**, dynamical compensation, seasonal & chronic-stress adaptation |
| **Years – Lifetime** | **Epigenetic Receptor / Setpoint Calibration** | **Hippocampal `GR (NR3C1)` methylation**, Hypothalamic `POMC/AgRP` wiring | **Effectively permanent rheostatic priors** encoding developmental niche harshness |

---

## Part 2 — Macro-Scale System Maps of the Endocrine–Digestive–Brain Architecture

### 2.1 The Grand Unified Gut–Endocrine–Metabolic–Brain Architecture

```mermaid
flowchart TD
    subgraph ENV["ECOLOGICAL NICHE (Food, Toxins, Predators, Seasons, Daylight)"]
        FOOD["Ingested Nutrients, Pathogens & Sensory Food Cues"]
        STRESS_E["Predators, Cold, Social Threat & Photoperiod"]
    end

    subgraph GUT["1. DIGESTIVE TRACT & ENTERIC SECOND BRAIN (ms -> hr)"]
        ENS["Enteric Nervous System (Myenteric/Submucosal CPGs + ICC Pacemakers)"]
        NEURO["Gut Neuropod Cells (Bimodal: ms Glu Synapse + Slow CCK/GLP-1/PYY)"]
        STOM["Stomach Ghrelin (Empty-Gut & Learned Meal-Anticipation Wave)"]
        MICRO["Gut Microbiome & GALT Immune Hub (SCFAs, 95% Body 5-HT, Cytokines)"]
    end

    subgraph FUEL["2. THREE-TIER ENERGY BUFFER & METABOLIC RELEASE (min -> months)"]
        BLOOD["Tier 1 Fast Capacitor: Blood Glucose (~5 mM, minutes buffer)"]
        PANC["Pancreatic Islets: Beta-Cell Mass (Insulin) & Alpha-Cells (Glucagon)"]
        LIVER["Tier 2 Medium Capacitor: Liver Glycogen -> Ketones (beta-HB) + FGF21 (hours-days)"]
        FAT["Tier 3 Slow Integrator: Adipose Tissue Fat Vault -> Leptin (weeks-months)"]
    end

    subgraph ENDO["3. SLOW ENDOCRINE GLAND-MASS & PULSATILE AXES (hr -> weeks)"]
        PIT["Anterior/Posterior Pituitary: Corticotroph Mass (ACTH), TSH, GH, LH/FSH, OXT/AVP"]
        ADR["Adrenal Glands: Medulla (Epi) + Cortex Mass (Ultradian Cortisol Pulses)"]
        THYR["Thyroid (T3/T4 Burn-Rate Throttle) & Gonads (Risk/Reproduction)"]
        PINEAL["Pineal Gland (Melatonin Circadian/Seasonal Clock)"]
    end

    subgraph BRAIN["4. NEURAL CONTROL STACK (From Brain_Nuclei_System_Architecture_MVP)"]
        NTS_PBN["Brainstem Gateway: NTS, Area Postrema, Parabrachial (PBN), DMV"]
        HYPO_C["Hypothalamus: ARC (AgRP/POMC), LH (Orexin), PVN (CRH), SCN, POA"]
        DA_MOD["Neuromodulatory Core: VTA/SNc (DA), LC (NE), DRN (5-HT), NBM (ACh)"]
        LIMB_C["Limbic & Cortical Executive: BLA, HPC (MR/GR), Striatum, Insula, ACC, OFC, PFC"]
    end

    %% Ecological Intake
    FOOD --> ENS
    FOOD --> NEURO
    FOOD --> STOM
    FOOD --> MICRO
    FOOD -- "Absorbed Glucose / Lipids" --> BLOOD
    STRESS_E -- "Light -> SCN / Threat -> BLA" --> HYPO_C
    STRESS_E --> LIMB_C

    %% Gut to Brain (Bimodal)
    NEURO -- "Fast ms Vagal Glu (Calorie Ground Truth)" --> NTS_PBN
    NEURO -- "Slow CCK / GLP-1 / PYY Satiety" --> NTS_PBN
    NEURO -- "Incretin Feedforward (GIP/GLP-1)" --> PANC
    STOM -- "Ghrelin Urgency & Learned Meal Wave" --> HYPO_C
    STOM -- "Ghrelin Boosts Vigor & LTP" --> DA_MOD
    MICRO -- "SCFAs, 5-HT, Sickness Cytokines" --> NTS_PBN
    MICRO -- "Butyrate / Metabolic Signaling" --> LIMB_C

    %% 3-Tier Fuel Storage & Feedback
    BLOOD <--> PANC
    PANC -- "Insulin (Store) / Glucagon (Release)" --> LIVER
    PANC -- "Insulin (Store Fat)" --> FAT
    LIVER <--> BLOOD
    FAT -- "Free Fatty Acids (Fasting)" --> LIVER
    LIVER -- "Ketones / FGF21 / Portal Vagus" --> NTS_PBN
    FAT -- "Leptin (Slow Multi-Week Reserve Integrator)" --> HYPO_C
    PANC -- "Insulin (Satiety & Plasticity)" --> HYPO_C

    %% Brainstem to Hypothalamus & Reward Credit
    NTS_PBN -- "Right Vagus -> PBN -> SNc Calorie Credit!" --> DA_MOD
    NTS_PBN -- "Visceral State, Pain, Toxins" --> HYPO_C
    NTS_PBN -- "Interoceptive Map" --> LIMB_C

    %% Neuroendocrine Axes (HPA / HPT / HPG / Sympathetic)
    HYPO_C -- "CRH / TRH / GnRH / GHRH" --> PIT
    HYPO_C -- "SCN Photoperiod Clock" --> PINEAL
    HYPO_C -- "Sympathetic Crisis Drive" --> ADR
    HYPO_C -- "DMV Vagus: Cephalic Phase Anticipatory Insulin & Acid!" --> PANC
    HYPO_C -- "DMV Vagus: Cephalic Gut Priming" --> ENS
    PIT -- "ACTH (Grows Adrenal Mass)" --> ADR
    PIT -- "TSH / LH / FSH" --> THYR
    ADR -- "Epinephrine -> Vagus -> LC/BLA Memory Stamp" --> DA_MOD
    ADR -- "Ultradian Cortisol Pulses (MR/GR Feedback & Plasticity)" --> LIMB_C
    ADR -- "Negative Feedback & Epigenetic Setpoint Calibration" --> HYPO_C
    THYR -- "T3/T4 Global Metabolic Burn & Excitability" --> LIMB_C
    THYR -- "Metabolic Rate Scaling" --> LIVER
    PINEAL -- "Circadian/Seasonal Sleep & Rheostasis" --> HYPO_C

    %% Neural Behavioral Output Closing the Loop
    HYPO_C -- "AgRP Hunger Urgency & Pain-Priority Gating" --> DA_MOD
    HYPO_C -- "AgRP -> PBN (Suppresses Chronic Pain When Starving)" --> NTS_PBN
    DA_MOD -- "3-Factor DA / NE / ACh / 5-HT" --> LIMB_C
    LIMB_C -- "Foraging, Risk-Taking, Meal Timing & Avoidance" --> ENV
```

---

### 2.2 Four Canonical Endocrine–Digestive Control Loops

#### Loop A — 3-Tier Energy Storage & Starvation Priority Arbitration (`AgRP ↔ PBN`)
*How slow fat reserves (`Leptin`) + acute gut deficit (`Ghrelin`) physically rewrite risk-tolerance and override competing chronic pain drives* (Betley et al., 2015; Alhadeff et al., 2018):

```mermaid
flowchart LR
    FAT["Adipose Fat Vault (Weeks Reserve)"] -- "Low Leptin (Famine Alarm)" --> AGRP["Hypothalamus ARC: AgRP/NPY Hunger Neurons (Negative Valence)"]
    STOM["Empty Stomach / Learned Meal Clock"] -- "High Ghrelin" --> AGRP
    MEAL["Food Cue / Neuropod Calories"] -- "Rapid Suppression (-)" --> AGRP
    AGRP -- "NPY -> Y1 Receptor (Shuts Off Inflammatory Pain!)" --> PBN["Parabrachial Nucleus (Pain / Threat Hub)"]
    PAIN_A["Acute Predator / Thermal Pain"] -- "Overrides Hunger (-50% AgRP!)" --> AGRP
    AGRP -- "Boosts Foraging Vigor & Risk Tolerance" --> FORAGE["VTA / LH / Basal Ganglia (High-Urgency Foraging)"]
    PBN -- "Normal Cautious Avoidance (When Well-Fed)" --> FORAGE
```

#### Loop B — Multi-Timescale HPA Stress Axis: Ultradian Pulses, Gland-Mass Memory & Epigenetic Setpoints
*Three nested physical memory timescales in one endocrine loop: ~60 min pulsatile waves (Lightman, 2010), weeks-long gland cell-mass integral memory (Karin & Alon, 2020), and lifetime epigenetic receptor methylation (Weaver & Meaney, 2004)*:

```mermaid
flowchart TD
    IN["Chronic / Acute Ecological Stressors"] --> PVN["Hypothalamus PVN (CRH)"]
    PVN -- "+ Secretion & + Cell Growth (Weeks)" --> CORT_M["Pituitary Corticotroph Functional Mass (C_t) -> ACTH"]
    CORT_M -- "+ Secretion & + Cell Growth (Weeks)" --> ADR_M["Adrenal Cortex Functional Mass (A_t) -> Ultradian Cortisol Pulses (~60 min)"]
    ADR_M -- "High-Affinity MR (Baseline Tone) + Low-Affinity GR (Stress Pulses)" --> HPC["Hippocampus & PFC (Chromatin Gene Pulsing & Threat Memory)"]
    ADR_M -- "Fast & Slow Negative Feedback (-)" --> PVN
    ADR_M -- "Negative Feedback (-)" --> CORT_M
    HPC -- "GR Feedback Brake (-)" --> PVN
    EPI["Early-Life / Severe Ecological Stress -> Epigenetic GR Promoter Methylation (NR3C1)"] -. "Permanently Shifts Feedback Gain / Setpoint (Rheostasis)" .-> HPC
```

#### Loop C — Bimodal Gut-to-Dopamine Credit Assignment & Pavlovian Cephalic Conditioning
*How the gut solves "reward hacking" via millisecond caloric verification AND how the brain trains glands to fire anticipatory waves before nutrients arrive* (Kaelberer et al., 2018; Han et al., 2018; Drazen/Woods, 2006):

```mermaid
flowchart LR
    CUE["Learned Cue / Fixed Meal Time (CS)"] --> BRAIN_A["OFC / BLA / Hypothalamus (Allostatic Predictor)"]
    BRAIN_A -- "DMV Vagus / Autonomic Feedforward" --> CEPH["Trained Gland Response: Pre-Meal Ghrelin (3x Surge!) + Cephalic Insulin"]
    INGEST["Ingested Substance (Real Sugar vs Zero-Calorie Sweetener)"] --> NP["Gut Neuropod Cell (Luminal SGLT1 Nutrient Verification)"]
    NP -- "Fast ms Synaptic Glutamate (ONLY for Real Calories!)" --> VAG["Right Vagus -> NTS -> PBN"]
    VAG -- "Subconscious Post-Ingestive Reward" --> SNC["SNc Dopamine -> Dorsal Striatum (Locks True Caloric Preference!)"]
    NP -- "Slow Peptide Wave (CCK / GLP-1 / PYY)" --> SAT["NTS / ARC / VTA (Sustained Satiety)"]
```

#### Loop D — Alon's Dynamical Compensation (Why Gland Mass Implements Multi-Week Integral Feedback)
*How hormones acting as growth factors for their own glands (Karin et al., 2016, 2020; Raz & Alon, 2025) scale bacterial `CheR/CheB` integral feedback up by $10^5\times$ in timescale*:

```mermaid
flowchart LR
    DIST["Slow Niche Shift (e.g., Insulin Resistance / Chronic Threat / Cold)"] --> VAR["Regulated Variable x(t) (Blood Glucose / Cortisol / Metabolic Heat)"]
    VAR -- "Fast Feedback (min-hr)" --> SEC["Hormone Secretion Rate h(t) = Mass M(t) * f(x)"]
    VAR -- "Slow Growth/Shrinkage Signal (dM/dt ~ M * g(x), weeks)" --> MASS["Endocrine Gland Functional Mass M(t) (Physical Biomass Memory!)"]
    MASS -- "Multiplies Max Gain & Buffers Parameter Drift" --> SEC
    SEC -- "Restores Exact Target Setpoint & Dynamic Waveform (Rheostasis)" --> VAR
```

---

## Part 3 — Testing Four Core Hypotheses Against Systems Endocrinology

Four central architectural conjectures about the cognitive role of the endocrine and digestive systems—slow-decay environmental memory, energy-reserve behavioral selection, trained hormonal waves/gland remodeling, and setpoint-shift permanence—**all map directly onto landmark discoveries in quantitative physiology and systems neuroscience**, while exposing a **major blind spot in modern AI**.

| Core Hypothesis | Empirical Verdict from Systems Biology | Exact Physical Mechanism | Why It Matters for Continual AI |
| :--- | :--- | :--- | :--- |
| **1. Slow-decay chemical signals store environmental information** | **Strongly Confirmed** | Hormones span decay half-lives from 2 min (`Epi`) to 7 days (`T4`) and multi-week tissue levels (`Leptin`). Each acts as a **physical low-pass leaky integrator** averaging noisy environmental history (predator frequency, caloric abundance, season). | Fast neural loops overfit momentary noise; slow chemical integrators give an agent a cheap, interference-free **ecological context vector** without blowing up memory. |
| **2. Energy storage & release shape homeostasis and behavioral selection** | **Strongly Confirmed** | Multi-tier energy reserves (**Blood Glucose [min] $\to$ Liver Glycogen/Ketones [hr–day] $\to$ Adipose `Leptin` [wk–mo]**) directly gate neural action selection: `AgRP → PBN` (`NPY Y1`) shuts down chronic pain during starvation to compel high-risk foraging, while acute pain suppresses `AgRP` (Alhadeff et al., 2018). | Replaces brittle static reward weights with **reserve-dependent dynamic risk prioritization**: a well-buffered agent explores safely and plays; a depleting agent narrows focus and accepts higher risk to survive. |
| **3. Trained hormonal waves & gland adaptation encode long-term memory** | **Confirmed at TWO Levels!** | **(a) Pavlovian Gland Conditioning:** Fixed schedules train 3× anticipatory pre-meal `Ghrelin` surges (Drazen et al., 2006) and cephalic-phase `Insulin` (Woods, 1991). **(b) Gland-Mass Remodeling:** Hormones act as growth factors (`CRH → corticotrophs`, `ACTH → adrenals`, `glucose → β-cells`), physically storing weeks-to-months environmental memory in organ biomass (Karin & Alon, 2020; Raz & Alon, 2025). **(c) Ultradian Pulsatility:** ~60-min `Cortisol` waves digitally gate chromatin transcription without receptor desensitization (Lightman, 2010). | Proves **non-neural parametric memory** works in nature: adapting slow gain/capacity parameters ("virtual gland masses") and oscillatory waves preserves multi-episode regime history with zero synaptic catastrophic forgetting! |
| **4. Shifting setpoints creates effectively permanent memory** | **Confirmed Biologically (`Rheostasis` & Epigenetics); Open Frontier in AI!** | **Mrosovsky (1990)** formalized adjustable setpoints (*rheostasis*), and **Weaver, Meaney & Szyf (2004)** proved early ecological stress epigenetically methylates hippocampal `GR` (`NR3C1`), **permanently shifting HPA feedback setpoints** for life! Similarly, early metabolic scarcity recalibrates lifelong fat/insulin setpoints. | **The Setpoint Compression Insight:** Shifting 4–8 low-dimensional physiological setpoints & curve shapes encodes an entire ecological worldview ("scarce/hostile" vs. "abundant/safe") in **a handful of scalars** that generalize zero-shot across every future skill and situation! |

> [!IMPORTANT]
> **Epistemic Boundary — What Setpoint Memory Can vs. Cannot Store:**
> Moving physiological setpoints and endocrine gland masses **cannot** store high-dimensional declarative facts (e.g., "the cheese is behind the third blue door on the left"—that still requires sparse neural/hippocampal circuits!). What setpoint/gland-mass memory *does* store—far more durably and with zero catastrophic forgetting—are **low-dimensional ecological priors, risk-temperament regimes, metabolic budgets, and temporal anticipation rhythms** that reshape *how* every neural circuit interprets cues and allocates plasticity.

---

## Part 4 — Evolutionary Cross-Reference & Engineering Technique Overlay

### 4.1 Evolutionary Origins of the Slow-Release Metabolic–Endocrine Computer

Just as the brain nuclei evolved via phylogenetic refinement, the endocrine–digestive system grew directly out of the single-cell metabolic sensors cataloged in [`Systems_Biology_Active_Learning_Atlas.md`](./Systems_Biology_Active_Learning_Atlas.md):

| Systems Biology Tier | Metabolic / Slow-Release Endocrine Mechanism | Behavioral Selection Effect |
| :--- | :--- | :--- |
| **Tier 2 (*E. coli*)** | Intracellular **`cAMP–CRP`** starvation switch + `ppGpp` stringent response | Shifts gene expression globally from growth/reproduction to scavenging alternative sugars when glucose crashes. |
| **Tier 3 (*Dictyostelium* Amoeba)** | **Starvation-triggered `cAMP` wave pulses** + `TORC` energy sensor | Flips entire lifestyle from solitary hunting amoeba into a collective migrating multicellular slug! |
| **Tier 5 (*C. elegans*)** | Gut-derived **Insulin-like peptides (`INS-1`)** + `DAF-2/PI3K` signaling | Literally reverses behavioral sign of `ASER` sensory neuron from salt-attraction (fed) to salt-avoidance (starved). |
| **Tier 7 (*Drosophila*)** | **Fat Body** (`Upd2` = Leptin homolog!) + Insulin-producing cells (`Dilps`) + `AKH` (Glucagon homolog) + `NPF` (NPY homolog) | Suppresses starvation-incompatible sleep, heightens olfactory gain, and shifts Mushroom Body dopamine gating to prioritize caloric rewards. |
| **Tier 9 (Mammals)** | Full **5-Axis Gland-Mass Endocrine Network** (HPA, HPT, HPG, Insulin/Glucagon, Leptin/Ghrelin) + **Bimodal Neuropod–Vagus–ENS** + **Microbiome** | Coordinates 9 orders of magnitude of time—from millisecond caloric verification to lifelong epigenetic rheostatic priors! |

### 4.2 Overlaying Engineering & Control Techniques onto the Endocrine–Digestive Graph

| Endocrine / Digestive Subsystem | Biological Function | Exact Control / ML / Cybernetic Technique Equivalent | Gap Filled in Existing AI / Robotics |
| :--- | :--- | :--- | :--- |
| **Gut Neuropod $\to$ Vagus $\to$ `SNc`** | Distinguishes genuine calories from zero-calorie sweet taste in ms | **Grounded Post-Hoc Viability Verification Channel** (decoupling distal sensory cues from true internal metabolic refill) | **Prevents Reward Hacking / Wireheading:** deceptive proxy cues (e.g., strong through-wall scent or artificial sweetener) cannot refill energy or emit sustained true reward! |
| **3-Tier Energy Vault (`Glucose` / `Glycogen` / `Adipose`)** | Buffers short-term fluctuations while integrating long-term abundance | **Multi-Capacitor Hierarchical Battery Model** (fast working energy $E_f$ + medium reserve $E_m$ + slow reserve $E_s$) | Enables **patience & exploration when buffered**, and **escalating risk-taking / urgency** when reserves drop! |
| **`AgRP → PBN` Priority Gate** | Starvation suppresses chronic pain; acute lethal pain overrides hunger | **Dynamic Lexicographic / Smoothly Weighted Multi-Drive Arbitration** | Solves multi-objective conflict cleanly without brittle static scalar reward sums ($w_1 r_1 + w_2 r_2$). |
| **Gland-Mass Remodeling (Karin & Alon, 2016/2020)** | Slow weeks-scale gland growth buffers drift & stores stress history | **Slow Multiplicative Integral Feedback / Dynamical Compensation** ($\dot{M} = \frac{1}{\tau_M} M \cdot g(x)$) | Keeps fast control loops calibrated across changing body wear or chronic niche shifts while remembering multi-episode history! |
| **Ultradian Hormonal Pulsatility (Lightman, 2010)** | ~60 min cortisol/GnRH pulses prevent desensitization & gate gene expression | **Oscillatory Carrier-Wave / Pulsed Plasticity Gating** | Counters neural **loss of plasticity** (Dohare, Sutton et al., 2024) by cycling sensitivity rather than saturating at flat DC levels! |
| **Cephalic Phase Conditioning (Woods / Drazen)** | Learned cues/schedules trigger pre-meal `Ghrelin` & `Insulin` waves | **Allostatic Predictive Feedforward Control** (pre-emptive parameter shifting ahead of predicted disturbance) | Reduces metabolic shock and primes sensorimotor readiness *before* high-cost events hit. |
| **Rheostasis & Epigenetic Setpoints (Mrosovsky / Meaney)** | Permanently / slowly shifts homeostatic setpoints $h^*$ & curve gains $\psi$ | **Ultra-Slow Setpoint & Curve-Prior Plasticity** (Artificial Endocrine Systems — Cañamero, 1997; Neal & Timmis, 2003) | Encodes durable, zero-shot ecological temperament in <10 scalar parameters immune to synaptic forgetting. |

---

## Part 5 — Upgrading the Irreducible Active-Learning MVP: The Complete Neuro-Endocrine-Metabolic Architecture (`MVP-E`)

In [`Brain_Nuclei_System_Architecture_MVP.md`](./Brain_Nuclei_System_Architecture_MVP.md), we distilled the mammalian brain into **6 neural blocks**. Now we attach the irreducible **Endocrine–Metabolic Substrate (`Block 0` — just 6 coupled scalar ODEs!)** directly underneath `Blocks 1–6`, closing the complete mind–body loop.

### 5.1 Unified Neuro-Endocrine-Metabolic MVP Diagram

```mermaid
flowchart TD
    ENV["SHARED EMBODIED CHASSIS + ECOLOGICAL NICHE"]

    M0["BLOCK 0 (NEW): Endocrine-Metabolic Body Substrate (hr -> lifetime) -- 2-Tier Energy Vault (E_fast + E_slow Leptin) + Grounded Intake Verifier (Neuropod) + Virtual Gland Masses (M_stress, M_scarcity) + Rheostatic Setpoints h* + Cephalic Feedforward"]
    M1["BLOCK 1: Co-Attached Local Forward Loops (100+ Hz | Spinal CPG + Cerebellum) -- Endogenous Oscillator + Integral Sensor Adaptation + Efference-Copy RLS + Setpoint Tracker"]
    M2["BLOCK 2: Homeostatic, Priority & Anti-Reward Core (Continuous | Hypothalamus + AgRP/PBN + LHb/RMTg) -- Reserve-Weighted Drive Arbitration + Pain CBF Shield + Signed TD Error"]
    M3["BLOCK 3: 4-Rail Neuromodulatory Bus (Continuous | VTA, LC, NBM, DRN) -- Plastic S / Inv-U / U / W Curves modulated by Gland Masses & Pulsatile Carrier Waves"]
    M4["BLOCK 4: Sparse Disinhibitory Skill Selector (5-15 Hz | Granule/KC + Basal Ganglia D1/D2/STN/GPi) -- Sparse Expansion + Unlabeled Skill Slots (#01..#N) + Anti-Drift 3-Factor + Turrigiano Scaling"]
    M5["BLOCK 5: Silent-Tag Episodic Buffer & Awake Burst Replay (1-5 Hz + Bursts | Hippocampus CA3/CA1) -- Modern-Hopfield Buffer + Minutes-Long Silent Tags -> Retroactive Credit on True Metabolic Breakthrough"]
    M6["BLOCK 6 (OPTIONAL): Async Covert Simulator & Semantic Advisor (0.2-2 Hz | Neocortex / VLM / JEPA)"]

    ENV -- "Action Metabolic Cost & Real Absorbed Intake" --> M0
    ENV -- "Polarized Sensors & Proprioception" --> M1
    ENV -- "Acute Pain & Sensory Cues" --> M2

    M0 -- "Fast Neuropod Calorie Credit (Anti-Reward-Hack!)" --> M2
    M0 -- "Slow Leptin Reserve & Ghrelin Urgency" --> M2
    M0 -- "Gland-Mass Gain (M_stress, M_scarcity), Pulsatile Carrier & Rheostatic Setpoints h*" --> M3
    M0 -- "Thyroid-Like Global Speed/Effort Budget" --> M1

    M1 -- "Local Surprise e_i" --> M2
    M1 -- "Differentiated State z_t" --> M4
    M2 -- "Signed Homeostatic RPE & Arbitrated Urgency" --> M3
    M2 -- "Emergency CBF Reflex" --> M1
    M2 -- "Chronic Stress / Scarcity Load -> Slow Gland Growth" --> M0

    M3 -- "DA / NE / ACh / 5-HT" --> M4
    M3 -- "Gain & Exploration" --> M1
    M3 -- "Breakthrough Trigger & Encode/Replay Toggle" --> M5
    M3 -- "Wake-on-Surprise" --> M6

    M4 -- "Winning Setpoints g_i" --> M1
    M4 -- "Value Expectation V(z_t) & Cephalic Cue Predictor" --> M2
    M4 -- "Trained Cephalic Anticipation Pulse" --> M0
    M4 -- "Active Context & Skill Trace" --> M5
    M5 -- "Awake Reverse-Burst Replay" --> M4
    M6 -. "Covert Goal Probes & Sleep Priors" .-> M4
    M1 -- "Continuous Actuation" --> ENV
```

---

### 5.2 Minimal Mathematical Specification of `Block 0` *(Just 6 Coupled Scalar ODEs!)*

To keep the MVP completely implementable, inspectable, and zero-oracle (ready to drop into a browser simulator or analog mixed-signal circuit!), `Block 0` reduces the entire endocrine–digestive physiology to **6 lightweight dynamical equations**:

1. **Fast Working Energy Capacitor ($E_f$, Blood Glucose + Gut Absorption):**
   $$\dot{E}_f = \underbrace{I_{\text{abs}}(t)}_{\text{true absorbed fuel}} - \underbrace{\big(c_{\text{basal}}(T) + c_{\text{act}} \lVert \mathbf{u}(t) \rVert^2\big)}_{\text{metabolic burn}} + \underbrace{k_{\text{rel}}\, \text{ReLU}(E_f^* - E_f)\, E_s}_{\text{liver/fat mobilization}} - \underbrace{k_{\text{store}}\, \text{ReLU}(E_f - E_f^*)}_{\text{insulin storage}}$$
2. **Slow Ecological Reserve Integrator ($E_s$, Adipose `Leptin` Vault, $\tau_{E_s} \gg \tau_{E_f}$):**
   $$\dot{E}_s = \eta_{\text{store}}\, k_{\text{store}}\, \text{ReLU}(E_f - E_f^*) - k_{\text{rel}}\, \text{ReLU}(E_f^* - E_f)\, E_s$$
   *Slow `Leptin` broadcast:* $L(t) = \sigma\!\big((E_s(t) - E_s^*)/\sigma_L\big)$ directly informs `Block 2` whether the current niche is abundant or in prolonged famine.
3. **Bimodal Grounded Credit Signal (Neuropod Anti-Reward-Hack Verification):**
   $$r_{\text{true}}(t) = \underbrace{w_{\text{fast}}\, I_{\text{abs}}(t)}_{\text{ms neuropod calorie spike}} + \underbrace{w_{\text{homeo}}\,\big(D(h_t) - D(h_{t+1})\big)}_{\text{homeostatic relief}}$$
   *Key rule:* External proxy cues (odor, sweet taste) can *predict* value $V(z_t)$ via `Block 4`, but **never** inject $I_{\text{abs}}(t)$ directly—eliminating wireheading and deceptive local-maximum traps!
4. **Virtual Gland Functional Mass ($M_k$, Uri Alon Dynamical Compensation, $\tau_{M} \gg$ episode length):**
   $$\dot{M}_k = \frac{1}{\tau_{M_k}}\, M_k\, \big(u_k(t) - u_k^*\big), \qquad H_k(t) = M_k(t)\, f_k\!\big(u_k(t)\big)\, \big(1 + \epsilon_p \sin(\omega_{\text{ultra}} t)\big)$$
   Here $M_{\text{stress}}$ and $M_{\text{scarcity}}$ slowly grow under chronic stress or sustained famine and decay slowly afterward—storing **multi-episode ecological memory** in 2 scalar organ-mass variables while multiplying the ultradian-pulsed hormone wave $H_k(t)$!
5. **Rheostatic Setpoint Memory ($h_j^*$, Ultra-Slow Effective Permanence, $\tau_{\text{rheo}} \gg \tau_M$):**
   $$\dot{h}_j^* = \frac{1}{\tau_{\text{rheo}}}\, \text{gate}\!\big(|H_{\text{stress}}(t)| > \theta_{\text{trauma}}\big)\, \big(\bar{h}_j(t) - h_j^*\big)$$
   Under sustained or extreme ecological regimes, the defended homeostatic setpoints $h_j^*$ and `Layer 1` curve shapes $\psi$ drift slowly and stiffen—encoding **near-permanent temperament priors** (e.g., high caution vs. high exploration; thrifty metabolic speed $T$ vs. vigorous burn).
6. **Starvation-vs.-Pain Dynamic Arbitration (`AgRP → PBN` Rule):**
   $$\text{Pain}_{\text{eff}}(t) = \text{Pain}_{\text{acute}}(t) + \big(1 - \sigma(w_{\text{starv}}\, \text{Urgency}(E_f, E_s))\big)\, \text{Pain}_{\text{chronic}}(t)$$
   As energy reserves drop, rising starvation urgency smoothly attenuates minor/chronic bump-pain aversion so the agent pushes into riskier unexplored corridors, while acute lethal pain remains unattenuated and still overrides foraging!

---

### 5.3 Three Falsifiable Perturbation Benchmarks for `Block 0` (`MVP-E`)

To keep strict anti-cheat discipline (matching Gate 3–4 of [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md)), `Block 0` must be evaluated via controlled A/B ablations against a brain-only agent (`Blocks 1–5` without `Block 0`) on three diagnostic environments:

1. **Test 1 — The "Artificial Sweetener" Anti-Reward-Hack Trap:** Place two scented targets in the maze—one yields intense proximal scent/taste cue with **zero real caloric absorption** ($I_{\text{abs}} = 0$); the other sits farther away behind a barrier with **real caloric value** ($I_{\text{abs}} > 0$). Does the bimodal neuropod verifier extinguish attraction to the deceptive sweetener while locking in the distant real food?
2. **Test 2 — Famine-to-Plenty Ecological Shift (Gland-Mass & Rheostasis Memory):** Train identically initialized agents for 10 episodes in either a **Harsh Famine Arena** (sparse food, costly movement) or an **Abundant Arena**, then place *both* into an identical novel risky maze. Does the famine-experienced agent retain measurable **multi-episode thrifty-foraging / higher-urgency behavior** encoded purely in $M_{\text{scarcity}}$ and $h^*$ without retraining synaptic weights?
3. **Test 3 — Hunger-vs.-Pain Risk-Threshold Arena (`AgRP → PBN`):** Place real food across a mildly painful rough-terrain zone (chronic low pain) while keeping a lethal hazard zone nearby (acute high pain). Does a well-fed agent avoid the rough zone, whereas a depleting agent smoothly suppresses chronic-pain avoidance to cross for food—yet still recoils from the acute lethal hazard?

---

## Primary References (Verifiable Sources)

- **Ader, R., & Cohen, N.** (1975). Behaviorally conditioned immunosuppression. *Psychosomatic Medicine*, 37(4), 333–340.
- **Alhadeff, A. L., Su, Z., Hernandez, E., Klima, M. L., Phillips, S. Z., Holland, R. A., Guo, C., Hantman, A. W., De Jonghe, B. C., & Betley, J. N.** (2018). A neural circuit for the suppression of pain by a competing need state. *Cell*, 173(1), 140–152.
- **Avila-García, O., & Cañamero, L.** (2004/2005). Hormonal modulation of perception in motivation-based action selection architectures. *Proceedings of AISB / SAB*.
- **Betley, J. N., Xu, S., Cao, Z. F. H., Gong, R., Magnus, C. J., Yu, Y., & Sternson, S. M.** (2015). Neurons for hunger and thirst transmit a negative-valence teaching signal. *Nature*, 521, 180–185.
- **Bohórquez, D. V., Shahid, R. A., Erdmann, A., et al.** (2015). Neuroepithelial circuit formed by innervation of sensory enteroendocrine cells. *Journal of Clinical Investigation*, 125(2), 782–786.
- **Cañamero, L.** (1997). Modeling motivations and emotions as a basis for intelligent behavior. *Proceedings of the First International Conference on Autonomous Agents (AGENTS '97)*, 148–155.
- **Cryan, J. F., O'Riordan, K. J., Cowan, C. S. M., Sandhu, K. V., Bastiaanssen, T. F. S., Boehme, M., Codagnone, M. G., Cussotto, S., Fulling, C., Golubeva, A. V., Guzzetta, K. E., Jaggar, M., Long-Smith, C. M., Lyte, J. M., Martin, J. A., Molinero-Perez, A., Moloney, G., Morelli, E., Morillas, E., O'Connor, R., Cruz-Pereira, J. S., Peterson, V. L., Rea, K., Ritz, N. L., Sherwin, E., Spichak, S., Teichman, E. M., van de Wouw, M., Ventura-Silva, A. P., Wallace-Fitzsimons, S. E., Hyland, N., Clarke, G., & Dinan, T. G.** (2019). The microbiota–gut–brain axis. *Physiological Reviews*, 99(4), 1877–2013.
- **Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R., & Sutton, R. S.** (2024). Loss of plasticity in deep continual learning. *Nature*, 632, 768–774.
- **Drazen, D. L., Vahl, T. P., D'Alessio, D. A., Seeley, R. J., & Woods, S. C.** (2006). Effects of a fixed meal pattern on ghrelin secretion: evidence for a learned response independent of nutrient status. *Endocrinology*, 147(1), 23–30.
- **Gershon, M. D.** (1998). *The Second Brain*. HarperCollins.
- **Han, W., Tellez, L. A., Perkins, M. H., Perez, I. O., Qu, T., Ferreira, J., Ferreira, T. L., Quinn, D., Liu, Z. W., Gao, X. B., Kaelberer, M. M., Bohórquez, D. V., Shammah-Lagnado, S. J., de Lartigue, G., & de Araujo, I. E.** (2018). A neural circuit for gut-induced reward. *Cell*, 175(3), 665–678.
- **Kaelberer, M. M., Buchanan, K. L., Klein, M. E., Barth, B. B., Montoya, M. M., Shen, X., & Bohórquez, D. V.** (2018). A gut-brain neural circuit for nutrient sensory transduction. *Science*, 361(6408), eaat5236.
- **Karin, O., Swisa, A., Glaser, B., Dor, Y., & Alon, U.** (2016). Dynamical compensation in physiological circuits. *Molecular Systems Biology*, 12(11), 886.
- **Karin, O., Raz, M., Tendler, A., Bar, A., Korem Kohanim, Y., Milo, T., & Alon, U.** (2020). A new model for the HPA axis explains dysregulation of stress hormones on the timescale of weeks. *Molecular Systems Biology*, 16(7), e9510.
- **Lightman, S. L., & Conway-Campbell, B. L.** (2010). The crucial role of pulsatile activity of the HPA axis for continuous dynamic equilibration. *Nature Reviews Neuroscience*, 11(10), 710–718.
- **McEwen, B. S.** (1998). Stress, adaptation, and disease: Allostasis and allostatic load. *Annals of the New York Academy of Sciences*, 840(1), 33–44.
- **Mrosovsky, N.** (1990). *Rheostasis: The Physiology of Change*. Oxford University Press.
- **Neal, M., & Timmis, J.** (2003). Timidity: a useful emotional mechanism for robot control? *Informatica*, 27(2), 197–204.
- **Raz, M., Glass, D. S., Milo, T., Korem Kohanim, Y., Karin, O., Tendler, A., Mayo, A., & Alon, U.** (2025). Unifying regulatory motifs in endocrine circuits. *Nature Communications*, 16, 11017.
- **Sterling, P.** (2012). Allostasis: a model of predictive regulation. *Physiology & Behavior*, 106(1), 5–15.
- **Weaver, I. C. G., Cervoni, N., Champagne, F. A., D'Alessio, A. C., Sharma, S., Seckl, J. R., Dymov, S., Szyf, M., & Meaney, M. J.** (2004). Epigenetic programming by maternal behavior. *Nature Neuroscience*, 7(8), 847–854.
- **Woods, S. C.** (1991). The eating paradox: how we tolerate food. *Psychological Review*, 98(4), 488–505.
