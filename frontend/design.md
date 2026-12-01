---
version: alpha
name: Calorie Mama
description: A bright, food-forward API marketing system with a clean, trustworthy SaaS feel and a vivid orange accent.
colors:
  primary: "#f26b1d"
  secondary: "#c4500c"
  tertiary: "#d6dce4"
  neutral: "#f3f5f8"
  surface: "#ffffff"
  on-surface: "#14181f"
  muted: "#667185"
  border: "#d6dce4"
  error: "#d92d20"
typography:
  headline-display:
    fontFamily: Sora
    fontSize: 54px
    fontWeight: 700
    lineHeight: 59.4px
    letterSpacing: -1.08px
  headline-lg:
    fontFamily: Sora
    fontSize: 39px
    fontWeight: 600
    lineHeight: 47px
    letterSpacing: -0.64px
  headline-md:
    fontFamily: Sora
    fontSize: 28px
    fontWeight: 600
    lineHeight: 34px
    letterSpacing: -0.17px
  headline-sm:
    fontFamily: Manrope
    fontSize: 20px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: Manrope
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: Manrope
    fontSize: 14.5px
    fontWeight: 600
    lineHeight: 22.475px
    letterSpacing: 0px
  body-sm:
    fontFamily: Manrope
    fontSize: 13.5px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  label-lg:
    fontFamily: Manrope
    fontSize: 15.5px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: 0px
  label-md:
    fontFamily: Manrope
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-sm:
    fontFamily: Manrope
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
  caption:
    fontFamily: Manrope
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0px
rounded:
  none: 0px
  sm: 4px
  md: 8px
  lg: 10px
  xl: 12px
  full: 9999px
spacing:
  xs: 4px
  sm: 12px
  md: 22px
  lg: 28px
  xl: 72px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.surface}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.md}"
    padding: 11px 18px
    height: 43px
  button-primary-hover:
    backgroundColor: "{colors.secondary}"
    textColor: "{colors.surface}"
    rounded: "{rounded.md}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.md}"
    padding: 11px 18px
    height: 43px
  button-link:
    backgroundColor: "transparent"
    textColor: "{colors.secondary}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.none}"
    padding: 0px
  card:
    backgroundColor: "{colors.neutral}"
    textColor: "{colors.on-surface}"
    rounded: "{rounded.lg}"
    padding: 28px 22px
  card-dashed:
    backgroundColor: "{colors.neutral}"
    textColor: "{colors.on-surface}"
    rounded: "{rounded.lg}"
    padding: 28px 22px
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: 11px 14px
  badge:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.full}"
    padding: 4px 8px
  divider:
    backgroundColor: "{colors.tertiary}"
    rounded: "{rounded.none}"
    height: 1px
---

## Overview
Calorie Mama feels approachable, energetic, and practical: a consumer-friendly brand wrapped around a serious developer product. The page balances a playful food subject matter with a crisp SaaS presentation, so the tone should stay optimistic and clear rather than cute or gimmicky. The layout is spacious and lightweight, with strong hierarchy and plenty of white space to keep the dense product explanation easy to scan.

