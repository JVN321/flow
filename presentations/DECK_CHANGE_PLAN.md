# UrbanFlow Build 2036 Deck — Change Plan (completed)

Goal: re-storyline the 15-slide template around **optimization without new infrastructure**,
make every slide a continuation of the previous one, and keep exactly one topic per slide
and the 15-slide limit.

## Tasks

- [x] **1. Inventory & assets.** Confirmed template (15 slides), README/report numbers, LaTeX figures, and `report/figures/ui wireframe.png`.
- [x] **2. Re-storyline the narrative.** Problem → brief flow → opportunity → features → pipeline → real UI → architecture → stack → cost → evidence (one-ways) → roadmap → links → requirements.
- [x] **3. Slide 1 — Problem statement.** Wove in *intelligent automation / reasoning engines for public-system decisions* and *cleaner, decarbonized, climate-resilient cities*; kept John Varghese Nettady as team leader.
- [x] **4. Slide 2 — Brief.** Replaced cards with one paragraph + flow: **Load roads → Find congestion → Suggest one-ways & widenings → Less congestion**, with the one-way step highlighted.
- [x] **5. Slide 3 — Opportunity.** Reframed as "Optimize First, Build Last" with one-way emphasis.
- [x] **6. Slide 4 — Key features.** Two-column table: *what the project does* vs *what makes it work* (OSMnx, BPR, MSA, Dijkstra, Braess, Tarjan, SSE, React/Leaflet).
- [x] **7. Slide 5 — Process flow.** Kept LaTeX architecture figure; steps now test one-ways first, widenings only if needed.
- [x] **8. Slide 6 — UI wireframe.** Replaced the hand-drawn mock with the supplied full-website wireframe PNG at max readable size + caption.
- [x] **9. Slide 7 — System architecture.** Simple, detailed four-box diagram (Data → Core engine → API/SSE → Web GIS) plus an explicit optimisation-loop band.
- [x] **10. Slide 8 — Technologies.** Reframed as enablers of the optimizer.
- [x] **11. Slide 9 — Cost.** Both modes side-by-side: **laptop ₹0** and **hosted server ≈ ₹9,500/month (≈ $115)** with breakdown.
- [x] **12. Slide 10 — Snapshots.** Captions retargeted to the optimisation story (loaded network → congested network → optimised next slide).
- [x] **13. Slide 11 — Performance.** Baseline / one-way / widening / combined times from the live prototype at 200% surge (77.1 / 52.2 / 64.9 / 45.9 min) as bars; one-ways highlighted as **zero construction, −32.2%**.
- [x] **14. Slide 12 — Future development.** Added autonomous-agent / AI-copilot roadmap and emissions scoring.
- [x] **15. Slide 13 — Links.** Clickable GitHub URL and reserved demo-video placeholder retained.
- [x] **16. Slide 14 — Hackathon alignment.** One-way impact plus explicit AI-theme and CleanTech-theme alignment lines.
- [x] **17. Verification.** Rebuilt from a clean template copy; rendered all 15 slides; checked one-topic-per-slide, text fit, zero out-of-bounds shapes, slide count and hyperlink.

## Constraints honoured
- Exactly **15 slides**, one topic per slide, nothing spilling off a slide.
- Figures from `report/figures/` (LaTeX source images) plus the new UI wireframe.
- Template's branded background/header/footer intact.
