import { Dialog } from "@base-ui/react/dialog";
import { Menu as MenuIcon, Search, X } from "lucide-react";
import { useEffect, useRef, type ReactNode } from "react";
import { Chapter } from "./chapter";
import { cn } from "./cn";
import { Guide } from "./guide";
import { Route, href } from "./route";

/** The sidebar entry a route belongs to, so the nav can mark where the reader is. */
function here(route: Route): string | undefined {
  switch (route.kind) {
    case "home":
      return "home";
    case "skill":
      return `skill:${route.skill.name}`;
    case "recipe":
      return `recipe:${route.recipe.skill.name}/${route.recipe.command.name}`;
    case "menus":
      return "menus";
    case "menu":
      return `menu:${route.menu.id}`;
    case "missing":
      return undefined;
  }
}

/** The bar across the top: the guide's name, its two sections, and search. */
export function Header({ route, onSearch, onMenu }: { route: Route; onSearch: () => void; onMenu: () => void }) {
  const inMenus = route.kind === "menus" || route.kind === "menu";
  const section = "rounded-md px-3 py-1.5 text-[0.9375rem] text-ink-2 no-underline hover:text-ink aria-[current=true]:font-medium aria-[current=true]:text-ink";
  return (
    <header className="sticky top-0 z-20 h-15 border-b border-rule bg-ground">
      <div className="flex h-full items-center gap-2 px-4 lg:px-6">
        <button
          type="button"
          onClick={onMenu}
          aria-label="Open navigation"
          className="-ml-1 grid size-10 place-items-center rounded-md text-ink-2 hover:bg-well hover:text-ink lg:hidden"
        >
          <MenuIcon className="size-5" aria-hidden="true" />
        </button>
        <a href={href.home} className="mr-4 flex items-center gap-2.5 text-ink no-underline">
          <span aria-hidden="true" className="grid size-7 place-items-center rounded-md bg-ink font-mono text-[0.8125rem] font-semibold text-card">
            ui
          </span>
          <span className="text-[1rem] font-semibold tracking-[-0.01em]">Command guide</span>
        </a>
        <nav aria-label="Sections" className="hidden items-center gap-1 md:flex">
          <a href={href.home} aria-current={!inMenus ? "true" : undefined} className={section}>
            Commands
          </a>
          <a href={href.menus()} aria-current={inMenus ? "true" : undefined} className={section}>
            Menus
          </a>
        </nav>
        <button
          type="button"
          onClick={onSearch}
          className="ml-auto flex h-9 items-center gap-2 rounded-lg border border-rule bg-card px-3 text-[0.875rem] text-muted shadow-card hover:text-ink sm:w-64"
        >
          <Search className="size-4 shrink-0" aria-hidden="true" />
          <span className="max-sm:sr-only">Search commands</span>
          <kbd className="ml-auto hidden rounded border border-rule bg-well px-1.5 font-mono text-[0.75rem] leading-5 text-ink-2 md:inline-block">
            /
          </kbd>
        </button>
      </div>
    </header>
  );
}

function Group({ title, children }: { title: ReactNode; children: ReactNode }) {
  return (
    <div className="mt-7 first:mt-0">
      {/* Not a heading: the nav comes before each page's h1 and would break the outline. */}
      <p className="px-3 text-[0.8125rem] font-semibold text-ink">{title}</p>
      <ul className="mt-2">{children}</ul>
    </div>
  );
}

function Item({ to, id, at, mono = false, children }: { to: string; id: string; at: string | undefined; mono?: boolean; children: ReactNode }) {
  return (
    <li>
      <a
        href={to}
        aria-current={at === id ? "page" : undefined}
        className={cn(
          "relative block rounded-r-md py-1 pr-2 pl-3 leading-snug text-ink-2 no-underline hover:text-ink",
          "aria-[current=page]:font-semibold aria-[current=page]:text-ink",
          "before:absolute before:inset-y-1 before:left-0 before:w-0.5 before:rounded-full aria-[current=page]:before:bg-ink",
          mono ? "font-mono text-[0.84375rem]" : "text-[0.9375rem]",
        )}
      >
        {children}
      </a>
    </li>
  );
}

/** Every page of the guide, grouped as the sidebar shows them. */
function NavTree({ route }: { route: Route }) {
  const at = here(route);
  const tree = useRef<HTMLElement>(null);
  // Keep the open page's entry in view when the route changes; the list is long.
  useEffect(() => {
    tree.current?.querySelector('[aria-current="page"]')?.scrollIntoView({ block: "nearest" });
  }, [at]);
  return (
    <nav ref={tree} aria-label="Guide" className="px-3 py-6">
      <Group title="Start here">
        <Item to={href.home} id="home" at={at}>
          All commands
        </Item>
        <Item to={href.menus()} id="menus" at={at}>
          All menus
        </Item>
      </Group>
      <Group title="Menus">
        {Guide.data.menus.map((m) => (
          <Item key={m.id} to={href.menus(m.id)} id={`menu:${m.id}`} at={at}>
            {m.title}
          </Item>
        ))}
      </Group>
      {Guide.data.skills.map((s) => (
        <Group
          key={s.name}
          title={
            <a
              href={href.skill(s.name)}
              aria-current={at === `skill:${s.name}` ? "page" : undefined}
              className="text-ink no-underline hover:underline aria-[current=page]:underline"
            >
              {Chapter.of(s.name).title}
            </a>
          }
        >
          {s.commands.map((c) => (
            <Item key={c.name} to={href.recipe(s.name, c.name)} id={`recipe:${s.name}/${c.name}`} at={at} mono>
              {c.name}
            </Item>
          ))}
        </Group>
      ))}
    </nav>
  );
}

/** From lg, the guide's pages in a column that stays beside the reading area. */
export function Sidebar({ route }: { route: Route }) {
  return (
    <aside className="sticky top-15 hidden h-[calc(100dvh-3.75rem)] w-68 shrink-0 overflow-y-auto overscroll-contain border-r border-rule lg:block">
      <NavTree route={route} />
    </aside>
  );
}

/** Below lg, the same pages in a drawer from the left. Choosing one closes it. */
export function NavDrawer({ route, open, onOpenChange }: { route: Route; open: boolean; onOpenChange: (open: boolean) => void }) {
  useEffect(() => onOpenChange(false), [route, onOpenChange]);
  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Backdrop className="fixed inset-0 z-30 bg-(--scrim) transition-opacity duration-200 ease-out data-[ending-style]:opacity-0 data-[starting-style]:opacity-0 lg:hidden" />
        <Dialog.Popup className="fixed inset-y-0 left-0 z-30 w-[min(20rem,86vw)] overflow-y-auto overscroll-contain bg-ground shadow-card transition-transform duration-200 ease-out data-[ending-style]:-translate-x-full data-[starting-style]:-translate-x-full lg:hidden">
          <div className="sticky top-0 flex h-15 items-center justify-between border-b border-rule bg-ground px-4">
            <Dialog.Title className="text-[1rem] font-semibold">Command guide</Dialog.Title>
            <Dialog.Close aria-label="Close navigation" className="grid size-10 place-items-center rounded-md text-ink-2 hover:bg-well hover:text-ink">
              <X className="size-5" aria-hidden="true" />
            </Dialog.Close>
          </div>
          <NavTree route={route} />
        </Dialog.Popup>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