## Colors
- **Primary (#f26b1d):** The signature orange accent used for primary calls to action, progress highlights, and brand emphasis. It gives the interface its warm, food-adjacent energy.
- **Secondary (#c4500c):** A deeper orange used for link accents and hover/interactive emphasis when the brighter primary needs a slightly more restrained tone.
- **Tertiary (#d6dce4):** A cool light border gray for separators, outlines, and subtle structure. It keeps the UI tidy without adding visual weight.
- **Neutral (#f3f5f8):** A pale cool-tinted surface color for cards and inset panels. It creates soft contrast against the white page background.
- **Surface (#ffffff):** The main page and component background. It supports the clean, editorial feel and maximizes legibility.
- **On-surface (#14181f):** The primary text color, a near-black ink used for headlines and body copy. It feels sharp and trustworthy.
- **Muted (#667185):** A cooler gray-blue for secondary body copy, helper text, and metadata. It reduces emphasis while remaining readable.
- **Border (#d6dce4):** Repeated as a dedicated structural token for outlines, separators, and dashed frames. Use it whenever a boundary should feel quiet and technical.
- **Error (#d92d20):** Reserved for validation and failure states; it should stay rare so the brand orange remains the dominant accent color.

## Typography
Headlines use Sora, which gives the brand a modern, geometric, slightly tech-forward personality. The display headline is heavy and compact, with negative letter spacing for a confident landing-page hero; smaller headlines keep the same family for continuity. Body copy and UI labels use Manrope, which softens the system and improves readability in dense explanatory sections, tables, and controls. Button text is bold and compact, while link text is lighter and underlined for clarity. Uppercase styling is not a major motif here; the system relies more on weight, size, and spacing than on all-caps treatment.

## Layout
The page uses a centered, fixed-max-width content column with generous outer whitespace, making the marketing content feel premium and uncluttered. Section spacing is broad, with a large rhythm between hero, sample content, and lower informational blocks. Use the spacing scale consistently: 4px for fine adjustments, 12px for small gaps, 22px and 28px for standard vertical breathing room, and 72px for major section separation. Cards and panels should keep comfortable internal padding, especially when pairing imagery with structured text. The overall grid is asymmetrical in the hero, then becomes more evenly columned in the lower content areas.

## Elevation & Depth
The system is intentionally flat: there are no pronounced shadows, floating layers, or dramatic depth cues. Hierarchy comes from color contrast, borders, soft neutral fills, and spacing rather than elevation. Use subtle card backgrounds and 1px borders to separate sections; dashed borders can indicate drop zones or input areas. This restraint keeps the interface crisp and performant while letting the food imagery provide the visual richness.

## Shapes
Corner radii are modest and friendly, typically 8px to 10px on buttons, cards, and inputs. The feel is soft but not bubbly, which matches the product’s practical, developer-oriented tone. Use fully rounded pills only for compact badges or chips, not for major containers. Avoid overly ornate curves; the shape language should stay simple and efficient.

## Components
Buttons are the most expressive UI element in the system. Use `button-primary` for the main conversion action: orange fill, white text, 11px by 18px padding, 43px height, and bold label styling. Use `button-secondary` for the quiet alternative action: white background, border, dark text, and the same size treatment as the primary button. `button-primary-hover` should deepen the orange slightly to `secondary`. `button-link` is reserved for small inline actions and legal/help links, with transparent background, underlined text, and minimal spacing.

Cards should feel calm and informational. The standard `card` and `card-dashed` styles use the pale neutral surface, 10px rounded corners, and soft border treatment. Use dashed borders for upload or placeholder states, and solid borders for results panels or static containers. Keep card padding generous so the content inside can breathe, especially when combining images, labels, and tabular data.

Inputs and upload areas should match the cards in radius and border tone. Use white or pale surfaces, subtle borders, and clear focus states rather than shadows. Labels and helper text should stay in Manrope with medium-to-bold weight so form affordances remain easy to scan.

Badges and mini status elements should be compact and understated. Prefer pill-shaped capsules with small padding, muted backgrounds, and short labels. Dividers should be thin, light, and mostly structural, helping separate content blocks without drawing attention. Images and thumbnails should be square or gently rounded, with enough contrast around them to feel clipped and intentional.

## Do's and Don'ts
- Do keep the orange accent reserved for primary actions and key highlights.
- Do use Sora for major headings and Manrope for everything functional and explanatory.
- Do preserve the spacious, airy layout with clear content grouping and plenty of white space.
- Do rely on borders and neutral fills for structure instead of shadows or heavy depth.
- Don't introduce saturated secondary colors that compete with the brand orange.
- Don't over-round containers or make the interface feel bubbly or playful.
- Don't use thin, low-contrast body text; keep the copy legible and assertive.
- Don't add decorative effects, gradients, or strong shadows that break the flat, clean aesthetic.