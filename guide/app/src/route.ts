import { useSyncExternalStore } from "react";
import { Guide, type Menu, type Recipe, type Skill } from "./guide";

/** Where the reader is. Hash routes, so the page works opened straight from disk. */
export type Route =
  | { readonly kind: "home" }
  | { readonly kind: "skill"; readonly skill: Skill }
  | { readonly kind: "recipe"; readonly recipe: Recipe }
  | { readonly kind: "menus" }
  | { readonly kind: "menu"; readonly menu: Menu }
  | { readonly kind: "missing"; readonly hash: string };

export const Route = {
  parse(hash: string): Route {
    const parts = hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decodeURIComponent);
    const [first, second, ...rest] = parts;
    if (first === undefined) return { kind: "home" };
    if (rest.length > 0) return { kind: "missing", hash };
    if (first === "menus") {
      if (second === undefined) return { kind: "menus" };
      const menu = Guide.menu(second);
      return menu ? { kind: "menu", menu } : { kind: "missing", hash };
    }
    if (second === undefined) {
      const skill = Guide.skill(first);
      return skill ? { kind: "skill", skill } : { kind: "missing", hash };
    }
    const recipe = Guide.recipe(first, second);
    return recipe ? { kind: "recipe", recipe } : { kind: "missing", hash };
  },
} as const;

export const href = {
  home: "#/",
  menus: (id?: string) => (id ? `#/menus/${id}` : "#/menus"),
  skill: (skill: string) => `#/${skill}`,
  recipe: (skill: string, command: string) => `#/${skill}/${command}`,
} as const;

function subscribe(onChange: () => void) {
  window.addEventListener("hashchange", onChange);
  return () => window.removeEventListener("hashchange", onChange);
}

export function useHash(): string {
  return useSyncExternalStore(subscribe, () => window.location.hash);
}
