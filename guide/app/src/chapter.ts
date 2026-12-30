/** How a skill shows up as a chapter: its title and one line for the contents. */
export type Chapter = { readonly title: string; readonly blurb: string };

const chapters: Record<string, Chapter> = {
  interface: { title: "Interface", blurb: "Plan, review and refine web pages and components." },
  motion: { title: "Motion", blurb: "Build, fix, review and remove web animation." },
  "design-system": { title: "Design system", blurb: "PRODUCT.md, DESIGN.md, shared tokens and components." },
  explore: { title: "Explore", blurb: "Try directions before you commit: variants, live picks, canvases." },
  native: { title: "Native", blurb: "iOS, Android and React Native screens and animation." },
  swift: { title: "Swift", blurb: "The Swift language, concurrency, performance and testing." },
};

export const Chapter = {
  of(skill: string): Chapter {
    return chapters[skill] ?? { title: skill, blurb: "" };
  },
} as const;
