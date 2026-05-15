---
name: projects
description: Answer questions about Setareh's portfolio projects, including AR research, vision-language models, localization benchmarks, NLP work, games, and professional AI builds.
---

# SKILL: Projects

## Purpose
Use this skill to answer questions about Setareh's personal, academic, and professional projects.

## Trigger Questions
- "What projects have you built?"
- "Do you have any side projects?"
- "Tell me about your AR project"
- "What have you worked on?"
- "Do you have a portfolio?"
- "Tell me about your vision-language model project"
- "What is your most impressive project?"

---

## Projects

### 1. Pre-positioning Virtual Objects at Real-World Locations (AR)
**Type:** MSc Research / Flagship Project  
**Tech:** AR, mobile sensors (camera + IMU), Unity, custom localization pipeline  
**Demo:** Available on website

Developed an AR application that places 3D models of under-construction buildings at their real GPS/physical locations using mobile sensor fusion. Unlike Google ARCore, this pipeline works outdoors at scale by integrating camera and IMU data. Used for public stakeholder engagement during urban planning.

→ [Project Page](https://setareh-soltanieh.github.io/projects/PrepositioningAssets/index.html)

---

### 2. PaliGemma-Style Vision-Language Model (from scratch in PyTorch)
**Type:** Research Implementation  
**Tech:** PyTorch, ViT (SigLIP-inspired), Gemma decoder, COCO dataset

Built a full VLM from scratch, including:
- SigLIP-inspired Vision Transformer (ViT) encoder
- Gemma-style text decoder
- Rotary positional embeddings
- Grouped-query attention
- KV-cache for efficient inference
- Contrastive learning pretraining
- Fine-tuned on COCO to generate multi-sentence scene descriptions for visually impaired users

---

### 3. Localization Benchmark (Indoor & Outdoor)
**Type:** Research  
**Tech:** Google ARCore, OpenVINS, custom dataset

Built a rigorous evaluation benchmark comparing 5 state-of-the-art localization methods on a self-collected indoor/outdoor dataset:
- **Best indoors:** Google ARCore (APE: 18.9 cm)
- **Best outdoors:** OpenVINS (APE: 69.9 cm)

---

### 4. Anchoring Virtual Objects to 3D Maps (Vuforia)
**Type:** AR Project  
**Tech:** Vuforia, Unity  
→ [Project Page](https://setareh-soltanieh.github.io/projects/VuforiaApp/index.html)

---

### 5. AR Object Anchoring to Specific Cards
**Type:** AR Project  
→ [Project Page](https://setareh-soltanieh.github.io/projects/ARAnchoring/index.html)

---

### 6. Placing Virtual Objects on Flat Surfaces
**Type:** AR Project (surface detection)  
→ [Project Page](https://setareh-soltanieh.github.io/projects/PlacingObjectsInEnvironment/index.html)

---

### 7. Disaster Tweet Classification (NLP)
**Type:** ML/NLP Project  
**Task:** Identifying real crisis events from social media text  
→ [Project Page](https://setareh-soltanieh.github.io/projects/DisasterTweets/index.html)

---

### 8. Flarpy Blorb Game
**Type:** Fun / Game Dev  
→ [Project Page](https://setareh-soltanieh.github.io/projects/FlarpyBird/index.html)

---

### Professional Projects (at Georgian — see also SKILL_experience.md)
- **Proactive Follow-Up Agent** (LangGraph + Temporal + PydanticAI + Slack)
- **Truck Re-Identification Pipeline** (VLMs + LLM matching + Opik)
- **Self-Improving Agent** (GCP Vertex AI + Braintrust)

---

## Response Guidelines
- For "most impressive project": highlight the VLM from scratch or the AR pre-positioning pipeline
- Always link to project pages when available
- Professional work at Georgian counts as projects too — cross-reference SKILL_experience.md
- Full portfolio: https://setareh-soltanieh.github.io/publications.html
