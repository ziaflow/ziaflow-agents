# Implementation Plan - Homepage Rewrite

Rewrite the homepage (`src/pages/index.astro`) to shift focus to Custom Software, AI Agents, and Engineering, following the specific user outline.

## User Review Required

> [!NOTE] > **Tech Stack Logos**: I will use public CDN URLs (Wikimedia/SimpleIcons) for AWS, Azure, and OpenAI logos in the Brands component.
> **Testimonials**: I will filter the existing list to only include "K. B. (COO)" and "J. M. (Investor)" to maintain the "enterprise/tech" tone.

## Proposed Changes

### Pages

#### [MODIFY] [index.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/index.astro)

- **Metadata**: Update title to "ZiaFlow | Custom Software & AI Automation Agents".
- **Hero**:
  - H1: "Custom Software & AI Solutions That Power Growth"
  - Subhead: "Engineering the Future. Deploy autonomous AI agents and build custom web applications."
  - CTAs: "Get Automation Strategy" (primary, link to `#form` or stay same), "Book Tech Consult" (secondary, link to booking).
- **Brands**: Add "Tech Stack" row.
  - Keep existing partners if relevant, or replace with Tech Stack: AWS, Azure, OpenAI.
- **Services Grid (Features3)**: 6 Items (3x2).
  - "Custom App Development" (icon: `tabler:code`)
  - "HIPAA-Compliant Voice AI" (icon: `tabler:microphone`)
  - "AI Marketing Intelligence" (icon: `tabler:chart-dots`)
  - "Workflow Automation" (icon: `tabler:robot`)
  - "Cloud Infrastructure" (icon: `tabler:cloud`)
  - "API Integration & Security" (icon: `tabler:lock`)
- **Feature Sections**:
  - **Section 1 (Voice/Intake)**: "Reduce reception workload with AI that answers phones, books appointments, and syncs records." (Dental/Medical context).
  - **Section 2 (Data/Dashboard)**: "Proprietary AI that analyzes competitor data to write grounded, SEO-optimized content."
- **Testimonials**: Filter to K.B. (COO) and J.M. (Investor).
- **CallToAction**: Update title/subtitle to match engineering focus.

## Verification Plan

### Manual Verification

- **Visual Check**: Verify layout balance (3x2 grid).
- **Content**: Verify new Hero copy.
- **Testimonials**: Verify only the 2 tech-related testimonials appear.
