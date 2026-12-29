import raw from "./data.json";

/** The guide's content, written by scripts/guide.py from guide/*.md and the router's command table. */
export type Guide = typeof raw;
export type Skill = Guide["skills"][number];
export type Command = Skill["commands"][number];
export type Menu = Guide["menus"][number];
export type Step = Menu["steps"][number];
export type Example = NonNullable<Command["example"]>;

/** A command together with the skill that owns it, which is how every page names one. */
export type Recipe = { readonly skill: Skill; readonly command: Command };

export const Guide = {
  data: raw,

  skill(name: string): Skill | undefined {
    return raw.skills.find((s) => s.name === name);
  },

  recipe(skillName: string, commandName: string): Recipe | undefined {
    const skill = Guide.skill(skillName);
    const command = skill?.commands.find((c) => c.name === commandName);
    return skill && command ? { skill, command } : undefined;
  },

  menu(id: string): Menu | undefined {
    return raw.menus.find((m) => m.id === id);
  },

  /** Every command, in chapter order. */
  recipes(): Recipe[] {
    return raw.skills.flatMap((skill) => skill.commands.map((command) => ({ skill, command })));
  },

  /** The commands before and after this one, running on across skills in sidebar order. */
  neighbours(recipe: Recipe): { prev: Recipe | undefined; next: Recipe | undefined } {
    const all = Guide.recipes();
    const i = all.findIndex((r) => r.command === recipe.command);
    return { prev: all[i - 1], next: all[i + 1] };
  },

  /** The menus before and after this one. */
  menuNeighbours(menu: Menu): { prev: Menu | undefined; next: Menu | undefined } {
    const i = raw.menus.indexOf(menu);
    return { prev: raw.menus[i - 1], next: raw.menus[i + 1] };
  },
} as const;
